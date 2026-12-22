"""Teste exploratório de agregação. A regra de busca não lê escores."""

from fractions import Fraction as Q
from itertools import combinations, pairwise

from .cadernos import edicoes, painel
from .certificado import resolver


def soma(a, nomes):
    return tuple(sum(a[n][j] for n in nomes) for j in range(4))


def grupos(a, b, tolerancia=1):
    """Blocos mínimos em que I e L se compensam e K varia até US$ 1.

    Cada participante precisa ter revisão do ICMS. Não há filtro por F.
    """
    candidatos = [n for n in a if a[n][0] != b[n][0]]
    achados = []
    for tamanho in range(2, len(candidatos) + 1):
        for bloco in combinations(candidatos, tamanho):
            if any(set(g).issubset(bloco) for g in achados):
                continue
            x, y = soma(a, bloco), soma(b, bloco)
            if x[0] == y[0] and x[3] == y[3] and abs(x[1] - y[1]) <= tolerancia:
                achados.append(bloco)
                yield bloco


def agregar(a, nomes):
    return {**{k: v for k, v in a.items() if k not in nomes}, "Bloco": soma(a, nomes)}


def efeitos(a, b, fixos):
    return {n: (resolver(a, n, True).theta, resolver(b, n, True).theta) for n in fixos}


def contar(resultados):
    d = [abs(x - y) for x, y in resultados.values()]
    return max(d), sum(v > Q(1, 100) for v in d)


def diagnostico():
    linhas, detalhe, alternativas = [], [], []
    for e, f in pairwise(edicoes()):
        a, b = painel(e, 2023), painel(f, 2023)
        fixos = [n for n in a if a[n] == b[n]]
        mudam = [n for n in a if a[n] != b[n]]
        base = efeitos(a, b, fixos)
        maior, qtde = contar(base)
        blocos = list(grupos(a, b))
        if len(blocos) > 1:
            raise ValueError(f"{e}/{f}: mais de um bloco, rever desenho antes de somar casos.")
        bloco = blocos[0] if blocos else ()
        delta = [None] * 4
        maximo = acima = None
        if bloco:
            delta = [y - x for x, y in zip(soma(a, bloco), soma(b, bloco))]
            # Controle: todas as escolhas de mesmo tamanho entre as linhas revistas.
            for g in combinations(mudam, len(bloco)):
                ajuste = efeitos(agregar(a, g), agregar(b, g), fixos)
                limite, num = contar(ajuste)
                alternativas.append(
                    {
                        "antes": e,
                        "depois": f,
                        "grupo": " + ".join(g),
                        "selecionado": int(g == bloco),
                        "maximo": limite,
                        "acima_1pp": num,
                    }
                )
                if g == bloco:
                    maximo, acima = limite, num
                    for n, (x, y) in ajuste.items():
                        detalhe.append(
                            {
                                "antes": e,
                                "depois": f,
                                "subsetor": n,
                                "original_antes": base[n][0],
                                "original_depois": base[n][1],
                                "agrupado_antes": x,
                                "agrupado_depois": y,
                            }
                        )
        linhas.append(
            {
                "antes": e,
                "depois": f,
                "iguais": len(fixos),
                "maximo": maior,
                "acima_1pp": qtde,
                "bloco": " + ".join(bloco),
                "delta_i": delta[0],
                "delta_k": delta[1],
                "delta_f": delta[2],
                "delta_l": delta[3],
                "agrupado_max": maximo,
                "agrupado_acima_1pp": acima,
            }
        )
    return linhas, detalhe, alternativas
