#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""Visualiza e edita o Markdown de um work no repositório."""

from pathlib import Path
import re

from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from tasks.task_0002 import ler_tecla


console = Console()
PAGE_LINES = 30
LAST_WORK_ID = None
IMAGE_MARKER_RE = re.compile(r"<!--\s*image\s*-->", re.IGNORECASE)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
REPOSITORY_DIR = PROJECT_ROOT / "public" / "_repository"

TASK = {
    "id": 3,
    "name": "Work",
    "description": "Visualiza e edita o arquivo Markdown de um work.",
    "patterns": ["work", "work edit", "editar work"],
    "parameters": [
        {"name": "acao", "type": "string", "required": False},
        {"name": "id", "type": "integer", "required": False},
    ],
}


def caminho_markdown(work_id, repository_dir=None):
    """Monta o caminho do Markdown usando a estrutura de diretórios do repositório."""
    identifier = validar_id(work_id)
    if repository_dir is None:
        repository_dir = REPOSITORY_DIR
    padded_id = f"{identifier:08d}"
    partes = [padded_id[index:index + 2] for index in range(0, 8, 2)]
    filename = f"work_{padded_id}#00000.md"
    return Path(repository_dir).joinpath(*partes, filename)


def validar_id(value):
    try:
        identifier = int(str(value).strip())
    except (TypeError, ValueError):
        raise ValueError("O ID do work deve ser um número inteiro.") from None
    if identifier <= 0:
        raise ValueError("O ID do work deve ser maior que zero.")
    if identifier > 99_999_999:
        raise ValueError("O ID do work deve ter no máximo oito dígitos.")
    return identifier


def salvar_markdown(path, linhas, newline_final):
    conteudo = "\n".join(linhas)
    if newline_final:
        conteudo += "\n"
    Path(path).write_text(conteudo, encoding="utf-8")


def remover_linhas_image(linhas):
    restantes = [linha for linha in linhas if not IMAGE_MARKER_RE.search(linha)]
    return restantes, len(linhas) - len(restantes)


def remover_linhas_repetidas(linhas):
    primeiras = {}
    repeticoes = []
    for numero, linha in enumerate(linhas, start=1):
        if not linha.strip() or linha.lstrip().casefold().startswith("fonte"):
            continue
        if linha in primeiras:
            repeticoes.append((primeiras[linha], numero, linha))
        else:
            primeiras[linha] = numero

    linhas_repetidas = {numero for _, numero, _ in repeticoes}
    restantes = [
        linha for numero, linha in enumerate(linhas, start=1)
        if numero not in linhas_repetidas
    ]
    return restantes, repeticoes


def _obter_id(parametros, silent):
    global LAST_WORK_ID

    if len(parametros) > 1:
        raise ValueError("Uso: work [edit] [ID].")

    if parametros:
        identifier = validar_id(parametros[0])
    else:
        if silent:
            raise ValueError("Informe o ID do work.")
        atual = f" [{LAST_WORK_ID}]" if LAST_WORK_ID is not None else ""
        resposta = console.input(f"Informe o ID do work{atual}: ").strip()
        if not resposta:
            if LAST_WORK_ID is None:
                raise ValueError("O ID do work é obrigatório.")
            identifier = LAST_WORK_ID
        else:
            identifier = validar_id(resposta)

    LAST_WORK_ID = identifier
    return identifier


def _opcoes_menu(editando):
    opcoes = [
        ("Próxima página", "next"),
        ("Página anterior", "previous"),
    ]
    if editando:
        opcoes.extend([
            ("Editar linha", "edit_line"),
            ("Inserir linha", "insert_line"),
            ("Excluir linha", "delete_line"),
            ("Excluir linhas <!--image -->", "remove_image_markers"),
            ("Excluir linhas repetidas", "remove_duplicate_lines"),
            ("Salvar alterações", "save"),
            ("Voltar à visualização", "view"),
        ])
    else:
        opcoes.append(("Editar Markdown", "edit"))
    opcoes.append(("Sair", "quit"))
    return opcoes


def _mostrar_painel(path, linhas, pagina, modo, opcoes, selecionado):
    inicio = pagina * PAGE_LINES
    fim = min(inicio + PAGE_LINES, len(linhas))
    texto = Text(no_wrap=True, overflow="ellipsis")
    for numero in range(inicio, fim):
        texto.append(f"{numero + 1:>5} │ ", style="dim cyan")
        conteudo_linha = linhas[numero]
        texto.append(
            conteudo_linha,
            style="blue" if conteudo_linha.startswith("#") else None,
        )
        if numero < fim - 1:
            texto.append("\n")

    documento = Panel(
        texto,
        title=f"Markdown • {path.name} • linhas {inicio + 1}-{fim}/{len(linhas)}",
        border_style="cyan",
    )

    tabela_menu = Table(show_header=False, box=None, padding=(0, 1), expand=True)
    tabela_menu.add_column("Cursor", style="bold cyan", justify="center", width=2)
    tabela_menu.add_column("Opção")
    for indice, (rotulo, _) in enumerate(opcoes):
        cursor = "❯" if indice == selecionado else " "
        estilo = "bold reverse" if indice == selecionado else None
        tabela_menu.add_row(cursor, rotulo, style=estilo)
    menu = Panel(tabela_menu, title=f"Work • {modo}", border_style="green")

    layout = Table.grid(expand=True, padding=(0, 0))
    layout.add_column(ratio=1)
    layout.add_column(ratio=3)
    layout.add_row(menu, documento)
    console.clear()
    console.print(layout)
    console.print("[dim]Escolha: ↑/↓ mover • Enter selecionar • Esc sair[/dim]")


def _solicitar_linha(rotulo, minimo, maximo):
    while True:
        valor = console.input(f"{rotulo} ({minimo}-{maximo}): ").strip()
        try:
            numero = int(valor)
        except ValueError:
            console.print("[yellow]Informe um número de linha válido.[/yellow]")
            continue
        if minimo <= numero <= maximo:
            return numero
        console.print(f"[yellow]A linha deve estar entre {minimo} e {maximo}.[/yellow]")


def _editar(path, conteudo, modo="view"):
    linhas = conteudo.splitlines()
    if not linhas:
        linhas = [""]
    newline_final = conteudo.endswith("\n")
    pagina = 0
    alterado = False
    editando = modo == "edit"
    selecionado = 0

    while True:
        total_paginas = max(1, (len(linhas) + PAGE_LINES - 1) // PAGE_LINES)
        pagina = min(pagina, total_paginas - 1)
        opcoes = _opcoes_menu(editando)
        selecionado = min(selecionado, len(opcoes) - 1)
        _mostrar_painel(
            path,
            linhas,
            pagina,
            "Edição" if editando else "Visualização",
            opcoes,
            selecionado,
        )
        tecla = ler_tecla()

        if tecla == "up":
            selecionado = (selecionado - 1) % len(opcoes)
            continue
        if tecla == "down":
            selecionado = (selecionado + 1) % len(opcoes)
            continue
        if tecla == "back":
            escolha = "quit"
        elif tecla == "enter":
            escolha = opcoes[selecionado][1]
        else:
            continue

        if escolha == "next":
            pagina = min(pagina + 1, total_paginas - 1)
        elif escolha == "previous":
            pagina = max(pagina - 1, 0)
        elif escolha == "edit":
            editando = True
            selecionado = 0
        elif escolha == "edit_line":
            numero = _solicitar_linha("Linha para editar", 1, len(linhas))
            novo_texto = console.input("Novo conteúdo (\\q cancela): ")
            if novo_texto != r"\q":
                linhas[numero - 1] = novo_texto
                alterado = True
        elif escolha == "view":
            editando = False
            selecionado = 0
        elif escolha == "insert_line":
            numero = _solicitar_linha("Inserir antes da linha", 1, len(linhas) + 1)
            linhas.insert(numero - 1, console.input("Conteúdo da nova linha: "))
            alterado = True
        elif escolha == "delete_line":
            numero = _solicitar_linha("Linha para excluir", 1, len(linhas))
            linha_excluida = linhas[numero - 1]
            linhas = [linha for linha in linhas if linha != linha_excluida]
            if not linhas:
                linhas.append("")
            alterado = True
        elif escolha == "remove_image_markers":
            linhas, removidas = remover_linhas_image(linhas)
            if not linhas:
                linhas = [""]
            if removidas:
                alterado = True
                console.print(
                    f"[green]{removidas} linha(s) com marcação de imagem removida(s).[/green]"
                )
            else:
                console.print("[yellow]Nenhuma linha com marcação de imagem encontrada.[/yellow]")
        elif escolha == "remove_duplicate_lines":
            restantes, repeticoes = remover_linhas_repetidas(linhas)
            if not repeticoes:
                console.print("[yellow]Nenhuma linha repetida encontrada.[/yellow]")
                continue

            tabela = Table(title="Linhas repetidas encontradas")
            tabela.add_column("Linha original", justify="right")
            tabela.add_column("Linha repetida", justify="right")
            tabela.add_column("Conteúdo")
            for original, repetida, conteudo in repeticoes:
                tabela.add_row(str(original), str(repetida), Text(conteudo))
            console.print(tabela)

            confirmar = console.input(
                "Excluir as ocorrências repetidas listadas? [s/N]: "
            ).strip().casefold()
            if confirmar in ("s", "sim", "y", "yes"):
                linhas = restantes or [""]
                alterado = True
                console.print(f"[green]{len(repeticoes)} ocorrência(s) repetida(s) removida(s).[/green]")
            else:
                console.print("[yellow]Remoção cancelada.[/yellow]")
        elif escolha == "save":
            salvar_markdown(path, linhas, newline_final)
            alterado = False
            console.print(f"[green]Markdown salvo: {path}[/green]")
        elif escolha == "quit":
            if alterado:
                confirmar = console.input(
                    "Há alterações não salvas. Salvar antes de sair? [s/N]: "
                ).strip().lower()
                if confirmar in ("s", "sim", "y", "yes"):
                    salvar_markdown(path, linhas, newline_final)
                elif confirmar not in ("n", "não", "nao", "no", ""):
                    continue
            return
        else:
            console.print("[yellow]Escolha uma opção do submenu.[/yellow]")


def run(parametros=None, chat=None, silent=False):
    del chat
    parametros = list(parametros or [])
    acao = "view"
    if parametros and str(parametros[0]).casefold() in (
        "edit", "editar", "view", "ver", "visualizar"
    ):
        acao = "edit" if str(parametros.pop(0)).casefold() in ("edit", "editar") else "view"

    try:
        work_id = _obter_id(parametros, silent)
        path = caminho_markdown(work_id)
        if not path.is_file():
            return {"success": False, "error": f"Arquivo Markdown não encontrado: {path}"}
        conteudo = path.read_text(encoding="utf-8")
        if silent:
            return {
                "success": True,
                "id": work_id,
                "path": str(path),
                "markdown": conteudo,
                "mode": acao,
            }
        _editar(path, conteudo, modo=acao)
        return {"success": True, "id": work_id, "path": str(path)}
    except (EOFError, OSError, ValueError) as error:
        return {"success": False, "error": str(error)}


if __name__ == "__main__":
    import sys

    print(run(parametros=sys.argv[1:]))
