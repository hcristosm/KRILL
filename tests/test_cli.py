from __future__ import annotations

from typer.testing import CliRunner

from src import __version__
from src.cli import app

runner = CliRunner()


def test_versao():
    resultado = runner.invoke(app, ["versao"])
    assert resultado.exit_code == 0
    assert resultado.stdout.strip() == __version__


def test_gerar_grava_arquivos_e_manifest(tmp_path):
    import json

    resultado = runner.invoke(app, ["gerar", "--saida", str(tmp_path), "--chaves", "x,y"])
    assert resultado.exit_code == 0, resultado.stdout
    manifesto = json.loads((tmp_path / "manifest.json").read_text())
    assert manifesto["total"] == 6
    assert set(manifesto["chaves"]) == {"x", "y"}
    assert (tmp_path / "itens_x.json").is_file()
