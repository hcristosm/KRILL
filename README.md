<div align="center">

<img src="docs/logo/krill-header.webp" alt="KRILL: um krill ao lado do nome, sobre fundo azul com curvas de nível" width="100%">

*Kit for Reproducible, Interoperable & Lightweight Layouts*

**O esqueleto de um pipeline Python que gera arquivos estáticos e publica no GitHub Pages sem nunca apagar dado bom.**

[![CI](https://github.com/hcristosm/KRILL/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](#rodar-localmente)
[![Licença](https://img.shields.io/badge/licença-AGPL--3.0-blue)](LICENSE)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25399716.svg)](https://doi.org/10.5281/zenodo.25399716)
[![Conventional Commits](https://img.shields.io/badge/commits-conventional-fe5196)](CONTRIBUTING.md#padrão-de-commits)

*[Read in English](README.en.md)*

</div>

---

## Sobre

O KRILL é a base comum de dois projetos irmãos de dados abertos sobre risco
geológico no Brasil:

- **[BELUGA](https://github.com/hcristosm/BELUGA)**: cataloga, coleta e
  padroniza setores de risco e publica por UF sob um contrato de dados versionado.
- **[ORCA](https://github.com/hcristosm/ORCA)**: cruza esses setores com chuva
  e publica um dashboard estático atualizado todo dia.

Os dois cresceram separados e repetiam a mesma infraestrutura com pequenas
divergências. O KRILL junta o que é comum, na versão que se provou melhor em
produção. Ele **não sabe** o que é setor de risco, chuva ou UF: é só o
esqueleto de "gerar arquivos, conferir, publicar".

Sem servidor e sem custo: GitHub Actions, GitHub Pages e branches com histórico.

## O que vem na caixa

| Peça | Onde | Para quê |
|---|---|---|
| Cliente HTTP robusto | `src/http.py` | retry com backoff, timeout, taxa por host, robots.txt, User-Agent identificável e detecção de erro disfarçado de HTTP 200 |
| Limite de taxa | `src/limite_taxa.py` | janelas por minuto e hora, espaçamento e teto de concorrência, thread-safe |
| Manifest | `src/manifesto.py` | `sha256`, bytes e contagem por arquivo, `gerado_em`, gravado por último e de forma atômica |
| **Guarda de publicação** | `scripts/conferir_publicacao.py` | recusa publicar vazio, menos que o anterior, contagem indeterminada ou chave que sumiu |
| Mescla | `scripts/mesclar_publicado.py` | mantém no ar o que este run não regenerou, com piso contra run degenerado |
| Notas de release | `scripts/notas_release.py` | corpo da Release tirado do `CHANGELOG.md` |
| Workflows | `.github/` | CI, release por tag, publicação por cron, dependabot |

## A regra que não se quebra

O ORCA já teve dois deploys que **apagaram o site fechando como `success`**.
Por isso o KRILL é construído em volta de uma guarda:

```
buscar o publicado → gerar → mesclar → GUARDA → publicar → conferir no ar
```

1. Toda recusa grava `publicar=false` no `$GITHUB_OUTPUT` **antes** de sair com 1.
2. Toda recusa sai com 1: nada de recusar em silêncio.
3. Contagem que não dá para ler é `None`, nunca `0`.

As três têm teste. Detalhes em [docs/funcionamento.md](docs/funcionamento.md).

## Rodar localmente

```bash
git clone https://github.com/hcristosm/KRILL
cd KRILL
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"

python -m src.cli gerar --saida publicar --chaves a,b,c
python3 scripts/conferir_publicacao.py --atual-manifesto publicar/manifest.json --anterior 0
```

Os gates do CI:

```bash
ruff check src tests scripts && mypy src scripts \
  && bandit -q -c pyproject.toml -r src scripts && pytest
```

## Criar um projeto a partir do KRILL

Use o botão **Use this template** do GitHub ou copie o repositório, e siga
[docs/como-usar-o-krill.md](docs/como-usar-o-krill.md). Os READMEs com
placeholders (`{{NOME}}`, `{{SIGLA}}`, `{{DESCRICAO}}`) estão em [`modelo/`](modelo/).

## Documentação

- [Como funciona](docs/funcionamento.md): workflows, guardas, como reverter
- [Como usar o KRILL](docs/como-usar-o-krill.md): projeto novo e pontos de extensão
- [Migração do BELUGA e do ORCA](docs/migracao.md)
- [Contribuindo](CONTRIBUTING.md) · [Código de Conduta](CODE_OF_CONDUCT.md) · [Changelog](CHANGELOG.md)

## Citar

Veja [CITATION.cff](CITATION.cff). O DOI permanente, que sempre aponta para a
versão mais recente, é [10.5281/zenodo.25399716](https://doi.org/10.5281/zenodo.25399716).

Licença [AGPL-3.0-or-later](LICENSE).
