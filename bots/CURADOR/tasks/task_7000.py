"""Harvesting completo do OAI-PMH da Editora IBICT para o DataLake."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree as ET

import requests


TASK = {
    "id": 7000,
    "name": "Harvesting Editora IBICT",
    "description": "Coleta todas as obras e metadados OAI-PMH da Editora IBICT.",
    "patterns": ["oai-pmh editora ibict", "harvesting editora ibict",
                 "editora ibict", "coletar editora ibict"],
    "parameters": [],
}

OAI_URL = "https://omp-editora.ibict.br/index.php/edibict/oai"
METADATA_PREFIX = "oai_dc"
DATA_LAKE = Path(__file__).resolve().parents[3] / "DataLake"
EDITORA_FILE = DATA_LAKE / "Editora" / "editora_ibict.json"
BOOKS_DIR = DATA_LAKE / "Books"

NAMESPACES = {
    "http://www.openarchives.org/OAI/2.0/": "",
    "http://www.openarchives.org/OAI/2.0/oai_dc/": "oai_dc",
    "http://purl.org/dc/elements/1.1/": "dc",
    "http://www.w3.org/2001/XMLSchema-instance": "xsi",
    "http://www.w3.org/XML/1998/namespace": "xml",
}


def _lista(valor):
    if valor is None:
        return []
    return valor if isinstance(valor, list) else [valor]


def _id_pasta(identifier: str) -> str:
    """Gera um nome de pasta estável e seguro a partir do ID OAI."""
    identifier = (identifier or "").strip()
    nome = re.sub(r"[^A-Za-z0-9._-]+", "_", identifier).strip("._")
    return nome[:180] or "sem_identificador"


def _escrever_json(destino: Path, dados) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_suffix(destino.suffix + ".tmp")
    with temporario.open("w", encoding="utf-8") as arquivo:
        json.dump(dados, arquivo, ensure_ascii=False, indent=2)
        arquivo.write("\n")
    temporario.replace(destino)


def _nome_xml(nome: str) -> str:
    if not nome.startswith("{"):
        return nome
    namespace, local = nome[1:].split("}", 1)
    prefixo = NAMESPACES.get(namespace, "ns")
    return f"{prefixo}:{local}" if prefixo else local


def _elemento_dict(elemento):
    """Converte XML em estruturas JSON sem dependencias externas."""
    resultado = {
        "@" + _nome_xml(nome): valor
        for nome, valor in elemento.attrib.items()
    }
    filhos = {}
    for filho in list(elemento):
        filhos.setdefault(_nome_xml(filho.tag), []).append(_elemento_dict(filho))
    for nome, valores in filhos.items():
        resultado[nome] = valores[0] if len(valores) == 1 else valores

    texto = (elemento.text or "").strip()
    if texto:
        if not resultado:
            return texto
        resultado["#text"] = texto
    return resultado


def _texto(valor) -> str:
    """Extrai o texto de um valor Dublin Core simples ou com atributos."""
    if isinstance(valor, dict):
        valor = valor.get("#text", "")
    return str(valor or "").strip()


def _primeiro_texto(valor) -> str:
    valores = _lista(valor)
    return _texto(valores[0]) if valores else ""


def _valores_por_idioma(valor):
    """Agrupa valores Dublin Core por idioma sem perder repetições."""
    resultado = {}
    for item in _lista(valor):
        idioma = "sem_idioma"
        if isinstance(item, dict):
            idioma = str(item.get("@xml:lang") or "sem_idioma").strip()
        texto = _texto(item)
        if texto:
            resultado.setdefault(idioma, []).append(texto)
    return resultado


def _normalizar_autor(valor: str) -> str:
    """Remove a instituição e converte 'Sobrenome, Nome' em 'Nome Sobrenome'."""
    nome = str(valor or "").split(";", 1)[0].strip()
    if not nome:
        return ""
    if "," in nome:
        sobrenome, prenomes = (parte.strip() for parte in nome.split(",", 1))
        if sobrenome and prenomes:
            return f"{prenomes} {sobrenome}"
    return nome


def extrair_publicacao(registro):
    """Extrai os campos bibliográficos normalizados de um registro OAI-PMH.

    Registros removidos pelo provedor (header @status="deleted") retornam None.
    """
    header = registro.get("header") or {}
    if header.get("@status") == "deleted":
        return None

    metadata = registro.get("metadata") or {}
    dc = metadata.get("oai_dc:dc") or {}
    if not isinstance(dc, dict):
        dc = {}

    autores = []
    for valor in _lista(dc.get("dc:creator")):
        autor = _normalizar_autor(_texto(valor))
        if autor and autor not in autores:
            autores.append(autor)

    links = [_texto(valor) for valor in _lista(dc.get("dc:identifier"))]
    link_fonte = next((link for link in links if link.startswith(("http://", "https://"))), "")
    id_oai = _texto(header.get("identifier"))
    id_no_link = re.search(r"/book/(\d+)(?:/|$)", link_fonte)

    return {
        "titulo": _valores_por_idioma(dc.get("dc:title")),
        "assunto": _valores_por_idioma(dc.get("dc:subject")),
        "data_publicacao": _primeiro_texto(dc.get("dc:date")),
        "editora": _primeiro_texto(dc.get("dc:publisher")),
        "id_obra": id_no_link.group(1) if id_no_link else id_oai,
        "id_oai": id_oai,
        "link_fonte": link_fonte,
        "autores": autores,
    }


class _ParserCapitulos(HTMLParser):
    """Parser tolerante para a lista de capítulos gerada pelo OMP."""

    def __init__(self, pagina_url):
        super().__init__(convert_charrefs=True)
        self.pagina_url = pagina_url
        self.capitulos = []
        self._div_depth = 0
        self._chapters_depth = None
        self._li_depth = 0
        self._campo = None
        self._campo_depth = None
        self._capitulo = None

    @staticmethod
    def _classes(attrs):
        return set(dict(attrs).get("class", "").split())

    def handle_starttag(self, tag, attrs):
        classes = self._classes(attrs)
        atributos = dict(attrs)

        if tag == "div":
            self._div_depth += 1
            if self._chapters_depth is None and {"item", "chapters"}.issubset(classes):
                self._chapters_depth = self._div_depth

            if self._capitulo is not None:
                if "subtitle" in classes:
                    self._campo, self._campo_depth = "subtitulo", self._div_depth
                elif "authors" in classes:
                    self._campo, self._campo_depth = "autores_texto", self._div_depth
                elif "title" in classes:
                    self._campo, self._campo_depth = "titulo", self._div_depth

        elif tag == "li" and self._chapters_depth is not None:
            self._li_depth += 1
            if self._li_depth == 1:
                self._capitulo = {
                    "titulo": "", "subtitulo": "", "autores_texto": "",
                    "link_pdf": "", "link_visualizacao": ""
                }

        elif tag == "a" and self._capitulo is not None and "cmp_download_link" in classes:
            href = atributos.get("href", "").strip()
            if href:
                link_visualizacao = urljoin(self.pagina_url, href)
                self._capitulo["link_visualizacao"] = link_visualizacao
                self._capitulo["link_pdf"] = link_visualizacao.replace(
                    "/catalog/view/", "/catalog/download/", 1
                )

    def handle_data(self, data):
        if self._capitulo is not None and self._campo:
            texto = data.strip()
            if texto:
                atual = self._capitulo[self._campo]
                self._capitulo[self._campo] = f"{atual} {texto}".strip()

    def handle_endtag(self, tag):
        if tag == "div":
            if self._campo_depth == self._div_depth:
                self._campo = None
                self._campo_depth = None
            if self._chapters_depth == self._div_depth:
                self._chapters_depth = None
            self._div_depth = max(0, self._div_depth - 1)

        elif tag == "li" and self._capitulo is not None:
            self._li_depth -= 1
            if self._li_depth == 0:
                capitulo = self._capitulo
                autores = [
                    re.sub(r"\s+", " ", autor).strip()
                    for autor in capitulo.pop("autores_texto").split(",")
                    if autor.strip()
                ]
                capitulo["titulo"] = re.sub(r"\s+", " ", capitulo["titulo"]).strip()
                capitulo["subtitulo"] = re.sub(r"\s+", " ", capitulo["subtitulo"]).strip()
                capitulo["titulo_completo"] = ": ".join(
                    parte for parte in (capitulo["titulo"], capitulo["subtitulo"]) if parte
                )
                capitulo["autores"] = autores
                if capitulo["titulo"] or autores or capitulo["link_pdf"]:
                    self.capitulos.append(capitulo)
                self._capitulo = None
                self._campo = None
                self._campo_depth = None


def extrair_capitulos(pagina_url, session=None):
    """Lê a página da obra no OMP e extrai capítulos, autores e PDFs."""
    if not pagina_url:
        return []
    session = session or requests.Session()
    resposta = session.get(pagina_url, timeout=(10, 60))
    resposta.raise_for_status()
    conteudo = resposta.content.decode("utf-8", errors="replace")
    parser = _ParserCapitulos(pagina_url)
    parser.feed(conteudo)
    parser.close()
    return parser.capitulos


def _pagina(session, token=None):
    parametros = ({"verb": "ListRecords", "resumptionToken": token} if token else
                  {"verb": "ListRecords", "metadataPrefix": METADATA_PREFIX})
    resposta = session.get(OAI_URL, params=parametros, timeout=(10, 120))
    resposta.raise_for_status()
    try:
        raiz = ET.fromstring(resposta.content)
    except (ET.ParseError, ValueError) as erro:
        raise RuntimeError("A Editora IBICT retornou XML OAI-PMH inválido.") from erro

    oai = _elemento_dict(raiz)
    erro_oai = oai.get("error") if isinstance(oai, dict) else None
    if erro_oai is not None:
        codigo = erro_oai.get("@code", "erro OAI-PMH") if isinstance(erro_oai, dict) else "erro OAI-PMH"
        mensagem = erro_oai.get("#text", "") if isinstance(erro_oai, dict) else str(erro_oai)
        raise RuntimeError(f"{codigo}: {mensagem}".strip())
    list_records = oai.get("ListRecords")
    if not isinstance(list_records, dict):
        raise RuntimeError("Resposta sem o elemento ListRecords.")
    return resposta.content, list_records


def _registro_completo(registro, xml_pagina: bytes):
    """Mantém a estrutura original e oferece campos úteis para indexação."""
    header = registro.get("header") or {}
    identifier = str(header.get("identifier") or "").strip()
    metadados = registro.get("metadata")
    publicacao = extrair_publicacao(registro)
    if publicacao is None:
        return None
    return {
        "identifier": identifier,
        "datestamp": header.get("datestamp"),
        "setSpec": _lista(header.get("setSpec")),
        "deleted": False,
        "publication": publicacao,
        "header": header,
        "metadata": metadados,
        "about": _lista(registro.get("about")),
        "oai_record": registro,
        # O registro estruturado acima conserva todo o conteúdo. Este campo
        # informa a origem; o XML integral de cada página fica no consolidado.
        "source": OAI_URL,
    }


def harvest(session=None, data_lake=None):
    session = session or requests.Session()
    raiz = Path(data_lake) if data_lake else DATA_LAKE
    editora_file = raiz / "Editora" / "editora_ibict.json"
    books_dir = raiz / "Books"

    registros = []
    paginas_xml = []
    token = None
    tokens = set()
    pagina = 0
    removidos = 0

    while True:
        pagina += 1
        xml, list_records = _pagina(session, token)
        paginas_xml.append(xml.decode("utf-8", errors="replace"))
        for registro in _lista(list_records.get("record")):
            if not isinstance(registro, dict):
                continue
            obra = _registro_completo(registro, xml)
            if obra is None:
                removidos += 1
                continue
            try:
                obra["publication"]["capitulos"] = extrair_capitulos(
                    obra["publication"]["link_fonte"], session
                )
            except (requests.RequestException, UnicodeError, ValueError) as erro:
                obra["publication"]["capitulos"] = []
                obra["publication"]["erro_capitulos"] = str(erro)
            registros.append(obra)
            pasta = books_dir / _id_pasta(obra["identifier"])
            _escrever_json(pasta / "metadata.json", obra)
            _escrever_json(pasta / "metadata_process.json", obra["publication"])

        resumption = list_records.get("resumptionToken")
        proximo = (resumption.get("#text") if isinstance(resumption, dict) else resumption) or ""
        proximo = str(proximo).strip()
        if not proximo:
            break
        if proximo in tokens:
            raise RuntimeError("O servidor repetiu um resumptionToken; coleta interrompida.")
        tokens.add(proximo)
        token = proximo

    coletado_em = datetime.now(timezone.utc).isoformat()
    consolidado = {
        "publisher": "Editora IBICT",
        "oai_url": OAI_URL,
        "metadata_prefix": METADATA_PREFIX,
        "harvested_at": coletado_em,
        "pages": pagina,
        "total_records": len(registros),
        "ignored_deleted_records": removidos,
        "records": registros,
        "raw_oai_pages": paginas_xml,
    }
    _escrever_json(editora_file, consolidado)
    return {
        "success": True,
        "publisher": "Editora IBICT",
        "records": len(registros),
        "ignored_deleted_records": removidos,
        "pages": pagina,
        "editora_file": str(editora_file),
        "books_dir": str(books_dir),
    }


def run(parametros=None, chat=None, silent=False):
    if parametros:
        return {"success": False, "error": "A task_7000 não recebe parâmetros."}
    try:
        return harvest()
    except requests.RequestException as erro:
        return {"success": False, "error": f"Falha HTTP na coleta: {erro}"}
    except (OSError, RuntimeError) as erro:
        return {"success": False, "error": str(erro)}

