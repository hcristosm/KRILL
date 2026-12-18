from __future__ import annotations

import hashlib
import json

import pytest

from src import manifesto as m


def _arquivo(d, nome, texto="[1, 2]"):
    p = d / nome
    p.write_text(texto)
    return p


def test_esquema_do_manifest(tmp_path):
    """Lista literal: renomear ou remover campo é quebra de contrato, não refatoração."""
    a = _arquivo(tmp_path, "a.json")
    dados = m.gravar_manifesto(tmp_path, {"a": (a, 2)})
    assert list(dados) == ["gerado_em", "total", "chaves"]
    assert list(dados["chaves"]["a"]) == ["arquivo", "contagem", "sha256", "bytes"]
    assert m.CAMPOS_MANIFESTO == ("gerado_em", "total", "chaves")
    assert m.CAMPOS_CHAVE == ("arquivo", "contagem", "sha256", "bytes")


def test_sha256_bytes_e_caminho_relativo(tmp_path):
    (tmp_path / "sub").mkdir()
    a = _arquivo(tmp_path / "sub", "a.json", "conteúdo")
    entrada = m.montar_manifesto(tmp_path, {"a": (a, 1)})["chaves"]["a"]
    assert entrada["arquivo"] == "sub/a.json"
    assert entrada["sha256"] == hashlib.sha256(a.read_bytes()).hexdigest()
    assert entrada["bytes"] == a.stat().st_size


def test_total_e_soma_e_chaves_ordenadas(tmp_path):
    b = _arquivo(tmp_path, "b.json")
    a = _arquivo(tmp_path, "a.json")
    dados = m.montar_manifesto(tmp_path, {"b": (b, 3), "a": (a, 4)})
    assert dados["total"] == 7
    assert list(dados["chaves"]) == ["a", "b"]


def test_gerado_em_utc_sem_microssegundo(tmp_path):
    dados = m.montar_manifesto(tmp_path, {})
    assert dados["gerado_em"].endswith("+00:00")
    assert "." not in dados["gerado_em"]


def test_extras_entram_sem_apagar_os_campos(tmp_path):
    dados = m.montar_manifesto(tmp_path, {}, extras={"contrato": "v1"})
    assert dados["contrato"] == "v1"
    assert "chaves" in dados


def test_manifest_e_lido_pela_guarda(tmp_path):
    import sys
    from pathlib import Path

    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from scripts.conferir_publicacao import chaves_do_manifesto, contar_manifesto

    a = _arquivo(tmp_path, "a.json")
    m.gravar_manifesto(tmp_path, {"a": (a, 5)})
    assert contar_manifesto(tmp_path / "manifest.json") == 5
    assert chaves_do_manifesto(tmp_path / "manifest.json") == {"a"}


def test_arquivo_fora_da_saida_e_recusado(tmp_path):
    fora = _arquivo(tmp_path, "fora.json")
    (tmp_path / "saida").mkdir()
    with pytest.raises(ValueError):
        m.montar_manifesto(tmp_path / "saida", {"a": (fora, 1)})


def test_gravacao_atomica_nao_deixa_temporario(tmp_path, monkeypatch):
    destino = tmp_path / "manifest.json"
    destino.write_text('{"antigo": true}')

    def falhar(*_a, **_k):
        raise OSError("disco cheio")

    monkeypatch.setattr(m.os, "replace", falhar)
    with pytest.raises(OSError):
        m.gravar_atomico('{"novo": true}', destino)
    assert json.loads(destino.read_text()) == {"antigo": True}
    assert [p.name for p in tmp_path.iterdir()] == ["manifest.json"]


def test_gravacao_atomica_respeita_o_umask(tmp_path):
    import os

    umask = os.umask(0o022)
    try:
        destino = tmp_path / "manifest.json"
        m.gravar_atomico("{}", destino)
        assert destino.stat().st_mode & 0o777 == 0o644
    finally:
        os.umask(umask)
