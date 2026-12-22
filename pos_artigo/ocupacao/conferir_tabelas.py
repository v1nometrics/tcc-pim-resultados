"""Leitura independente das colunas em PDF, inclusive a coluna ampla da p. 98."""

import argparse
import csv
from decimal import Decimal
from pathlib import Path

import pdfplumber

from pos_artigo.cadernos import validar_pdf

from .emprego import ANO, BASE, EDICOES


def chave(s):
    return s.split("(")[0].split(",")[0].casefold().replace(" ", "")


def numero(s):
    return Decimal(s.replace(".", "").replace(",", "."))


def coluna(pagina, indice):
    itens = [
        row for tb in pagina.extract_tables() for row in tb if "Eletroeletrônico" in (row[0] or "")
    ]
    if len(itens) != 1:
        raise ValueError(f"Tabela ambígua na página {pagina.page_number}.")
    linha = itens[0]
    nomes = [chave(v) for v in linha[0].splitlines() if not v.startswith("descart")]
    valores = [numero(v) if v != "-" else None for v in linha[indice].splitlines()]
    return dict(zip(nomes, valores, strict=True))


def ler(pasta):
    with (BASE / "ocupacao.csv").open(encoding="utf-8") as f:
        ref = list(csv.DictReader(f))
    total = 0
    for d in EDICOES:
        path = pasta / (d + ".pdf")
        validar_pdf(d, path.read_bytes())
        with pdfplumber.open(path) as doc:
            for a in ANO:
                j = a - int(d[:4]) + 5
                pg = doc.pages[80 + j]
                s, e, m = [coluna(pg, i) for i in [1, 2, 3]]
                l = coluna(doc.pages[97], 1 + j)
                for r in ref:
                    if r["edicao"] != d or int(r["ano"]) != a:
                        continue
                    k = chave(r["subsetor"])
                    originais = (s[k] * 1000, e[k], m[k] * 100, l[k])
                    declarados = tuple(
                        int(r[c])
                        for c in ("massa_mensal_brl", "restrita", "salario_medio_centavos", "ampla")
                    )
                    if originais != declarados:
                        raise ValueError((d, a, k, originais, declarados))
                    total += len(originais)
    if total != 4140:
        raise ValueError(total)
    print(total, "valores confirmados pela segunda leitura.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", type=Path)
    ler(parser.parse_args().pasta)
