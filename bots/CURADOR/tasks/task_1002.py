"""Coleta ListIdentifiers dos provedores OAI-PMH cadastrados na BRAPCI."""

import os
import sys
from contextlib import nullcontext, redirect_stdout
from pathlib import Path
from xml.parsers.expat import ExpatError


TASK = {
    "id": 1002,
    "name": "Harvesting OAI-PMH",
    "description": "Coleta da fila ou por ID com harvesting journal '123'.",
    "patterns": ["oai-pmh harvesting journal", "oai-pmh harvesting",
                 "harvesting journal", "harvesting"],
    "parameters": [{"name": "id_jnl", "type": "integer", "required": False}],
}


def ListIdentiers(id_jnl=None):
    # Os módulos do ROBOTi usam imports absolutos entre arquivos irmãos.
    sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ROBOTi"))
    try:
        import database
        import mod_listidentify
        import mod_setSpec
        import mod_source
        import oai_journal
        import oaipmh_ListIdentifiers as oai
        import roboti_task
    finally:
        sys.path.pop(0)

    if id_jnl is None:
        if not roboti_task.task_active("HARVESTING"):
            return {"success": False, "error": "HARVESTING inativo."}
        reg = roboti_task.nextHarvesting()
        if not reg:
            roboti_task.task_remove("HARVESTING")
            roboti_task.task_start("GETRECORD")
            return {"success": True, "message": "Fila vazia. GETRECORD iniciado."}
    else:
        reg = database.query(
            "SELECT id_jnl, jnl_url_oai, jnl_oai_last_harvesting, jnl_name, "
            "jnl_oai_token FROM brapci.source_source WHERE id_jnl = %s",
            (id_jnl,),
        )
        if not reg:
            return {"success": False, "error": f"Revista {id_jnl} não encontrada."}

    jnl, url, ultima, nome, token = reg[0]
    if not url or not url.strip():
        return {"success": False, "error": f"Revista {jnl} sem URL OAI-PMH."}

    token = (token or "").strip()
    if not token:
        oai_journal.getSetSpec(url, jnl)
    tokens = set()
    total = 0
    while True:
        tokens.add(token)
        xml = oai.get((jnl, url, ultima, nome, token))
        if xml["status"] != "200":
            if not token:
                mod_source.update(jnl, xml["status"], "")
            return {"success": False, "id_jnl": jnl, "status": xml["status"]}

        # Valide a página antes que o ROBOTi possa limpar o token por erro de XML.
        try:
            proximo = mod_source.token(xml)
        except (ExpatError, KeyError, TypeError, AttributeError):
            return {"success": False, "id_jnl": jnl,
                    "error": "Resposta ListIdentifiers inválida. Verifique o token OAI-PMH."}
        if proximo and proximo in tokens:
            return {"success": False, "id_jnl": jnl, "error": "Token OAI-PMH repetido."}

        sets = mod_setSpec.process(oai.xml_setSpec(xml), reg)
        ids = oai.xml_identifies(xml, sets, jnl)
        mod_listidentify.registers(ids, jnl)
        total += len(ids)
        token = proximo
        mod_source.update(jnl, "100", token)
        if not token:
            return {"success": True, "id_jnl": jnl, "identifiers": total}


def run(parametros=None, chat=None, silent=False):
    args = list(parametros or [])
    if args and str(args[0]).lower() == "harvesting":
        args = args[1:]
    if args and str(args[0]).lower() == "journal":
        args = args[1:]
        if not args:
            return {"success": False, "error": "Informe o ID da revista."}

    id_jnl = None
    if args:
        valor = str(args[0])
        if len(args) != 1 or not valor.isdecimal() or int(valor) <= 0:
            return {"success": False, "error": "Use harvesting journal '123'."}
        id_jnl = int(valor)

    # Mantém a saída JSON da linha de comando livre dos prints do ROBOTi.
    try:
        with open(os.devnull, "w") if silent else nullcontext() as destino:
            with redirect_stdout(destino) if silent else nullcontext():
                return ListIdentiers(id_jnl)
    except SystemExit:
        return {"success": False, "error": "O ROBOTi interrompeu a coleta OAI-PMH."}
    except ImportError as erro:
        return {"success": False, "error": str(erro)}
