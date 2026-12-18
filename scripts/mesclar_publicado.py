"""Preserva no gh-pages as chaves que este run não regenerou (o do ORCA, sem domínio).

Existe porque o deploy apaga do gh-pages o que não está no diretório
publicado: uma chave que a fonte não entregou hoje simplesmente sumiria do
ar. No ORCA a cobertura diária oscilava entre 70% e 100%, então sumir seria o
caso comum. Mesclando, degradar vira envelhecer: a chave que falhou continua
publicada com o dado anterior, marcada com `preservado_de` no manifest.

O que a mescla NÃO decide sozinha:

1. Só preserva chave que ainda está no `--escopo`. Preservar tudo para sempre
   deixaria uma chave retirada de propósito imortal no ar.
2. Só copia arquivos que casam com os `--padrao` (ex.: `itens_{chave}.json`).
   Resíduo de gerações anteriores não é ressuscitado.
3. Recusa (sai 1) quando este run não gerou manifest ou não gerou chave
   nenhuma: mesclar montaria um conjunto completo feito só de dado velho, e a
   guarda o aprovaria como se fosse novo.
4. Piso de cobertura: como o manifest mesclado é a UNIÃO, `atual >= anterior`
   vale por construção e a guarda fica reduzida a "atual != 0". O piso é o
   único detector de run degenerado que sobra: abaixo dele, recusa. Padrão
   0.6, medido no ORCA (pior caso normal 74%, runs degenerados 4% e 7%).

Roda DEPOIS de gerar e ANTES da guarda. Reescreve o manifest, por último.
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.manifesto import descrever, escrever_manifesto

PISO_COBERTURA_PADRAO = 0.6
VARIAVEL_PISO = "KRILL_PISO_COBERTURA"
MANIFESTO = "manifest.json"


def ler_manifesto(caminho: Path) -> dict[str, Any] | None:
    try:
        dados = json.loads(caminho.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    if not isinstance(dados, dict) or not isinstance(dados.get("chaves"), dict):
        return None
    return dados


def ler_escopo(valor: str) -> set[str]:
    """`--escopo`: chaves separadas por vírgula, ou caminho de um JSON (lista
    ou objeto com `chaves`, como um manifest da fonte). Ilegível = vazio."""
    caminho = Path(valor)
    if valor and caminho.is_file():
        try:
            dados = json.loads(caminho.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return set()
        if isinstance(dados, dict):
            dados = dados.get("chaves", {})
        return {str(c).lower() for c in dados} if isinstance(dados, list | dict) else set()
    return {c.strip().lower() for c in valor.split(",") if c.strip()}


def mesclar(
    publicado_dir: Path, atual_dir: Path, escopo: set[str], padroes: list[str],
    avulsos: list[str] | None = None,
) -> tuple[list[str], list[str]]:
    """Copia para `atual_dir` as chaves publicadas que o run não gerou e
    reescreve o manifest atual. Devolve `(preservadas, fora_do_escopo)`.
    Nada do run atual é sobrescrito: dado novo sempre ganha do velho."""
    atual = ler_manifesto(atual_dir / MANIFESTO)
    if atual is None:
        raise ValueError("manifest atual ilegível")
    publicado = ler_manifesto(publicado_dir / MANIFESTO) or {"chaves": {}}

    preservadas: list[str] = []
    fora: list[str] = []
    for chave in sorted(set(publicado["chaves"]) - set(atual["chaves"])):
        if chave not in escopo:
            fora.append(chave)
            print(f"Chave {chave} está publicada mas saiu do escopo; não preservada.")
            continue
        entrada = publicado["chaves"][chave]
        principal = publicado_dir / str(entrada.get("arquivo", ""))
        if not principal.is_file():
            # Manifest publicado lista a chave, mas o arquivo não está lá:
            # preservar só o nome daria uma chave quebrada para o consumidor.
            print(f"Chave {chave} consta do manifest publicado mas não tem arquivo; não preservada.")
            continue
        for padrao in padroes:
            origem = publicado_dir / padrao.format(chave=chave)
            if origem.is_file():
                (atual_dir / origem.relative_to(publicado_dir)).parent.mkdir(
                    parents=True, exist_ok=True)
                shutil.copy2(origem, atual_dir / origem.relative_to(publicado_dir))
        destino = atual_dir / str(entrada["arquivo"])
        destino.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(principal, destino)
        nova = descrever(destino, atual_dir, int(entrada.get("contagem", 0)))
        nova["preservado_de"] = entrada.get("preservado_de") or publicado.get("gerado_em")
        atual["chaves"][chave] = nova
        preservadas.append(chave)
        print(f"Chave {chave} preservada do gh-pages; dado mais velho, não ausente.")

    if fora:
        print(
            f"::warning::{len(fora)} chave(s) saíram do escopo ({', '.join(fora)}). O conjunto "
            "publicável encolhe e a guarda vai recusar. Se foi deliberado, republique "
            "com --aceitar-queda na guarda, num disparo manual."
        )

    for nome in avulsos or []:
        origem = publicado_dir / nome
        if origem.is_file() and not (atual_dir / nome).is_file():
            shutil.copy2(origem, atual_dir / nome)
            print(f"{nome} preservado do gh-pages; este run não o gerou.")

    atual["chaves"] = dict(sorted(atual["chaves"].items()))
    atual["total"] = sum(int(c["contagem"]) for c in atual["chaves"].values())
    escrever_manifesto(atual, atual_dir)
    return preservadas, fora


def resolver_piso(piso_cli: str | None) -> float:
    """`--piso`, senão a variável de ambiente, senão o padrão. Valor vazio ou
    fora de (0, 1] é erro: um detector que pode ser desligado em silêncio não
    protege nada."""
    bruto, origem = piso_cli, "--piso"
    if bruto is None:
        bruto, origem = os.environ.get(VARIAVEL_PISO), VARIAVEL_PISO
    if bruto is None:
        return PISO_COBERTURA_PADRAO
    try:
        piso = float(bruto)
    except ValueError:
        raise ValueError(
            f"::error::{origem}='{bruto}' não é um número em (0, 1]. Mescla recusada."
        ) from None
    if not 0 < piso <= 1:
        raise ValueError(
            f"::error::Piso inválido ({origem}={piso}): precisa estar em (0, 1]. "
            "Mescla recusada."
        )
    return piso


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Mescla o publicado no gh-pages no run atual.")
    parser.add_argument("--publicado", required=True, type=Path, help="árvore extraída do gh-pages")
    parser.add_argument("--atual", required=True, type=Path, help="diretório gerado neste run")
    parser.add_argument("--escopo", required=True,
                        help="chaves (a,b,c) ou JSON com a lista de chaves que a fonte publica hoje")
    parser.add_argument("--padrao", action="append", default=[],
                        help="arquivo extra por chave, ex.: series_{chave}.json (repetível)")
    parser.add_argument("--avulso", action="append", default=[],
                        help="arquivo sem chave a preservar se o run não o gerou (repetível)")
    parser.add_argument("--piso", default=None,
                        help=f"fração mínima do escopo gerada por este run, em (0, 1] "
                             f"(padrão {PISO_COBERTURA_PADRAO}; ou {VARIAVEL_PISO})")
    parser.add_argument("--pedidas", default="",
                        help="chaves pedidas a este run (vazio = todo o escopo); "
                             "só mudam o denominador do piso")
    args = parser.parse_args(argv)

    try:
        piso = resolver_piso(args.piso)
    except ValueError as exc:
        print(exc, file=sys.stderr)
        return 1

    atual = ler_manifesto(args.atual / MANIFESTO)
    if atual is None or not atual["chaves"]:
        print("::error::Este run não gerou chave nenhuma; recusando mesclar dado "
              "inteiramente velho.", file=sys.stderr)
        return 1

    escopo = ler_escopo(args.escopo)
    if escopo:
        pedidas = {c.strip().lower() for c in args.pedidas.split(",") if c.strip()}
        alvo = (pedidas & escopo) or escopo
        novas = len(set(atual["chaves"]) & alvo)
        if novas < piso * len(alvo):
            print(
                f"::error::Run degenerado: {novas} de {len(alvo)} chave(s) geradas nesta "
                f"execução, abaixo do piso de {piso:.0%}. Mesclar completaria o resto com "
                "dado velho e o run fecharia verde. Mescla e publicação recusadas.",
                file=sys.stderr,
            )
            return 1

    preservadas, _fora = mesclar(args.publicado, args.atual, escopo, args.padrao, args.avulso)
    total = len(ler_manifesto(args.atual / MANIFESTO)["chaves"])  # type: ignore[index]
    print(f"Mescla concluída: {len(preservadas)} chave(s) preservada(s), {total} publicáveis.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
