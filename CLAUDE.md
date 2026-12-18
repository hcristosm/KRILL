# KRILL

Esqueleto de pipeline Python que gera arquivos estáticos e publica no GitHub
Pages com uma guarda anti-regressão. Sem domínio: não sabe o que é setor,
chuva ou UF. Base do BELUGA e do ORCA. Detalhe técnico:
`docs/funcionamento.md`; como estender: `docs/como-usar-o-krill.md`.

## A prioridade é confiabilidade, não recursos novos

Fontes externas caem, mudam de formato e devolvem erro com HTTP 200. Prefira
remover dependência a acrescentar. Diff mínimo, sem abstração especulativa:
só entra aqui o que já existe e funciona no BELUGA ou no ORCA.

## Mapa

```
src/config.py        todo caminho de data/ e publicar/ mora aqui; USER_AGENT
src/http.py          Cliente: retry, timeout, taxa por host, robots.txt, validar_corpo
src/limite_taxa.py   LimiteTaxa: janelas, espaçamento, concorrência
src/manifesto.py     sha256, gravação atômica, manifest por último
src/cli.py           typer; `gerar` é o exemplo a substituir
scripts/             conferir_publicacao.py (a guarda), mesclar_publicado.py, notas_release.py
.github/workflows/   ci.yml, release.yml, publicar.yml (modelo)
```

## Publicação: a regra que não se quebra

ORCA e BELUGA já tiveram deploy que apagou o site **fechando como `success`**.

1. Nunca julgue um run pelo status: meça nos logs (contagens, teste de fumaça).
2. `conferir_publicacao.py` grava `publicar=false` **antes** de sair com 1, e
   toda recusa sai com 1. As duas propriedades têm teste em
   `tests/test_conferir_publicacao.py`. Não mude sem olhar esses testes.
3. Contagem indeterminada é `None`, nunca 0.
4. O manifest é gravado por último. O formato é travado por
   `tests/test_manifesto.py::test_esquema_do_manifest` com lista literal: se
   ele quebrar, o erro está no código, não no teste.

## Comandos

```bash
.venv/bin/ruff check src tests scripts
.venv/bin/mypy src scripts
.venv/bin/bandit -q -c pyproject.toml -r src scripts
.venv/bin/pytest -q
```

## Convenções

- Tudo em português: código, commits, docs, mensagens.
- Conventional Commits, **sem atribuição ao Claude** (nada de `Co-Authored-By`).
- Toda mudança relevante entra no `CHANGELOG.md` em `[Não publicado]`, por
  FEATURES/FIXES/REFACTOR/CHORE. Release em commit próprio `chore(release): vX.Y.Z`.
- A versão está em `src/__init__.py`, `pyproject.toml` e `CITATION.cff` (teste confere).
- Trabalho direto na `main`, merge local, sem PR. `git fetch` antes de mergear.
