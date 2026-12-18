<div align="center">

<img src="docs/logo/krill-header.webp" alt="KRILL: a krill next to the name, on a blue background with contour lines" width="100%">

*Kit for Reproducible, Interoperable & Lightweight Layouts*

**The skeleton of a Python pipeline that generates static files and publishes them to GitHub Pages without ever deleting good data.**

[![CI](https://github.com/hcristosm/KRILL/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](#run-locally)
[![License](https://img.shields.io/badge/license-AGPL--3.0-blue)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25399716.svg)](https://doi.org/10.5281/zenodo.25399716)

*[Leia em português](README.md)*

</div>

---

## About

KRILL is the shared base of two sibling open-data projects on geological risk
in Brazil: **[BELUGA](https://github.com/hcristosm/BELUGA)** (catalogs and
standardizes risk sectors, published per state under a versioned data
contract) and **[ORCA](https://github.com/hcristosm/ORCA)** (crosses those
sectors with rainfall in a static dashboard updated daily).

Both grew apart and repeated the same infrastructure with small differences.
KRILL keeps what they share, in the version that proved best in production. It
knows **nothing** about risk sectors, rain or states: it is only the skeleton
of "generate files, check them, publish". No server, no cost: GitHub Actions,
GitHub Pages and branches with history.

The code, comments and docs are in Portuguese, like the projects it serves.

## What's in the box

| Piece | Where | What for |
|---|---|---|
| Robust HTTP client | `src/http.py` | retry with backoff, timeout, per-host rate, robots.txt, identifiable User-Agent, errors disguised as HTTP 200 |
| Rate limiter | `src/limite_taxa.py` | per-minute/hour windows, spacing and concurrency cap, thread-safe |
| Manifest | `src/manifesto.py` | `sha256`, bytes and count per file, `gerado_em`, written last and atomically |
| **Publish guard** | `scripts/conferir_publicacao.py` | refuses to publish empty, less than before, unknown counts or vanished keys |
| Merge | `scripts/mesclar_publicado.py` | keeps online what this run did not regenerate, with a floor against degenerate runs |
| Workflows | `.github/` | CI, tag release, cron publishing, dependabot |

## The rule that never breaks

ORCA has had two deploys that **wiped the site while finishing as
`success`**. Every refusal of the guard writes `publicar=false` to
`$GITHUB_OUTPUT` **before** exiting 1, every refusal exits 1, and an unreadable
count is `None`, never `0`. All three are tested.

## Run locally

```bash
git clone https://github.com/hcristosm/KRILL
cd KRILL
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
python -m src.cli gerar --saida publicar --chaves a,b,c
ruff check src tests scripts && mypy src scripts && bandit -q -c pyproject.toml -r src scripts && pytest
```

## Start a project from KRILL

Click **Use this template** and follow
[docs/como-usar-o-krill.md](docs/como-usar-o-krill.md). Placeholder READMEs
live in [`modelo/`](modelo/).

License: [AGPL-3.0-or-later](LICENSE). Citation: [CITATION.cff](CITATION.cff).
The permanent DOI, which always points to the latest version, is
[10.5281/zenodo.25399716](https://doi.org/10.5281/zenodo.25399716).
