"""Painel de acompanhamento da coleta OAI-PMH."""

from time import monotonic

from rich import box
from rich.live import Live
from rich.table import Table
from rich.text import Text


class PainelColeta:
    def __init__(self, revista, console):
        jnl, url, ultima, nome, token = revista
        self.dados = (
            ("Revista", f"{jnl} · {nome}"),
            ("URL OAI-PMH", url),
            ("Última coleta", str(ultima or "Sem registro")),
            ("Modo", "Retomada com token" if token else "Nova coleta"),
        )
        self.console = console
        self.inicio = monotonic()
        self.etapa = "Preparando coleta"
        self.cor = "bright_cyan"
        self.pagina = 1
        self.progresso = "Aguardando dados"
        self.total = 0
        self.processados = 0
        self.historico = ()
        self.confirmados = ()

    def registrar(self, atual, quantidade, codigo=None, identifier=None, resultado=None):
        self.processados = self.total + atual
        self.progresso = f"{atual} de {quantidade} identificadores"
        if identifier:
            self.historico = ((codigo, identifier, resultado),) + self.historico[:9]

    def confirmar(self, quantidade):
        self.confirmados = self.historico
        self.total += quantidade

    def tabela(self):
        segundos = int(monotonic() - self.inicio)
        minutos, segundos = divmod(segundos, 60)
        horas, minutos = divmod(minutos, 60)
        tabela = Table(box=box.ROUNDED, expand=True, border_style=self.cor,
                       header_style="bold " + self.cor)
        tabela.add_column("CURADOR", width=16, no_wrap=True, style="bold")
        tabela.add_column("Coleta OAI-PMH", ratio=1, no_wrap=True, overflow="ellipsis")
        for campo, valor in self.dados:
            tabela.add_row(campo, Text(" ".join(valor.split())))
        tempo = f"{horas:02}:{minutos:02}:{segundos:02}"
        tabela.add_row(f"Página {self.pagina}", self.progresso)
        contador = f"{self.processados:,}".replace(",", ".")
        tabela.add_row("Registros", Text(f"{contador}   ·   Tempo {tempo}", style="bold cyan"))
        tabela.add_row("Situação", Text(self.etapa, style="bold " + self.cor))
        tabela.add_section()
        tabela.add_row("Últimos 10", "ID interno · Identificador OAI-PMH", style="bold cyan")
        cores = {"Novo": "green", "Atualizado": "yellow", "Sem modificação": "default"}
        historico = self.historico
        for codigo, identifier, resultado in historico:
            tabela.add_row(Text(resultado, style=cores[resultado]),
                           Text(f"{codigo} · {identifier}", overflow="ellipsis", no_wrap=True))
        for _ in range(10 - len(historico)):
            tabela.add_row("", "")
        return tabela

    def acompanhar(self, coleta, revista):
        if self.console is None:
            return coleta(revista, self)
        if self.console.is_interactive:
            self.console.clear()
        else:
            self.console.print(self.tabela())
        with Live(console=self.console, get_renderable=self.tabela, refresh_per_second=4,
                  redirect_stdout=False, redirect_stderr=False) as live:
            if self.console.is_interactive:
                live.refresh()
            try:
                resultado = coleta(revista, self)
            except (Exception, KeyboardInterrupt, SystemExit):
                self.processados = self.total
                self.historico = self.confirmados
                self.etapa = "Coleta interrompida"
                self.cor = "red"
                raise
            if resultado["success"]:
                self.etapa = resultado["message"]
                self.cor = "green"
            else:
                self.etapa = resultado.get("error") or f"Falha na coleta (código {resultado['status']})"
                self.cor = "red"
            return resultado
