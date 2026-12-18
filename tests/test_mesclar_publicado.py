from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from scripts.conferir_publicacao import contar_manifesto
from scripts.mesclar_publicado import main, resolver_piso
from src.manifesto import gravar_manifesto


def _gerar(d: Path, contagens: dict[str, int], extras: bool = False) -> Path:
    d.mkdir(parents=True, exist_ok=True)
    particoes = {}
    for chave, n in contagens.items():
        p = d / f"itens_{chave}.json"
        p.write_text(json.dumps(list(range(n))))
        if extras:
            (d / f"series_{chave}.json").write_text("[]")
        particoes[chave] = (p, n)
    gravar_manifesto(d, particoes)
    return d


def _manifesto(d: Path) -> dict:
    return json.loads((d / "manifest.json").read_text())


@pytest.fixture
def dirs(tmp_path):
    publicado = _gerar(tmp_path / "pub", {"a": 2, "b": 3, "c": 4}, extras=True)
    return publicado, tmp_path / "atual"


def test_preserva_chave_que_falhou_hoje(dirs):
    publicado, atual = dirs
    _gerar(atual, {"a": 5, "b": 5})
    assert main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", "a,b,c",
                 "--padrao", "series_{chave}.json"]) == 0
    m = _manifesto(atual)
    assert set(m["chaves"]) == {"a", "b", "c"}
    assert m["chaves"]["c"]["preservado_de"] == _manifesto(publicado)["gerado_em"]
    assert "preservado_de" not in m["chaves"]["a"]
    assert (atual / "itens_c.json").is_file() and (atual / "series_c.json").is_file()
    assert contar_manifesto(atual / "manifest.json") == 14  # o manifest segue válido para a guarda


def test_dado_novo_ganha_do_velho(dirs):
    publicado, atual = dirs
    _gerar(atual, {"a": 9, "b": 9, "c": 9})
    main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", "a,b,c"])
    assert json.loads((atual / "itens_a.json").read_text()) == list(range(9))


def test_nao_preserva_fora_do_escopo(dirs):
    publicado, atual = dirs
    _gerar(atual, {"a": 5, "b": 5})
    main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", "a,b"])
    assert "c" not in _manifesto(atual)["chaves"]


def test_escopo_lido_de_manifest_da_fonte(dirs, tmp_path):
    publicado, atual = dirs
    _gerar(atual, {"a": 5, "b": 5})
    fonte = tmp_path / "fonte.json"
    fonte.write_text(json.dumps({"chaves": {"a": {}, "b": {}, "c": {}}}))
    main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", str(fonte)])
    assert "c" in _manifesto(atual)["chaves"]


def test_nao_preserva_chave_sem_arquivo(dirs):
    publicado, atual = dirs
    (publicado / "itens_c.json").unlink()
    _gerar(atual, {"a": 5, "b": 5})
    main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", "a,b,c"])
    assert "c" not in _manifesto(atual)["chaves"]


def test_preserva_avulso_que_o_run_nao_gerou(dirs):
    publicado, atual = dirs
    (publicado / "indice.json").write_text("{}")
    _gerar(atual, {"a": 5, "b": 5, "c": 5})
    main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", "a,b,c",
          "--avulso", "indice.json"])
    assert (atual / "indice.json").is_file()


@pytest.mark.parametrize("manifesto", [None, {}])
def test_recusa_run_sem_chave_nenhuma(dirs, manifesto):
    publicado, atual = dirs
    atual.mkdir()
    if manifesto is not None:
        gravar_manifesto(atual, manifesto)
    assert main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", "a,b,c"]) == 1


def test_recusa_run_degenerado_abaixo_do_piso(dirs):
    publicado, atual = dirs
    _gerar(atual, {"a": 5})  # 1 de 3 = 33% < 60%
    assert main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", "a,b,c"]) == 1
    assert set(_manifesto(atual)["chaves"]) == {"a"}  # nada foi mesclado


def test_piso_mede_contra_as_pedidas(dirs):
    publicado, atual = dirs
    _gerar(atual, {"a": 5})
    assert main(["--publicado", str(publicado), "--atual", str(atual), "--escopo", "a,b,c",
                 "--pedidas", "a"]) == 0


def test_publicado_ausente_nao_preserva_nada(tmp_path):
    atual = _gerar(tmp_path / "atual", {"a": 1})
    assert main(["--publicado", str(tmp_path / "nada"), "--atual", str(atual),
                 "--escopo", "a"]) == 0


@pytest.mark.parametrize("valor", ["0", "-1", "1.5", "x", ""])
def test_piso_invalido_e_erro(valor):
    with pytest.raises(ValueError):
        resolver_piso(valor)


def test_piso_da_variavel_de_ambiente(monkeypatch):
    monkeypatch.setenv("KRILL_PISO_COBERTURA", "0.9")
    assert resolver_piso(None) == 0.9
    monkeypatch.delenv("KRILL_PISO_COBERTURA")
    assert resolver_piso(None) == 0.6
