"""Segunda enumeração e testes de sensibilidade. Requer requirements.txt.

Execute python -m pos_artigo.validacao. Não importa a rotina de enumeração.
Refaz a ordem a partir de 2019, o primeiro ano completo, e resolve um cenário
real por vez. Cada certificado é comparado com um LP reescalado no HiGHS-IPM.
"""

import csv
from fractions import Fraction as Q
from itertools import combinations

import numpy as np
import pandas as pd
from scipy.optimize import linprog
from sklearn.cluster import KMeans
from sklearn.metrics import adjusted_rand_score, silhouette_score
from sklearn.preprocessing import StandardScaler

from .cadernos import BASE, ORIGINAL
from .certificado import resolver

COLS = ["icms_restituido_real2023", "capex_real2023", "faturamento_real2023", "emprego"]


def lp(dados, alvo, erros):
    """Normaliza cada coluna pelo avaliado e cada peso pelo limite de insumos."""
    prova = resolver(dados, alvo, True)
    matriz = np.array(list(dados.values()), dtype=float)
    escala = np.array(dados[alvo], dtype=float)
    if escala[0] == 0:
        # Com teto fiscal zero, qualquer referência com ICMS positivo tem
        # peso necessariamente nulo. A prova exata acima mantém todas.
        matriz = matriz[matriz[:, 0] == 0]
        escala[0] = 1
    h = matriz / escala
    w = 1 / h[:, :2].max(axis=1)
    a = np.c_[(w[:, None] * h * [1, 1, -1, -1]).T, [0, 0, 1, 1]]
    res = linprog(
        np.r_[np.zeros(len(w)), -1],
        a,
        [1, 1, 0, 0],
        A_eq=np.r_[w, 0][None, :],
        b_eq=[1],
        method="highs-ipm",
        options={
            "dual_feasibility_tolerance": 1e-9,
            "primal_feasibility_tolerance": 1e-9,
            "ipm_optimality_tolerance": 1e-10,
        },
    )
    if not res.success or abs(float(prova.theta) + 1 / res.fun) > 1e-8:
        raise ArithmeticError(f"Divergência de LP em {alvo}, {res.message}.")
    erros.append(abs(float(prova.theta) + 1 / res.fun))
    return prova


def alcances(dados, nomes, casos, alvo, erros):
    """Estende o ótimo se os pares continuam e ninguém viola a desigualdade dual."""
    falta = np.ones(len(casos), dtype=bool)
    valores = np.empty(len(casos))
    while falta.any():
        i = falta.argmax()
        grupo = {s: dados[s] for k, s in enumerate(nomes) if s in dados and casos[i, k]}
        p = lp(grupo, alvo, erros)
        v1, v2, u1, u2, z = p.precos
        vale = falta.copy()
        for k, s in enumerate(nomes):
            if s in p.pesos:
                vale &= casos[:, k]
            elif s in dados:
                imposto, capital, receita, emprego = dados[s]
                if v1 * imposto + v2 * capital + z < u1 * receita + u2 * emprego:
                    vale &= ~casos[:, k]
        if not vale[i]:
            raise ArithmeticError("O certificado não cobre a própria seleção.")
        valores[vale] = float(p.theta)
        falta[vale] = False
    return valores


def conferir():
    with ORIGINAL.open(encoding="utf-8") as f:
        x = list(csv.DictReader(f))
    nomes = [r["subsetor"] for r in x if r["ano"] == "2019"]
    setores = [n for n in nomes if n != "Brinquedos"]
    livres = [n for n in setores if n != "Couros e Similares"]
    ids = list(combinations(livres, 6))
    pertence = np.array([[n in c for n in setores] for c in ids])
    base = {(r["subsetor"], int(r["ano"])): tuple(Q(r[j]) for j in COLS) for r in x}
    grupo = {r["subsetor"]: int(r["cluster"]) for r in x}
    erros = []
    tgr = pd.read_csv(BASE / "resultados/tgr.csv").set_index(
        ["subsetor", "ano"], verify_integrity=True
    )
    for k in base:
        ano = {j: a for j, a in base.items() if j[1] == k[1]}
        dentro = {j: a for j, a in base.items() if grupo[j[0]] == grupo[k[0]]}
        an = lp(ano, k, erros)
        gr = lp({j: a for j, a in ano.items() if j in dentro}, k, erros)
        p = lp(base, k, erros)
        h = lp(dentro, k, erros)
        for col, v in [
            ("tgr_ano", an.theta / gr.theta),
            ("tgr_periodo", p.theta / h.theta),
            ("mista", an.theta / h.theta),
        ]:
            if abs(tgr.loc[k, col] - float(v)) > 1e-12:
                raise ArithmeticError(f"{col} divergente para {k}.")
    scores = np.zeros(pertence.shape)
    total = 0
    for ano in range(2018, 2024):
        dados = {n: val for (n, y), val in base.items() if y == ano}
        for i, n in enumerate(setores):
            if n not in dados:
                continue
            meta = lp(dados, n, erros).theta
            mesmos = pertence == pertence[:, i : i + 1]
            interna = alcances(dados, setores, mesmos, n, erros)
            scores[:, i] += float(meta) / interna / sum(s == n for s, _ in base)
            total += len(ids)
    sm = (scores * pertence).sum(axis=1) / 6
    lg = (scores * ~pertence).sum(axis=1) / 16
    ds = lg - sm
    out = pd.read_csv(BASE.parent / "docs/grupos.csv")
    if not all(
        tuple(nomes[int(k) - 1] for k in r.split()) == z
        for z, r in zip(ids, out.seis, strict=True)
    ):
        raise ValueError("Identificadores divergentes em grupos.csv.")
    np.testing.assert_allclose(
        np.array([sm, lg, ds]),
        out[["menor", "maior", "diferenca"]].to_numpy().T,
        rtol=0,
        atol=1e-12,
    )
    j = ids.index(tuple(n for n in nomes if grupo[n] == 2))
    if (
        list(out.index[out.observado == 1]) != [j]
        or (ds >= ds[j]).sum() != out.acima[j]
    ):
        raise ArithmeticError("A posição da partição observada diverge.")
    print(
        f"{len(ids)} divisões, {total} avaliações. Posição da original: {out.acima[j]}."
    )
    print(f"{len(erros)} LPs de controle. Maior erro em θ: {max(erros):.3g}.")


def sensibilidade():
    p = pd.read_csv(ORIGINAL)
    d = p.groupby("subsetor")[
        ["automacao", "salario_medio", "incentivo_faturamento"]
    ].mean()

    def agrupar(colunas):
        x = StandardScaler().fit_transform(colunas)
        labs = KMeans(
            n_clusters=3, n_init=100, max_iter=1000, random_state=42
        ).fit_predict(x)
        return labs, silhouette_score(x, labs)

    labs, s = agrupar(d)
    if (
        adjusted_rand_score(labs, p.groupby("subsetor").cluster.first().loc[d.index])
        != 1
    ):
        raise ValueError("Os três grupos do acervo não foram reproduzidos.")
    outros, _ = agrupar(d.drop(columns=["incentivo_faturamento"]))
    df = p.set_index(["subsetor", "ano"])[COLS].astype(float)

    def aparar(x):
        return x.clip(x.quantile(0.01), x.quantile(0.99), axis=1)

    def vrs(z):
        d = {}
        for ano, g in z.groupby(level=1):
            a = {k: tuple(Q(str(num)) for num in row) for k, row in g.iterrows()}
            for k in a:
                d[k] = float(resolver(a, k, True).theta)
        return pd.Series(d)

    scores = vrs(df)
    cortes = pd.concat([aparar(g) for _, g in df.groupby(level=1)])
    return {
        "silhueta": s,
        "ari_sem_fiscal": adjusted_rand_score(labs, outros),
        "winsor_unico": (scores - vrs(aparar(df))).abs().max(),
        "winsor_anual": (scores - vrs(cortes)).abs().max(),
    }


if __name__ == "__main__":
    conferir()
    for teste, valor in sensibilidade().items():
        print(f"{teste}: {valor:.9f}")
