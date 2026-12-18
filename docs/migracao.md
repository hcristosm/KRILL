# Migração do BELUGA e do ORCA para o KRILL

**Executado em 18/12/2026** (BELUGA v1.2.1, ORCA v3.1.1). Fica como registro e
como modelo para migrar outro projeto. Cada passo é um commit
pequeno, com a suíte completa verde (`ruff`, `mypy`, `bandit`, `pytest`) antes
do próximo. Faça o BELUGA primeiro: o ORCA consome o BELUGA, e migrar o
produtor antes deixa o consumidor como testemunha de que nada mudou.

## Invariantes que não podem quebrar

1. **Contrato v1 do BELUGA.** `https://hcristosm.github.io/BELUGA/v1/`, as 44
   colunas de `COLUNAS` na ordem e com o tipo, e as chaves do manifest v1
   (`contrato`, `versao_esquema`, `gerado_em`, `total_setores`, `ufs` com
   `arquivo`/`setores`/`sha256`/`bytes`, `por_fonte`, `fontes[]`).
   `tests/test_pipeline_publicacao.py::test_contrato_v1_*` não é tocado.
2. **URLs públicas**: `/BELUGA/v1/*`, `releases/latest/download/*` do BELUGA,
   `/ORCA/` e `/ORCA/data/*` (incluindo `ufs_disponiveis.json`,
   `setores_pontos.json` e `versao.txt`).
3. **A leitura que o ORCA faz do manifest do BELUGA** (`src/ingest/beluga.py`:
   `contrato == "v1"`, 27 `ufs`, `arquivo`, `setores`, `sha256` por UF; e
   `gerado_em`, `por_fonte`, `fontes[]` no dashboard).
4. **Histórico das branches** `dados-base` e `gh-pages` do BELUGA: nenhum
   force push, nenhum rebase. O `gh-pages` do ORCA continua `force_orphan`.
5. As duas propriedades da guarda e o piso de cobertura da mescla do ORCA (0.6
   e `ORCA_PISO_COBERTURA`).

## Diferença de formato que a migração precisa resolver

O manifest do KRILL usa `total` e `chaves.{k}.contagem`; o v1 do BELUGA usa
`total_setores` e `ufs.{uf}.setores`. **O v1 não muda.** Duas saídas:

- **(recomendada)** o BELUGA continua gravando o v1 com o próprio código e
  usa do KRILL só `sha256_arquivo`, `gravar_atomico` e `descrever`; a guarda do
  KRILL ganha, no BELUGA, um adaptador de 10 linhas que lê `total_setores`/`ufs`
  e chama `conferir(...)` do KRILL; ou
- o BELUGA grava o manifest do KRILL **e também** o v1. Mais arquivo, mais
  risco. Só se o adaptador ficar feio.

O ORCA conta UFs por `ufs_disponiveis.json` (lista). A guarda do KRILL aceita
inteiros (`--atual`/`--anterior`), então o workflow conta a lista e passa
inteiros, sem mudar nada publicado.

## BELUGA

**Passa a vir do KRILL:** `.github/actions/*`, `ci.yml` (mais o passo
`validar-catalogo`), `release.yml` (com `make_latest: "false"`),
`dependabot.yml`, `scripts/notas_release.py`, `src/http.py` (Cliente),
`src/manifesto.py` (funções de hash e gravação), o núcleo da guarda,
`tests/test_versao.py`, configuração de ruff/mypy/bandit.

**Continua próprio:** catálogo e esquema de fonte, coletores, normalização,
44 colunas, sobreposição CPRM, exportação em GeoJSON/GPKG/Parquet/PMTiles/CSV/
Shapefile, `empacotar_release.py`, `coletar.yml` (com Release de dados e poda),
o manifest v1 e o adaptador da guarda (27 UFs).

**Passos:**

1. *Baseline.* O bruto não está na `dados-base` (fica na Release), então a
   linha de base é a exportação: extraia `origin/dados-base` numa pasta, ponha
   nela o cache local de malhas do IBGE (`cache/malhas`) para a validação de
   município rodar sem rede, e rode `exportar --sem-pmtiles` para `/tmp/antes/`.
   Rode duas vezes: o GeoPackage e os Shapefiles têm carimbos de tempo, e o que
   varia entre duas execuções do mesmo código não conta como diferença.
2. *Actions, dependabot, CI e release.* Copie do KRILL; diff esperado só em
   comentário. CI verde.
3. *`notas_release.py` e `test_versao.py`*: já são idênticos; nada a fazer
   além de confirmar.
4. *Cliente HTTP.* Troque `src/coleta/http.py` pelo `src/http.py` do KRILL.
   Diferenças a cobrir: o KRILL não valida `{"error": ...}` por padrão, então
   todo `get_json` de ArcGIS passa `validar_corpo=erro_na_chave_error`; a
   exceção do IBGE vira `robots_inacessivel_bloqueia=False`; `ColetaError` e
   `BloqueadoPorRobots` mantêm o nome. Os testes de `tests/test_http.py` do
   BELUGA devem passar sem mudança de asserção.
5. *Hash e gravação atômica.* `publicacao.py` passa a importar
   `sha256_arquivo` e `gravar_atomico` de `src/manifesto.py`. O manifest v1
   continua montado pelo BELUGA.
6. *Guarda.* `scripts/conferir_publicacao.py` vira o do KRILL mais uma função
   que lê o v1 (`total_setores`, `ufs.*.setores`, soma igual ao total) e passa
   `chaves_esperadas=27`. Todos os testes atuais de
   `tests/test_conferir_publicacao.py` passam sem mudar asserção; os do KRILL
   entram também.
7. *Validação.* Repita o passo 1 em `/tmp/depois/` e compare (abaixo).
   Dispare `coletar.yml` por dispatch e confira no log as contagens e o
   manifest no ar.

## ORCA

**Passa a vir do KRILL:** `.github/actions/*`, `ci.yml`, `release.yml` (troca
`generate_release_notes` pelas notas do CHANGELOG, o que exige seção por
versão no CHANGELOG), `dependabot.yml`, `scripts/notas_release.py`,
`src/limite_taxa.py`, o núcleo da guarda, `__version__` com
`tests/test_versao.py`, configuração de ruff/mypy/bandit.

**Continua próprio:** ingestão do BELUGA, Open-Meteo (`_post_lote` com o
próprio retry e o tratamento do limite por IP), cache, grade espacial,
previsão, exportação, todo o front-end, `test_js.py`, `atualizar-dados.yml`
(com cache, mescla, índice "Perto de mim", smoke test e limpeza de
deployments), e a mescla própria.

> A mescla do KRILL trabalha sobre o manifest; a do ORCA, sobre
> `ufs_disponiveis.json` e prefixos fixos, com o escopo lido do manifest do
> BELUGA. Trocar uma pela outra mudaria o que o ORCA publica. **Fica a do
> ORCA**, até o ORCA publicar um manifest próprio, se um dia fizer sentido.

**Passos:**

1. *Baseline.* Com a rede mockada ou com um `data/` congelado, rode
   `atualizar-nacional` e guarde `docs/dashboard/data/` em `/tmp/antes/`.
2. *Actions, dependabot, CI.* Copie do KRILL. `ci.yml` do ORCA é idêntico.
3. *Versão.* Acrescente `__version__ = "3.1.0"` (ou a atual) em
   `src/__init__.py`, sem mexer no `logging.basicConfig` que já está lá, e o
   `tests/test_versao.py`.
4. *Release.* `release.yml` e `notas_release.py` do KRILL. Antes da próxima
   tag, confira que o CHANGELOG tem a seção.
5. *Limite de taxa.* `src/ingest/rate_limiter.py` vira `src/limite_taxa.py`
   do KRILL. A API muda de nome: `acquire`/`release` → `adquirir`/`liberar`,
   `max_por_minuto`/`max_por_hora` iguais, `intervalo_minimo_segundos` →
   `intervalo_minimo`. Ajuste `openmeteo.py` e `nacional.py`. Os testes de
   `test_rate_limiter.py` passam com a troca de nomes e nada mais.
6. *Guarda.* `scripts/conferir_publicacao.py` vira o do KRILL, que não tem
   `--atual-json`/`--anterior-json`. Mantenha no ORCA a função `contar_json`
   (6 linhas, devolve `None` para índice ilegível) e um `main` fino que a usa
   e chama `conferir` do KRILL. É melhor que contar no shell, onde "ilegível"
   viraria 0 com facilidade. Os testes atuais do ORCA
   passam sem mudar asserção.
7. *Validação.* Repita o passo 1 em `/tmp/depois/` e compare. Dispare
   `atualizar-dados.yml` e confira no log: contagem de UFs, mescla, guarda e
   teste de fumaça verdes, e `versao.txt` no ar com o id do run.

## Como validar que nada mudou para quem consome

Para cada projeto, antes e depois, sobre a mesma entrada congelada:

```bash
# arquivos e conteúdo idênticos, menos o carimbo de tempo
diff -r --exclude=manifest.json /tmp/antes /tmp/depois
for f in /tmp/antes/manifest.json /tmp/depois/manifest.json; do
  python3 -c "import json,sys; d=json.load(open(sys.argv[1])); d.pop('gerado_em',None); print(json.dumps(d,sort_keys=True))" "$f"
done | uniq | wc -l    # tem de dar 1
```

E, depois do primeiro run em produção:

- BELUGA: `manifest.json` no ar com as mesmas chaves de topo e as 27 UFs; o
  ORCA do dia seguinte baixa e fecha verde (`baixar-beluga` não recusa o
  contrato).
- ORCA: `ufs_disponiveis.json` com o mesmo número de UFs do dia anterior e
  teste de fumaça verde.

Nunca julgue a migração pelo status do run: compare as contagens no log.
