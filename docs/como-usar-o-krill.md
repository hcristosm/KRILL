# Como usar o KRILL

## Criar um projeto novo

1. No GitHub, **Use this template** (ou clone e troque o `origin`).
2. Troque o nome em todo lugar (e apague o `if: github.repository != ...` do `publicar.yml`):
   - `pyproject.toml`: `name`, `description`, `[project.scripts]`;
   - `src/__init__.py`: docstring (a versão começa em `0.1.0`);
   - `src/config.py`: `NOME` e `URL_PROJETO` (vão no User-Agent);
   - `CITATION.cff`: `title`, `abstract`, `repository-code`, `keywords`;
     apague o `doi`, que é o do KRILL, e ponha o seu depois do primeiro
     depósito no Zenodo;
   - os READMEs: o selo e o link do DOI somem com o passo 3.
3. Copie `modelo/README.md` e `modelo/README.en.md` por cima dos READMEs e
   troque `{{NOME}}`, `{{SIGLA}}`, `{{DESCRICAO}}`, `{{DESCRIPTION}}`, `{{USUARIO}}`.
   Apague `modelo/` e `docs/logo/`, que é a marca do KRILL.
4. Reescreva `CLAUDE.md` e `docs/funcionamento.md` com o seu mapa, e zere o
   `CHANGELOG.md` para `[Não publicado]`.
5. Rode os gates (`ruff`, `mypy`, `bandit`, `pytest`) e faça a primeira
   publicação (ver `docs/funcionamento.md`).

## Pontos de extensão

| Ponto | Onde | O que fazer |
|---|---|---|
| Comandos do pipeline | `src/cli.py` | troque `gerar` pelos seus comandos; mantenha `versao` |
| Caminhos | `src/config.py` | acrescente funções `caminho_*` recebendo o diretório base com padrão |
| Rede | `src/http.py` | use `Cliente`; passe `validar_corpo` para o erro com HTTP 200 da sua fonte, `limite=LimiteTaxa(...)` para API com cota, `respeitar_robots=False` só para API documentada para consumo automatizado; capture `HostSemResposta` se host fora do ar não deve ser tratado como as outras falhas |
| Manifest | `src/manifesto.py` | chame `gravar_manifesto(saida, {chave: (arquivo, contagem)}, extras=...)` **depois** de gravar todos os arquivos; `extras` acrescenta campos de contrato (ex.: `contrato`, `versao_esquema`) |
| Critérios da guarda | `publicar.yml` | `CHAVES_ESPERADAS` (ex.: 27), `--rotulo`, `--aceitar-queda` por dispatch |
| Mescla | `publicar.yml` | `ESCOPO` (lista ou JSON da fonte), `PADROES_MESCLA` (arquivos extras por chave), `--avulso`, `KRILL_PISO_COBERTURA` |
| Histórico do `gh-pages` | `publicar.yml` | com histórico por padrão; `force_orphan: true` se o site reescreve dezenas de MB por dia |
| Release com dados | `release.yml` | descomente `make_latest: "false"` se as URLs `releases/latest/download/` forem de dados |

## O que NÃO pôr no KRILL

O que é do domínio fica no projeto: esquema de colunas, catálogo de fontes,
cruzamentos, front-end. O KRILL só ganha peça nova quando ela já existe e
funciona em produção em pelo menos um projeto, e sai dele sem saber nada do
domínio de onde veio.
