# Como o KRILL funciona

Este documento é o modelo do `docs/funcionamento.md` de um projeto feito com o
KRILL: troque os exemplos pelo seu pipeline e mantenha as seções.

## O caminho do dado

```
fonte externa ─→ src/http.py (Cliente + LimiteTaxa)
                     │
               seu pipeline (src/...)
                     │
     publicar/*.json  +  publicar/manifest.json   ← gravado por último
                     │
   mesclar_publicado.py ← o que já está no gh-pages
                     │
   conferir_publicacao.py (a guarda) ─→ publicar=true|false
                     │
                gh-pages ─→ GitHub Pages ─→ teste de fumaça
```

## O manifest

`src/manifesto.py` grava `publicar/manifest.json`:

```json
{
  "gerado_em": "2026-12-17T09:00:00+00:00",
  "total": 30,
  "chaves": {
    "a": {"arquivo": "itens_a.json", "contagem": 10, "sha256": "…", "bytes": 512}
  }
}
```

- **Chave** é a partição: UF, fonte, dia. A guarda compara chaves e contagens.
- O manifest sai **por último** e de forma atômica: quem o lê acha os
  arquivos já no lugar e nunca um manifest pela metade.
- Chave preservada pela mescla ganha `preservado_de` com o `gerado_em` de
  quando foi gerada: dado envelhecido fica visível, não escondido.
- Campo novo é compatível. Renomear ou remover campo é quebra de contrato; o
  formato é travado por `tests/test_manifesto.py` com lista literal.

## O que protege a publicação

O deploy sobrescreve o `gh-pages`: publicar um conjunto vazio, ou menor que o
atual, **apaga dado bom**. Os runs #23 e #29 do ORCA fizeram isso fechando
como `success`.

### A guarda (`scripts/conferir_publicacao.py`)

Recusa quando:

| Caso | Por quê |
|---|---|
| contagem anterior indeterminada | sem ela não dá para saber se regride; `None` nunca vira 0 |
| contagem atual indeterminada | manifest ausente, ilegível, ou soma por chave ≠ total |
| total zero | publicar vazio apaga tudo |
| total menor que o anterior | regressão; `--aceitar-queda` libera só isto, num disparo manual |
| chave do anterior que some do atual | o total sozinho deixaria passar uma chave trocada por outra maior |
| número de chaves ≠ `--chaves-esperadas` | quando o consumidor exige um número exato (27 UFs no BELUGA) |

Duas propriedades com teste próprio, que nenhuma refatoração pode quebrar:

1. toda recusa **grava `publicar=false` antes** de sair com 1;
2. toda recusa **sai com 1**.

### A mescla (`scripts/mesclar_publicado.py`)

Mantém no ar as chaves que este run não regenerou (a fonte falhou hoje), em
vez de deixá-las sumir. Só preserva chave que ainda está no `--escopo`, e
recusa quando este run não gerou nada ou ficou abaixo do piso de cobertura
(padrão 60%, `--piso` ou `KRILL_PISO_COBERTURA`). O piso existe porque, com a
mescla, o conjunto é sempre a união e a guarda deixaria de ver run degenerado.

### O `baixar-branch`

Separa "a branch não existe" (1a publicação, anterior = 0) de "falha de rede"
(indeterminado). Tratar os dois como iguais faria uma intermitência virar
"nada a preservar", e a guarda aprovaria apagar o que está no ar.

## Os workflows

### `ci.yml`
A cada push na `main` e em PR: ruff, mypy, bandit, pytest.

### `publicar.yml`
Cron diário e `workflow_dispatch`. Passos, na ordem:

1. **Buscar o publicado** (`baixar-branch`, falha de rede é fatal).
2. **Gerar** (`continue-on-error`: geração parcial ainda pode ser publicada).
3. **Mesclar** com o publicado.
4. **Conferir** com a guarda. Roda com `!cancelled()`: quem decide é ela.
5. **Publicar** no `gh-pages`, só se `publicar == 'true'`, com histórico.
6. **Conferir no ar**: espera o `versao.txt` deste run na URL pública e
   compara o `total` do manifest no ar com o publicado.
7. **Reprovar** o job se a geração falhou: parcial pode, esconder não.

Configuração no topo do arquivo: `ESCOPO`, `CHAVES_ESPERADAS`, `PADROES_MESCLA`.

### `release.yml`
Tag `v*`: sdist e wheel, com as notas tiradas da seção da versão no
`CHANGELOG.md`. Falha se a seção não existir.

## Como reverter

| Situação | O que fazer |
|---|---|
| Publicação errada passou pela guarda | `git revert` do commit na `gh-pages` (ela tem histórico) |
| A fonte encolheu de verdade e a guarda recusa todo dia | confira a diferença à mão e rode `publicar.yml` por dispatch com `aceitar_queda` |
| Uma chave saiu do escopo de propósito | mesma coisa: dispatch com `aceitar_queda` |
| Run vermelho no teste de fumaça | veja Actions > pages build and deployment; o dado já está no `gh-pages` |

Nenhuma reversão precisa de force push. Não reescreva histórico de branch publicada.

## Primeira publicação de um repositório novo

1. Dispare `publicar.yml` à mão. Esse run **cria** a `gh-pages` (anterior = 0).
   O teste de fumaça vai falhar, porque o Pages ainda não está ligado.
2. Ligue o Pages: Settings > Pages > branch `gh-pages`, pasta raiz.
3. Dispare de novo e confira no log as contagens e o teste de fumaça.

## Dependabot

Um PR por ecossistema (`pip` e `github-actions`), por mês, agrupado.
