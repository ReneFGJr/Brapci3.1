"""Consulta de revistas e controle da coleta OAI-PMH da BRAPCI."""

from datetime import date

import xmltodict

from lib.database import conectar


def getID(ID):
    with conectar() as conexao, conexao.cursor() as cursor:
        cursor.execute("SELECT * FROM brapci.source_source WHERE id_jnl = %s", (ID,))
        return cursor.fetchone() or []


def dados_coleta(id_jnl):
    with conectar() as conexao, conexao.cursor() as cursor:
        cursor.execute(
            "SELECT id_jnl, jnl_url_oai, jnl_oai_last_harvesting, jnl_name, "
            "jnl_oai_token, jnl_historic FROM brapci.source_source WHERE id_jnl = %s",
            (id_jnl,),
        )
        return cursor.fetchall()


def update(jnl, status, token):
    with conectar() as conexao, conexao.cursor() as cursor:
        if token:
            cursor.execute(
                "UPDATE brapci.source_source SET jnl_oai_token = %s WHERE id_jnl = %s",
                (token, jnl),
            )
        else:
            hoje = date.today()
            cursor.execute(
                "UPDATE brapci.source_source SET jnl_oai_token = '', update_at = %s, "
                "jnl_oai_status = %s, jnl_oai_last_harvesting = %s WHERE id_jnl = %s",
                (hoje.strftime("%Y%m%d"), status, hoje, jnl),
            )
        conexao.commit()


def token(xml):
    pagina = xmltodict.parse(xml["content"])["OAI-PMH"]["ListIdentifiers"]
    valor = pagina.get("resumptionToken")
    if isinstance(valor, dict):
        valor = valor.get("#text")
    return (valor or "").strip()
