"""Como a definição do emprego altera a leitura da produtividade do PIM."""

import csv
import re
from math import isfinite
from pathlib import Path


def opcoes(linhas=None):
    """Só as comparações com os 23 subsetores aparecem no simulador anual."""
    if linhas is None:
        with Path(__file__).with_name("trocas.csv").open(encoding="utf-8") as fonte:
            linhas = list(csv.DictReader(fonte))
    sim = {}
    for r in linhas:
        if r["cenario"] != "todos":
            continue
        regra = r["regra"]
        a, b = float(r["antes"]), float(r["depois"])
        maior = int(r["maior"])
        anuais = [float(r[f"m{ano}"]) for ano in range(2022, 2026)]
        if (
            regra in sim
            or not re.fullmatch("[AR]{5}", regra)
            or int(r["n"]) != 23
            or not 0 <= maior <= 23
            or not all(isfinite(x) and x > 0 for x in (a, b, *anuais))
            or abs(anuais[0] * anuais[1] - a * a) > 1e-10
            or abs(anuais[2] * anuais[3] - b * b) > 1e-10
            or int(r["sinal"]) != int(b > a) - int(a > b)
        ):
            raise ValueError(f"Cenário inconsistente: {r}.")
        sim[regra] = [a, b, maior, *anuais]
    if len(sim) != 32:
        raise ValueError("É necessário um cenário para cada uma das 32 sequências.")
    return sim
