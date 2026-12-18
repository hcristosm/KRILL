<div align="center">

# {{SIGLA}}

*{{NOME}}*

**{{DESCRICAO}}**

[![CI](https://github.com/{{USUARIO}}/{{SIGLA}}/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](#rodar-localmente)
[![Licença](https://img.shields.io/badge/licença-AGPL--3.0-blue)](LICENSE)
[![Feito com KRILL](https://img.shields.io/badge/feito%20com-KRILL-f08a7e)](https://github.com/hcristosm/KRILL)

*[Read in English](README.en.md)*

</div>

---

## Sobre

{{DESCRICAO}}

**No ar:** https://{{USUARIO}}.github.io/{{SIGLA}}/

## Como funciona

Um pipeline em Python gera arquivos estáticos, uma guarda confere que nada
está sendo perdido e só então eles vão para o GitHub Pages. Detalhes em
[docs/funcionamento.md](docs/funcionamento.md).

## Rodar localmente

```bash
git clone https://github.com/{{USUARIO}}/{{SIGLA}}
cd {{SIGLA}}
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
python -m src.cli gerar --saida publicar
```

## Contribuir e citar

[CONTRIBUTING.md](CONTRIBUTING.md) · [CITATION.cff](CITATION.cff) ·
Licença [AGPL-3.0-or-later](LICENSE).
