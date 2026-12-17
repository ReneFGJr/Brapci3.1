"""Revalida a primeira página de ListIdentifiers sem avançar a coleta."""

from datetime import date
from urllib.parse import parse_qsl, urlencode, urlsplit
from xml.etree import ElementTree as ET

import requests
from rich.console import Console
from rich.table import Table
from rich.text import Text


TASK = {
    "id": 1003,
    "name": "Verificar links OAI-PMH",
    "description": "Revalidar os links OAI-PMH das publicações ativas",
    "patterns": ["oai-pmh link check"],
    "parameters": [],
}

STATUS = {
    200: "Sucesso na coleta",
    202: "Revista histórica",
    590: "Link inválido",
    404: "Página não localizada",
    403: "Link não responde ou acesso negado",
    402: "Serviço OAI-PMH não encontrado",
}
ATIVAS = "jnl_active = 1"
MESMO_CADASTRO = f"id_jnl = %s AND {ATIVAS} AND jnl_historic <=> %s AND jnl_url_oai <=> %s"
OAI = "{http://www.openarchives.org/OAI/2.0/}"


def _endpoint(url):
    url = (url or "").strip()
    partes = urlsplit(url)
    if (partes.scheme not in ("http", "https") or not partes.hostname
            or partes.username is not None or partes.port == 0
            or any(c.isspace() for c in url) or "\\" in partes.netloc):
        raise ValueError("Link inválido")
    # Preserva parâmetros próprios da revista e remove os de uma coleta anterior.
    reservados = {"verb", "metadataprefix", "resumptiontoken", "from", "until", "set", "identifier"}
    query = [(k, v) for k, v in parse_qsl(partes.query, keep_blank_values=True)
             if k.lower() not in reservados]
    return partes._replace(query=urlencode(query), fragment="").geturl()


def verificar(url):
    try:
        endpoint = _endpoint(url)
    except ValueError:
        return 590
    try:
        resposta = requests.get(
            endpoint, params={"verb": "ListIdentifiers", "metadataPrefix": "oai_dc"},
            timeout=(5, 20),
        )
    except (requests.exceptions.InvalidURL, requests.exceptions.InvalidSchema,
            requests.exceptions.MissingSchema, requests.TooManyRedirects):
        return 590
    except requests.RequestException:
        return 403

    if resposta.status_code in (404, 410):
        return 404
    if resposta.status_code in (401, 403, 408, 429) or resposta.status_code >= 500:
        return 403
    if resposta.status_code != 200:
        return 402
    try:
        raiz = ET.fromstring(resposta.content)
    except (ET.ParseError, LookupError, ValueError):
        return 402
    if raiz.tag != OAI + "OAI-PMH":
        return 402
    erro = raiz.find(OAI + "error")
    if erro is not None:
        # Um repositório vazio também pode responder corretamente à consulta.
        return 200 if erro.get("code") == "noRecordsMatch" else 402
    for header in raiz.iterfind(f"{OAI}ListIdentifiers/{OAI}header"):
        if all((header.findtext(OAI + campo) or "").strip()
               for campo in ("identifier", "datestamp")):
            return 200
    return 402


def revalidar(db, console=None):
    with db.cursor() as cursor:
        cursor.execute(
            "SELECT id_jnl, jnl_name, jnl_url_oai, jnl_historic FROM brapci.source_source "
            f"WHERE {ATIVAS} ORDER BY id_jnl"
        )
        revistas = cursor.fetchall()
        db.commit()
        contagem = dict.fromkeys(STATUS, 0)
        ignoradas = 0
        if console:
            console.print(f"Publicações ativas: {len(revistas)}")
        for indice, (jnl, nome, url, historica) in enumerate(revistas, 1):
            titulo = f"{indice}/{len(revistas)} · {jnl} · {nome}"
            if console:
                console.print(Text(titulo), end="  ")
            codigo = 202 if historica in (1, "1") else verificar(url)
            cadastro = (jnl, historica, url)
            # Confere novamente a situação e o link após a requisição externa.
            cursor.execute(
                "UPDATE brapci.source_source SET jnl_oai_status = %s, update_at = %s "
                f"WHERE {MESMO_CADASTRO}",
                (str(codigo), date.today().strftime("%Y%m%d"), *cadastro),
            )
            if not cursor.rowcount:
                # O MySQL também retorna zero quando o status já era o mesmo.
                cursor.execute(
                    f"SELECT id_jnl FROM brapci.source_source WHERE {MESMO_CADASTRO}", cadastro
                )
                if not cursor.fetchone():
                    db.commit()
                    ignoradas += 1
                    if console:
                        console.print("Cadastro alterado, ignorado.")
                    continue
            db.commit()
            contagem[codigo] += 1
            if console:
                console.print(f"{codigo} · {STATUS[codigo]}", style=_cor(codigo))

    verificadas = sum(contagem.values()) - contagem[202]
    falhas = verificadas - contagem[200]
    if console:
        tabela = Table(title="Resultado final · OAI-PMH", border_style="cyan")
        tabela.add_column("Código")
        tabela.add_column("Resultado")
        tabela.add_column("Total", justify="right")
        for codigo, rotulo in STATUS.items():
            tabela.add_row(str(codigo), rotulo, str(contagem[codigo]),
                           style=_cor(codigo))
        tabela.add_section()
        tabela.add_row("", "Com falha", str(falhas))
        tabela.add_row("", "Links verificados", str(verificadas), style="bold")
        tabela.add_row("", "Ignoradas por alteração no cadastro", str(ignoradas))
        tabela.add_row("", "Total de publicações selecionadas", str(len(revistas)), style="bold cyan")
        console.print(tabela)
    return {"success": True, "campo": "jnl_oai_status", "verificadas": verificadas,
            "total": len(revistas), "sucessos": contagem[200], "falhas": falhas,
            "historicas": contagem[202], "ignoradas": ignoradas, "status": contagem}


def _cor(codigo):
    return {200: "green", 202: "cyan"}.get(codigo, "yellow")


def run(parametros=None, chat=None, silent=False):
    args = [str(p).lower() for p in (parametros or [])]
    if args not in ([], ["link", "check"], ["oai-pmh", "link", "check"]):
        return {"success": False, "error": "Use oai-pmh link check."}
    from lib.database import conectar

    with conectar() as db:
        resultado = revalidar(db, None if silent else Console())
    if not silent and chat and resultado["success"]:
        return None
    return resultado
