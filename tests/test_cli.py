from __future__ import annotations

from typer.testing import CliRunner

from src import __version__
from src.cli import app

runner = CliRunner()


def test_versao():
    resultado = runner.invoke(app, ["versao"])
    assert resultado.exit_code == 0
    assert resultado.stdout.strip() == __version__
