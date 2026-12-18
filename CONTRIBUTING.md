# Contribuindo com o KRILL

Obrigado pelo interesse! O KRILL é um projeto solo, mas issues, PRs e
sugestões são bem-vindos. Ao participar, você concorda em seguir o
[Código de Conduta](CODE_OF_CONDUCT.md).

## Antes de abrir uma issue ou PR

- **Bugs**: comportamento esperado, observado, e como reproduzir (comando,
  mensagem de erro completa).
- **Ideias**: o KRILL só aceita o que já existe e funciona em pelo menos um
  dos projetos que o usam. "Pode ser útil um dia" não entra. Abra uma issue
  antes de codar.

## A prioridade é confiabilidade

Fontes externas caem, mudam de formato e devolvem resposta vazia com HTTP
200. **Funcionar sem quebrar vale mais que qualquer funcionalidade nova.**
Todo caso de falha tem teste com a rede mockada (`responses`).

Duas regras valem para todo o código:

- **Caminhos moram em `src/config.py`.** Nunca monte um caminho de `data/` à mão.
- **Publicar menos do que já está no ar é proibido.** A guarda em
  `scripts/conferir_publicacao.py` sempre grava `publicar=false` antes de sair
  com 1 e é coberta por `tests/test_conferir_publicacao.py`. Não mude essas
  propriedades sem olhar esses testes primeiro.

E para quem opera os workflows: **nunca julgue um run pelo status.** Confira
nos logs as contagens e o teste de fumaça.

## Ambiente de desenvolvimento

Requer Python 3.11+.

```bash
git clone https://github.com/hcristosm/KRILL
cd KRILL
python3 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## Testes e gates

O CI roda estes quatro comandos a cada push e PR. Rode-os antes de commitar:

```bash
ruff check src tests scripts
mypy src scripts
bandit -q -c pyproject.toml -r src scripts
pytest -q
```

A suíte roda sem internet e deve continuar assim.

## Padrão de commits

[Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/), em
português, no formato `tipo(escopo): descrição breve`:

```
feat(http): validador de corpo para resposta HTML com 200
fix(publicacao): guarda recusa manifest com total booleano
docs(readme): seção de migração
```

Tipos: `feat`, `fix`, `refactor`, `chore`, `docs`, `test`, `ci`. Sem
`Co-Authored-By`. Toda mudança relevante ganha entrada no `CHANGELOG.md`, em
`[Não publicado]`, agrupada por `FEATURES`, `FIXES`, `REFACTOR` ou `CHORE`.

## Pull requests

1. Uma mudança lógica por PR, a partir de uma branch própria.
2. Testes para código novo.
3. Descreva o que mudou e por quê.
4. Espere o CI passar antes de pedir review.

Comentário explica o porquê, não o que o código já diz.

## Releases

Suba a versão em `src/__init__.py`, `pyproject.toml` e `CITATION.cff` (um
teste confere que batem), mova `[Não publicado]` para `## [X.Y.Z] - data` no
`CHANGELOG.md`, commit `chore(release): vX.Y.Z` e tag `vX.Y.Z`. A tag dispara o
`release.yml`, que falha se a versão não tiver seção no CHANGELOG.
