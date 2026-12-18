"""Linha de comando. Projeto novo: troque `gerar` pelos comandos do seu pipeline."""

from __future__ import annotations

import typer

from src import __version__

app = typer.Typer(add_completion=False, help="KRILL: pipeline que gera arquivos estáticos.")


@app.callback()
def principal() -> None:
    """Com um único comando o typer o achata no app; o callback mantém os subcomandos."""


@app.command()
def versao() -> None:
    """Mostra a versão."""
    typer.echo(__version__)


if __name__ == "__main__":
    app()
