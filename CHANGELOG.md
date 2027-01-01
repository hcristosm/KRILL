# Changelog

Todas as mudanças notáveis deste projeto serão documentadas neste arquivo.

As entradas são agrupadas por tipo (`FEATURES`, `FIXES`, `REFACTOR`, `CHORE`)
e cada item usa o prefixo do commit correspondente, no padrão
[Conventional Commits](https://www.conventionalcommits.org/pt-br/v1.0.0/).
O projeto segue [Versionamento Semântico](https://semver.org/lang/pt-BR/).

## [Não publicado]

## [0.2.0] - 2027-01-01

### FEATURES
- feat(http): `HostSemResposta`, subclasse de `ColetaError`, quando o robots.txt do host não responde. Quem chama separa host fora do ar de fonte que mudou (404, corpo inválido); quem captura `ColetaError` não muda. Vem do BELUGA

### CHORE
- docs: logo do KRILL em `docs/logo/`, com o header no topo dos READMEs
- docs: os dois deploys que apagaram o site foram do ORCA; o texto citava também o BELUGA
- docs: DOI permanente do Zenodo (10.5281/zenodo.25399716) no `CITATION.cff` e nos READMEs

## [0.1.1] - 2026-12-18

### CHORE
- chore(release): primeira versão arquivada no Zenodo, para o projeto ter DOI. O código é o mesmo da v0.1.0

## [0.1.0] - 2026-12-18

Primeira versão. É a base do BELUGA (desde a v1.2.1) e do ORCA (desde a v3.1.1).

### FEATURES
- feat(http): cliente HTTP com retry e backoff, timeout, intervalo por host, robots.txt, User-Agent identificável e `validar_corpo` para erro disfarçado de HTTP 200. Vem do `Cliente` do BELUGA
- feat(http): `LimiteTaxa`, com janelas por minuto e hora, espaçamento e teto de concorrência. Vem do `RateLimiter` do ORCA
- feat(publicacao): guarda anti-regressão genérica. Lê o manifest ou contagens inteiras, recusa vazio, queda, contagem indeterminada e chave que sumiu; o número de chaves esperado é configuração (`--chaves-esperadas`)
- feat(publicacao): manifest com `sha256`, `bytes` e `contagem` por chave e `gerado_em`, gravado por último e de forma atômica
- feat(publicacao): mescla com o publicado, com escopo, padrões de arquivo e piso de cobertura como parâmetros. Vem do ORCA

### FIXES
- fix(publicacao): `gravar_atomico` grava com a permissão de um arquivo comum (0666 menos o umask); o `mkstemp` deixava 0600
- fix(http): o robots.txt é tentado `min(max_tentativas, 2)` vezes, com espera exponencial e aviso no log a cada falha, como no cliente original do BELUGA

### CHORE
- ci: actions `preparar-python` e `baixar-branch`, `ci.yml`, `release.yml` com notas do CHANGELOG, `publicar.yml` modelo e dependabot mensal agrupado
- docs: READMEs bilíngues, modelos com placeholders, `CLAUDE.md`, `CONTRIBUTING.md`, `docs/funcionamento.md` e `docs/como-usar-o-krill.md`
- docs: `docs/migracao.md`, roteiro para reescrever o BELUGA e o ORCA sobre o KRILL sem mudar nada para quem consome os dados
- docs(migracao): linha de base do BELUGA pela exportação da `dados-base`, com o cache de malhas, rodada duas vezes
