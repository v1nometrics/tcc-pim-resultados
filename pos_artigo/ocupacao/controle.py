"""Conferência numérica independente pelas restrições duais em HiGHS."""

import csv
from fractions import Fraction
from math import exp, log
from pathlib import Path

import numpy as np
from scipy.optimize import linprog

from pos_artigo.cadernos import RECENTE, SETORES, painel, precos

from .emprego import ANO

D = Path(__file__).resolve().parent
S = tuple(sorted(SETORES))
RESTO = [i for i, n in enumerate(S) if n not in ("Brinquedos", "Couros e Similares")]
N = 0


def ler(nome):
    with (D / (nome + ".csv")).open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def dual(matriz, i):
    global N
    ponto = matriz[i].copy()
    if ponto[0] == 0:
        matriz = matriz[matriz[:, 0] == 0]
        ponto[0] = 1
    # Os preços são multiplicados pela quantidade do alvo. O valor dos
    # produtos é normalizado em 1, e o custo dos insumos é minimizado.
    col = matriz / ponto
    restr = col * [-1, -1, 1, 1]
    restr *= 10000 / np.amax(col, axis=1, keepdims=True)
    opt = linprog(
        [1, 1, 0, 0],
        A_ub=restr,
        b_ub=np.zeros(len(restr)),
        A_eq=[[0, 0, 1, 1]],
        b_eq=[1],
        method="highs-ds",
        options={"primal_feasibility_tolerance": 1e-9, "dual_feasibility_tolerance": 1e-9},
    )
    N += 1
    if not opt.success or not np.isfinite(opt.fun) or opt.fun < 1 - 1e-8:
        raise ArithmeticError((i, opt.message, opt.fun))
    return 1 / opt.fun


def indices(a, grupo, com_anos=False):
    m = a.reshape(-1, 4)
    por_setor = []
    transicoes = []
    for j in grupo:
        theta = [dual(m, 5 * j + y) for y in range(5)]
        d = np.diff(np.log(theta))
        transicoes.append(d)
        por_setor.append((sum(d[:2]) / 2, sum(d[2:]) / 2))
    antes, depois = np.exp(np.mean(por_setor, axis=0))
    resultado = antes, depois, sum(b > a + 1e-10 for a, b in por_setor)
    if com_anos:
        return *resultado, np.exp(np.mean(transicoes, axis=0))
    return resultado


def dados(ocupacao, d, modo):
    m = np.empty((len(S), 5, 4))
    for j, ano in enumerate(ANO):
        tabela = painel(d, ano)
        p, tx = map(float, precos()[ano])
        for i, n in enumerate(S):
            icms, k, f, l = tabela[n]
            r = ocupacao[d, ano, n]
            if modo == "massa":
                y = int(r["massa_mensal_brl"]) * p
            else:
                y = l if modo[j] == "A" else int(r["restrita"])
            m[i, j] = [icms * p, k * tx * p, f * p, y]
    return m


def conferir_fatores(pequeno, grande):
    """Recompõe as partições em log e recalcula as cotas pelos preços duais."""
    desvios = []
    linhas = ler("fatores")
    resultados = {r["cenario"]: r for r in ler("estabilidade")}
    if len(linhas) != 216 or set(resultados) != {"todos", "media", "ambas"}:
        raise ValueError("Partição incompleta.")
    for caso, r in resultados.items():
        livre = caso == "ambas"
        superior = caso != "todos"
        grupo = RESTO if superior else list(range(len(S)))
        n = len(grupo)
        lado = "superior" if superior else "inferior"
        chaves = ["2025/Naval"] if livre else [S[j] for j in grupo]
        log_total = 0
        for chave in chaves:
            trechos = [v for v in linhas if v["cenario"] == caso and v["chave"] == chave]
            if len(trechos) != int(r["partes"]):
                raise ValueError((caso, chave))
            log_trechos = []
            for i, v in enumerate(trechos):
                a, b = Fraction(i, len(trechos)), Fraction(i + 1, len(trechos))
                if (Fraction(v["t_inicial"]), Fraction(v["t_final"]), v["lado"]) != (a, b, lado):
                    raise ValueError("Lacuna ou cota invertida.")
                x, y = pequeno.copy(), grande.copy()
                if livre:
                    j = S.index("Naval")
                    delta = y[j, 4, 3] - x[j, 4, 3]
                    y[j, 4, 3] = x[j, 4, 3] + float(b) * delta
                    x[j, 4, 3] += float(a) * delta
                    x, y = x[grupo], y[grupo]
                    quem = range(n)
                else:
                    quem = [S.index(chave)]
                soma = 0
                for j in quem:
                    for t, coef in ((0, 1), (2, -2), (4, 1)):
                        alto = (coef > 0) == superior
                        mat = (x if alto else y).copy()
                        peso = int(alto) if livre else float(b if alto else a)
                        ponto = (1 - peso) * x[j, t] + peso * y[j, t]
                        mat[j, t, 3] = ponto[3]
                        soma += coef * log(dual(mat.reshape(-1, 4), 5 * j + t))
                log_trechos.append(soma)
                desvios.append(abs(soma - log(float(Fraction(v["fator"])))))
            log_total += (max if superior else min)(log_trechos)
        estimativa = exp(log_total / (2 * n)) - 1
        if (estimativa < 0) != superior or r["lado"] != lado or n != int(r["n"]):
            raise ArithmeticError(caso)
        desvios.append(abs(estimativa - float(r["limite_pct"]) / 100))
    return desvios


def medir():
    ocupacao = {(r["edicao"], int(r["ano"]), r["subsetor"]): r for r in ler("ocupacao")}
    saidas = []
    for tabela in ("cenarios", "trocas"):
        linhas = ler(tabela)
        if len(linhas) != (81 if tabela == "cenarios" else 96):
            raise ValueError("Número incorreto de cenários.")
        chaves = set()
        for r in linhas:
            d = r.get("edicao", RECENTE)
            modo = (
                {"ampla": "AAAAA", "restrita": "RRRRR", "massa": "massa"}[r["medida"]]
                if tabela == "cenarios"
                else r["regra"]
            )
            a = dados(ocupacao, d, modo)
            caso = r["cenario"]
            if caso == "ambas":
                a = a[RESTO]
            grupo = RESTO if caso == "media" else range(len(a))
            u, v, n, taxas = indices(a, grupo, com_anos=True)
            if tabela == "trocas":
                saidas.extend(abs(t - float(r[f"m{ano}"])) for ano, t in enumerate(taxas, 2022))
            if int(r["maior"]) != n or int(r["sinal"]) != int(v > u) - int(v < u):
                raise ArithmeticError((d, modo, caso, "contagem"))
            saidas.extend([abs(u - float(r["antes"])), abs(v - float(r["depois"]))])
            chaves.add((d, modo, caso))
        if len(chaves) != len(linhas):
            raise ValueError("Cenário repetido.")
    print(N, "programas. Maior erro nas", len(saidas), "médias:", max(saidas), flush=True)
    if len(saidas) != 738 or max(saidas) > 1e-8:
        raise ArithmeticError(max(saidas))

    # Limites com multiplicadores obtidos por outro algoritmo.
    pequeno = dados(ocupacao, RECENTE, "RRRRR")
    grande = dados(ocupacao, RECENTE, "AAAAA")
    desvios = []
    base = {(r["cenario"], r["ano"], r["subsetor"]): r for r in ler("extremos")}
    for r in ler("intervalos") + ler("particao"):
        caso = r["cenario"]
        todo = "t_inicial" not in r
        lo, hi = (
            (0, 1) if todo else (float(Fraction(r["t_inicial"])), float(Fraction(r["t_final"])))
        )
        cenarios = [pequeno + t * (grande - pequeno) for t in (lo, hi)]
        if caso == "ambas":
            cenarios = [a[RESTO] for a in cenarios]
        x, y = [a.reshape(-1, 4) for a in cenarios]
        quem = RESTO if caso == "media" else range(len(cenarios[0]))
        extremos = [0, 0]
        for j in quem:
            nome = S[RESTO[j]] if caso == "ambas" else S[j]
            for t, coef in ((0, 1), (2, -2), (4, 1)):
                k = 5 * j + t
                va, vb = y.copy(), x.copy()
                va[k], vb[k] = x[k], y[k]
                menor, maior = dual(va, k), dual(vb, k)
                if todo:
                    ref = base[caso, str(2021 + t), nome]
                    desvios.extend(
                        [abs(menor - float(ref["minimo"])), abs(maior - float(ref["maximo"]))]
                    )
                par = [coef * log(menor), coef * log(maior)]
                extremos[0] += min(par)
                extremos[1] += max(par)
        for v, chave in zip(
            extremos,
            ("independente_min_pct", "independente_max_pct")
            if todo
            else ("menor_pct", "maior_pct"),
        ):
            desvios.append(abs(exp(v / (2 * len(quem))) - 1 - float(r[chave]) / 100))
    desvios.extend(conferir_fatores(pequeno, grande))
    print(N, "programas no total. Maior erro nos", len(desvios), "limites e fatores:", max(desvios))
    if len(desvios) != 631 or max(desvios) > 1e-8:
        raise ArithmeticError(desvios[:5])


if __name__ == "__main__":
    medir()
