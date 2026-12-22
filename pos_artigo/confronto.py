"""Aplicação por ano do protocolo de compensações, fixado em 733e960."""

from fractions import Fraction as Q
from itertools import pairwise

from .blocos import agregar, contar, efeitos, grupos, soma
from .cadernos import anos, edicoes, painel


def passagens():
    for e, f in pairwise(edicoes()):
        for ano in sorted(set(anos(e)) & set(anos(f))):
            yield e, f, ano


def classificar(a, b, base):
    """Um registro por corte, mesmo com mais de um conjunto de compensações."""
    if a.keys() != b.keys() or base.keys() != {n for n in a if a[n] == b[n]}:
        raise ValueError("Avaliar exatamente as linhas estáveis sob a mesma cobertura.")
    candidatos = list(grupos(a, b))
    resumo = {
        "iguais": len(base),
        "blocos": len(candidatos),
        "sinal": int(bool(candidatos)),
        # Repetir a busca para a regra estrita. Um conjunto maior pode se
        # tornar mínimo se o menor só compensava com tolerância unitária.
        "estrito": int(any(grupos(a, b, 0))),
        "icms": int(any(a[n][0] != b[n][0] for n in a)),
    }
    casos = [
        {"subsetor": n, "vrs_antes": x, "vrs_depois": y, "mudanca": y - x}
        for n, (x, y) in base.items()
        if abs(x - y) > Q(1, 100)
    ]
    maior, quantidade = contar(base) if base else (None, 0)
    resumo.update(maximo=maior, acima_1pp=quantidade)
    detalhes = []
    for g in candidatos:
        nova = efeitos(agregar(a, g), agregar(b, g), base)
        limite, num = contar(nova) if nova else (None, 0)
        detalhes.append(
            {
                "grupo": " + ".join(g),
                "delta_k": soma(b, g)[1] - soma(a, g)[1],
                "maximo_agrupado": limite,
                "acima_agrupado": num,
            }
        )
    return resumo, detalhes, casos


def contagem(registros, criterio, valor):
    validos = [r for r in registros if r[criterio] == valor and r["iguais"] > 0]
    return {
        "linhas": sum(r["iguais"] for r in validos),
        "casos": sum(r["acima_1pp"] for r in validos),
        "cortes": len(validos),
        "afetados": sum(r["acima_1pp"] > 0 for r in validos),
    }


def confrontar(tab):
    cortes, blocos, casos, resumo = [], [], [], []
    for e, f, ano in passagens():
        a, b = painel(e, ano), painel(f, ano)
        base = {n: (tab[e, ano, n]["vrs"], tab[f, ano, n]["vrs"]) for n in a if a[n] == b[n]}
        registro, grupos_ano, achados = classificar(a, b, base)
        r = dict(ano=ano, antes=e, depois=f, **registro)
        cortes.append(r)
        blocos.extend({**r, **g} for g in grupos_ano)
        casos.extend({**r, **c} for c in achados)
    datas = {r["depois"] for r in cortes if r["ano"] == 2023 and r["sinal"]}
    outros = [r for r in cortes if r["ano"] != 2023]
    amostras = {
        str(ano): [r for r in cortes if r["ano"] == ano]
        for ano in sorted({r["ano"] for r in cortes})
    }
    amostras["outros"] = outros
    amostras["outras_datas"] = [r for r in outros if r["depois"] not in datas]
    for nome, lista in amostras.items():
        for criterio in ("sinal", "estrito", "icms"):
            for valor in (1, 0):
                resumo.append(
                    dict(
                        amostra=nome,
                        criterio=criterio,
                        presente=valor,
                        **contagem(lista, criterio, valor),
                    )
                )
    return {
        "confronto": resumo,
        "cortes": cortes,
        "compensacoes": blocos,
        "mudancas": casos,
    }
