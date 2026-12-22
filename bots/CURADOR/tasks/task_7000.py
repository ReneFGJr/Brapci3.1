"""Harvesting completo do OAI-PMH da Editora IBICT para o DataLake."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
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
    return {
        "identifier": identifier,
        "datestamp": header.get("datestamp"),
        "setSpec": _lista(header.get("setSpec")),
        "deleted": header.get("@status") == "deleted",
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

    while True:
        pagina += 1
        xml, list_records = _pagina(session, token)
        paginas_xml.append(xml.decode("utf-8", errors="replace"))
        for registro in _lista(list_records.get("record")):
            if not isinstance(registro, dict):
                continue
            obra = _registro_completo(registro, xml)
            registros.append(obra)
            pasta = books_dir / _id_pasta(obra["identifier"])
            _escrever_json(pasta / "metadata.json", obra)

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
        "records": registros,
        "raw_oai_pages": paginas_xml,
    }
    _escrever_json(editora_file, consolidado)
    return {
        "success": True,
        "publisher": "Editora IBICT",
        "records": len(registros),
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

