"""Linha de comando. Projeto novo: troque `gerar` pelos comandos do seu pipeline."""

from __future__ import annotations

import json
import logging
from pathlib import Path

import typer

from src import __version__
from src.config import PUBLICAR_DIR
from src.manifesto import gravar_manifesto

app = typer.Typer(add_completion=False, help="KRILL: pipeline que gera arquivos estáticos.")


@app.callback()
def principal() -> None:
    """Com um único comando o typer o achata no app; o callback mantém os subcomandos."""


@app.command()
def versao() -> None:
    """Mostra a versão."""
    typer.echo(__version__)


def _configurar_log(verboso: bool) -> None:
    logging.basicConfig(
        level=logging.DEBUG if verboso else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )


@app.command()
def gerar(
    saida: Path = typer.Option(PUBLICAR_DIR, help="Diretório da publicação."),
    chaves: str = typer.Option("a,b", help="Partições de exemplo, separadas por vírgula."),
    verboso: bool = typer.Option(False, "--verboso", "-v"),
) -> None:
    """Exemplo: grava um JSON por partição e o manifest por último."""
    _configurar_log(verboso)
    saida.mkdir(parents=True, exist_ok=True)
    particoes: dict[str, tuple[Path, int]] = {}
    for chave in sorted({c.strip().lower() for c in chaves.split(",") if c.strip()}):
        itens = [{"chave": chave, "i": i} for i in range(3)]
        destino = saida / f"itens_{chave}.json"
        destino.write_text(json.dumps(itens, ensure_ascii=False), encoding="utf-8")
        particoes[chave] = (destino, len(itens))
    manifesto = gravar_manifesto(saida, particoes)
    typer.echo(f"{manifesto['total']} itens em {len(particoes)} chave(s) em {saida}")


if __name__ == "__main__":
    app()
