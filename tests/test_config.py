from __future__ import annotations

from src import __version__
from src.config import DATA_DIR, RAIZ_PROJETO, USER_AGENT, caminho_manifesto


def test_caminhos_dentro_do_projeto(tmp_path):
    assert DATA_DIR.parent == RAIZ_PROJETO
    assert caminho_manifesto(tmp_path) == tmp_path / "manifest.json"


def test_user_agent_identifica_versao_e_link():
    assert __version__ in USER_AGENT
    assert "+https://" in USER_AGENT
