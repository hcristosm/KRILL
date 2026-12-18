<div align="center">

# {{SIGLA}}

*{{NOME}}*

**{{DESCRIPTION}}**

[![CI](https://github.com/{{USUARIO}}/{{SIGLA}}/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](#run-locally)
[![License](https://img.shields.io/badge/license-AGPL--3.0-blue)](LICENSE)
[![Built with KRILL](https://img.shields.io/badge/built%20with-KRILL-f08a7e)](https://github.com/hcristosm/KRILL)

*[Leia em português](README.md)*

</div>

---

## About

{{DESCRIPTION}}

**Live:** https://{{USUARIO}}.github.io/{{SIGLA}}/

## How it works

A Python pipeline generates static files, a guard checks that nothing is being
lost, and only then are they published to GitHub Pages. Details (in
Portuguese) in [docs/funcionamento.md](docs/funcionamento.md).

## Run locally

```bash
git clone https://github.com/{{USUARIO}}/{{SIGLA}}
cd {{SIGLA}}
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m src.cli gerar --saida publicar
```

License: [AGPL-3.0-or-later](LICENSE). Citation: [CITATION.cff](CITATION.cff).
