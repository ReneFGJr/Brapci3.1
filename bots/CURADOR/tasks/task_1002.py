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


def ListIdentiers(id_jnl=None, console=None):
    from function import mod_source
    from function.painel_coleta import PainelColeta

    if id_jnl is None:
        # Apenas a fila ainda usa o ROBOTi.
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "ROBOTi"))
        try:
            import roboti_task
        finally:
            sys.path.pop(0)

        if not roboti_task.task_active("HARVESTING"):
            return {"success": False, "error": "HARVESTING inativo."}
        reg = roboti_task.nextHarvesting()
        if not reg:
            roboti_task.task_remove("HARVESTING")
            roboti_task.task_start("GETRECORD")
            return {"success": True, "message": "Fila vazia. GETRECORD iniciado."}
    else:
        reg = mod_source.dados_coleta(id_jnl)
        if not reg:
            return {"success": False, "error": f"Revista {id_jnl} não encontrada."}

    # A fila do ROBOTi já filtra jnl_historic = 0 e retorna apenas cinco campos.
    jnl, url, ultima, nome, token, *historico = reg[0]
    if historico and historico[0] in (1, "1"):
        mensagem = f"Revista {jnl} histórica (202). Coleta ignorada."
        if console:
            console.print(mensagem, style="cyan")
        return {"success": True, "id_jnl": jnl, "status": "202", "ignored": True,
                "identifiers": 0, "message": mensagem}
    if not url or not url.strip():
        return {"success": False, "error": f"Revista {jnl} sem URL OAI-PMH."}

    revista = (jnl, url, ultima, nome, (token or "").strip())
    return PainelColeta(revista, console).acompanhar(_coletar, revista)


def _coletar(revista, painel):
    from function import mod_listidentify, mod_setSpec, mod_source, oai_journal
    from function import oaipmh_ListIdentifiers as oai

    jnl, url, ultima, nome, token = revista
    if not token:
        painel.etapa = "Consultando conjuntos da revista"
        oai_journal.getSetSpec(url, jnl)
    tokens = set()
    while True:
        tokens.add(token)
        painel.pagina = len(tokens)
        painel.progresso = "Aguardando dados"
        painel.etapa = "Buscando identificadores"
        xml = oai.get((jnl, url, ultima, nome, token))
        if xml["status"] != "200":
            if not token:
                mod_source.update(jnl, xml["status"], "")
            return {"success": False, "id_jnl": jnl, "status": xml["status"]}

        # Só avance o token após registrar a página inteira.
        try:
            proximo = mod_source.token(xml)
        except (ExpatError, KeyError, TypeError, AttributeError):
            return {"success": False, "id_jnl": jnl,
                    "error": "Resposta ListIdentifiers inválida. Verifique o token OAI-PMH."}
        if proximo and proximo in tokens:
            return {"success": False, "id_jnl": jnl, "error": "Token OAI-PMH repetido."}

        dados_sets = oai.xml_setSpec(xml)
        if not dados_sets["status"]:
            return {"success": False, "id_jnl": jnl,
                    "error": "Não foi possível ler os conjuntos da página OAI-PMH."}
        painel.etapa = "Processando conjuntos"
        sets = mod_setSpec.process(dados_sets, [revista])
        ids = oai.xml_identifies(xml, sets, jnl)
        painel.etapa = "Gravando identificadores"
        painel.registrar(0, len(ids))
        mod_listidentify.registers(ids, jnl, progresso=painel.registrar)
        painel.confirmar(len(ids))
        painel.etapa = "Salvando progresso"
        token = proximo
        mod_source.update(jnl, "100", token)
        if not token:
            return {"success": True, "id_jnl": jnl, "identifiers": painel.total,
                    "message": "Coleta concluída com sucesso!"}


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
                from rich.console import Console
                console = Console(stderr=silent) if not silent or sys.stderr.isatty() else None
                resultado = ListIdentiers(id_jnl, console)
                if chat and not silent and "id_jnl" in resultado:
                    return None  # O painel já exibiu o resultado no chat.
                return resultado
    except SystemExit:
        return {"success": False, "error": "O ROBOTi interrompeu a coleta OAI-PMH."}
    except ImportError as erro:
        return {"success": False, "error": str(erro)}
