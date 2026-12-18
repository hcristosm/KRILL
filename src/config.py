"""Constantes e convenções de caminho. Nenhum caminho de `data/` é montado fora daqui.

Projeto novo: troque `NOME`, `URL_PROJETO` e acrescente aqui as funções
`caminho_*` do seu domínio, sempre recebendo o diretório base como parâmetro
com padrão (é o que deixa os testes usarem `tmp_path`).
"""

from __future__ import annotations

from pathlib import Path

from src import __version__

NOME = "KRILL"
URL_PROJETO = "https://github.com/hcristosm/KRILL"

RAIZ_PROJETO = Path(__file__).resolve().parent.parent
DATA_DIR = RAIZ_PROJETO / "data"
# O que vai para o gh-pages. Gerado, nunca versionado na main.
PUBLICAR_DIR = RAIZ_PROJETO / "publicar"

# Servidor público precisa saber quem está batendo e onde reclamar.
USER_AGENT = f"{NOME}/{__version__} (+{URL_PROJETO})"


def caminho_manifesto(saida_dir: Path = PUBLICAR_DIR) -> Path:
    """O manifest da publicação. É gravado por último (ver `src/manifesto.py`)."""
    return saida_dir / "manifest.json"
