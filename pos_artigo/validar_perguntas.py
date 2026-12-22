"""Confere perguntas.csv por outra rota: HiGHS em ponto flutuante, ano a ano.

Reconstrói as fronteiras VRS, CRS e internas a partir do painel monetário,
sem importar o solucionador racional nem as projeções da análise.
Requer requirements.txt. Uso: python -m pos_artigo.validar_perguntas
"""

import csv

import numpy as np
from scipy.optimize import linprog

from .analise import reais
from .cadernos import BASE
from .perguntas import DUPLA, grupos


def theta(dados, i, vrs):
    """max φ com Xλ ≤ x, Yλ ≥ φy e, em VRS, soma de λ igual a 1."""
    alvo = dados[i].copy()
    if not alvo[0]:
        # Sem restituição, só pares também sem restituição cabem na projeção.
        dados = dados[dados[:, 0] == 0]
        alvo[0] = 1
    h = dados / alvo
    n = len(h)
    a_ub = np.r_[
        np.c_[h[:, :2].T, np.zeros(2)],
        np.c_[-h[:, 2:].T, np.ones(2)],
    ]
    b_ub = np.r_[1, 1, 0, 0]
    kw = {"A_eq": np.r_[np.ones(n), 0][None, :], "b_eq": [1]} if vrs else {}
    res = linprog(
        np.r_[np.zeros(n), -1],
        a_ub,
        b_ub,
        method="highs",
        options={"primal_feasibility_tolerance": 1e-10, "dual_feasibility_tolerance": 1e-10},
        **kw,
    )
    if not res.success or res.fun > -1 + 1e-9:
        raise ArithmeticError(f"Falha no LP de controle: {res.message}.")
    return -1 / res.fun


def conferir():
    with (BASE / "resultados/perguntas.csv").open(encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    g = grupos()
    cache, maior = {}, 0.0
    for r in linhas:
        chave = r["edicao"], int(r["ano"]), int(r["zero"]), r["referencia"]
        if chave not in cache:
            fora = DUPLA if r["referencia"] == "sem_dupla" else frozenset()
            painel = {n: x for n, x in reais(chave[0], chave[1], chave[2]).items() if n not in fora}
            nomes = sorted(painel)
            cache[chave] = nomes, np.array([painel[n] for n in nomes], dtype=float)
        nomes, dados = cache[chave]
        i = nomes.index(r["subsetor"])
        membros = [j for j, n in enumerate(nomes) if g[n] == g[r["subsetor"]]]
        controle = {
            "vrs": theta(dados, i, True),
            "crs": theta(dados, i, False),
            "interno": theta(dados[membros], membros.index(i), True),
        }
        controle["escala"] = controle["crs"] / controle["vrs"]
        controle["tgr"] = controle["vrs"] / controle["interno"]
        for k, v in controle.items():
            maior = max(maior, abs(v - float(r[k])))
    if maior > 1e-8:
        raise ArithmeticError(f"Desvio de {maior:.2e} entre as duas rotas.")
    return len(linhas), maior


def main():
    n, maior = conferir()
    print(f"{n} observações e {5 * n} escores conferidos. Desvio máximo: {maior:.1e}.")


if __name__ == "__main__":
    main()
