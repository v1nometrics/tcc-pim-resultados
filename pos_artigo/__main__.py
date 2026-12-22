"""Reproduza da raiz com python -m pos_artigo --check ou confira só as provas."""

import argparse
import json

from .exportar import DESTINO, montar
from .ponte import comparar
from .relatorio import auditar_provas, validar_arquivos


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    escolha = parser.add_mutually_exclusive_group(required=True)
    escolha.add_argument("--gravar", action="store_true", help="Regenerar resultados.")
    escolha.add_argument("--check", action="store_true", help="Reestimar e comparar com o disco.")
    escolha.add_argument(
        "--provas", action="store_true", help="Verificar os certificados sem reestimar."
    )
    args = parser.parse_args()
    if args.provas:
        with (DESTINO / "certificados.jsonl").open(encoding="utf-8") as f:
            n = auditar_provas([json.loads(linha) for linha in f])
        print(f"{n} ótimos certificados nas unidades de origem.")
        with (DESTINO / "provas_janela.json").open(encoding="utf-8") as f:
            tabelas, selo = comparar(json.load(f))
        print(
            f"{sum(map(len, selo['usos'].values()))} projeções de extremos verificadas em 2019–2023."
        )
        for r in tabelas["referenciais"]:
            print(
                f"{r['edicao']}: M = {r['propria']:.9f} (própria), {r['conjunta']:.9f} (conjunta)."
            )
        return
    arquivos = montar()
    if args.gravar:
        for arq, conteudo in arquivos.items():
            arq.parent.mkdir(parents=True, exist_ok=True)
            arq.write_bytes(conteudo)
    validar_arquivos(arquivos)
    print(f"{len(arquivos)} arquivos de resultados conferidos.")


if __name__ == "__main__":
    main()
