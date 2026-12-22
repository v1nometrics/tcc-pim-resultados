"""As duas primeiras perguntas do TCC com os anos completos de 2024 e 2025.

Fronteiras anuais VRS e CRS com todo o polo, fronteira interna VRS com os
grupos fixos da etapa 08 e a identidade CRS = interno × TGR × escala.
Em logaritmos, a distância −ln CRS se divide sem resíduo nas três parcelas.
O desenho está em protocolo_perguntas.md, registrado antes destas contas.
"""

import csv
from collections import Counter
from functools import cache
from math import log
from statistics import mean, median

from .analise import reais
from .cadernos import HISTORICO, ORIGINAL, RECENTE, SETORES, anos, edicoes, painel
from .certificado import resolver

TCC = tuple(range(2018, 2024))
COMUNS = (2021, 2022, 2023)
NOVOS = (2024, 2025)
CINCO = ("Diversos", "Eletroeletrônico", "Madeireiro", "Têxtil", "Duas Rodas")
# Verificação posterior ao protocolo: a dupla que já movia o ritmo da extensão.
DUPLA = frozenset({"Brinquedos", "Couros e Similares"})
PARCELAS = ("interno", "tgr", "escala")
MEDIDAS = ("vrs", "crs", "escala", "interno", "tgr")
RECORTES = {
    "A": (HISTORICO, TCC, 1),
    "B": (RECENTE, COMUNS, 0),
    "C": (RECENTE, NOVOS, 0),
}


@cache
def grupos():
    """Rótulos do TCC, fixos entre os anos: 1 Brinquedos, 2 diversificado, 3 capital."""
    rotulos = {}
    with ORIGINAL.open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            g = int(r["cluster"]) + 1
            if rotulos.setdefault(r["subsetor"], g) != g:
                raise ValueError(f"{r['subsetor']} muda de grupo entre anos.")
    tamanhos = Counter(rotulos.values())
    if set(rotulos) != set(SETORES) or [tamanhos[g] for g in (1, 2, 3)] != [1, 16, 6]:
        raise ValueError("Os grupos da etapa 08 não têm os tamanhos 1, 16 e 6.")
    return rotulos


def escores(edicao, ano, zero=0, excluir=frozenset()):
    """Uma linha por subsetor. O zero observado é marcado antes da convenção.

    Quem está em `excluir` sai da avaliação e de todas as fronteiras.
    """
    dados = {n: x for n, x in reais(edicao, ano, zero).items() if n not in excluir}
    observados = painel(edicao, ano)
    g = grupos()
    for n in SETORES:
        if n not in dados:
            continue
        vrs = resolver(dados, n, True).theta
        crs = resolver(dados, n, False).theta
        membros = {s: x for s, x in dados.items() if g[s] == g[n]}
        interno = resolver(membros, n, True).theta
        if not 0 < crs <= vrs <= interno <= 1:
            raise ArithmeticError(f"Fronteiras não encaixadas em {n}, {ano}, {edicao}.")
        yield {
            "edicao": edicao,
            "ano": ano,
            "zero": zero,
            "referencia": "sem_dupla" if excluir else "todos",
            "subsetor": n,
            "grupo": g[n],
            "icms_zero": int(observados[n][0] == 0),
            "vrs": vrs,
            "crs": crs,
            "escala": crs / vrs,
            "interno": interno,
            "tgr": vrs / interno,
        }


def distancias(r):
    """−ln CRS e suas três parcelas, todas não negativas."""
    partes = {p: -log(r[p]) for p in PARCELAS}
    total = -log(r["crs"])
    if min(partes.values()) < 0 or abs(sum(partes.values()) - total) > 1e-12:
        raise ArithmeticError(f"A identidade falhou em {r['subsetor']}, {r['ano']}.")
    return total, partes


def resumir(linhas, **chave):
    """Peso igual por subsetor: média dos anos, depois média entre subsetores."""
    por_setor = {}
    for r in linhas:
        por_setor.setdefault(r["subsetor"], []).append(r)
    medias = {}
    for n, rs in por_setor.items():
        m = {k: mean(x[k] for x in rs) for k in MEDIDAS}
        dist = [distancias(x) for x in rs]
        m["distancia"] = mean(t for t, _ in dist)
        for p in PARCELAS:
            m["d_" + p] = mean(d[p] for _, d in dist)
        medias[n] = m
    total = mean(m["distancia"] for m in medias.values())
    return {
        **chave,
        "subsetores": len(medias),
        "observacoes": len(linhas),
        "na_fronteira": sum(r["vrs"] == 1 for r in linhas),
        "fronteira_icms_zero": sum(r["vrs"] == 1 and r["icms_zero"] for r in linhas),
        "vrs_mediana": median(m["vrs"] for m in medias.values()),
        "vrs_minimo": min(r["vrs"] for r in linhas),
        **{k + "_media": mean(m[k] for m in medias.values()) for k in MEDIDAS},
        "distancia": total,
        **{
            "parcela_" + p: (mean(m["d_" + p] for m in medias.values()) / total if total else 0.0)
            for p in PARCELAS
        },
    }


def recortes(linhas, rotulo, edicao, zero, por_ano=True):
    """Polo e grupos, no período e em cada ano. Grupo vazio fica de fora."""
    blocos = [("todos", linhas)]
    if por_ano:
        blocos += [(str(a), [r for r in linhas if r["ano"] == a]) for a in sorted({r["ano"] for r in linhas})]
    for periodo, rs in blocos:
        for grupo in ("polo", 1, 2, 3):
            sel = rs if grupo == "polo" else [r for r in rs if r["grupo"] == grupo]
            if not sel:
                continue
            ref = sel[0]["referencia"]
            yield resumir(
                sel,
                recorte=rotulo,
                edicao=edicao,
                zero=zero,
                referencia=ref,
                periodo=periodo,
                grupo=grupo,
            )


def historicas(hist):
    """O recorte A vem do recálculo já conferido em auditoria.csv."""
    g = grupos()
    observados = {a: painel(HISTORICO, a) for a in TCC}
    for r in hist:
        if r["grupo"] != g[r["subsetor"]] or not r["interno"] >= r["vrs"]:
            raise ValueError("A auditoria diverge dos grupos ou das fronteiras.")
        yield {
            "edicao": HISTORICO,
            "ano": r["ano"],
            "zero": 1,
            "referencia": "todos",
            "subsetor": r["subsetor"],
            "grupo": r["grupo"],
            "icms_zero": int(observados[r["ano"]][r["subsetor"]][0] == 0),
            **{k: r[k] for k in MEDIDAS},
        }


def completas():
    """Edições em que 2024 e 2025 estão completos."""
    return [e for e in edicoes() if set(NOVOS) <= set(anos(e))]


def calcular(hist=None, extensao=None):
    """Observações de B e C, sensibilidade ao R$ 1 e às edições, resumos.

    `hist` traz o recorte A já reestimado e `extensao`, os escores da
    extensão. Sem eles, A é recalculado e a extensão vem do disco.
    """
    if hist is None:
        a = [r for ano in TCC for r in escores(HISTORICO, ano, 1)]
    else:
        a = list(historicas(hist))
    if len(a) != 137:
        raise ValueError("O recorte do TCC deve ter 137 observações.")
    recente = {z: [r for ano in COMUNS + NOVOS for r in escores(RECENTE, ano, z)] for z in (0, 1)}
    conferir_extensao(recente[0], extensao)
    obs = recente[0] + recente[1]
    resumo = list(recortes(a, "A", HISTORICO, 1))
    for z in (0, 1):
        for rotulo, anos_ in (("B", COMUNS), ("C", NOVOS)):
            sel = [r for r in recente[z] if r["ano"] in anos_]
            resumo += recortes(sel, rotulo, RECENTE, z)
    # Posterior ao protocolo: retirar a dupla da avaliação e das fronteiras.
    sem = [r for ano in COMUNS + NOVOS for r in escores(RECENTE, ano, 0, DUPLA)]
    for rotulo, anos_ in (("B", COMUNS), ("C", NOVOS)):
        resumo += recortes([r for r in sem if r["ano"] in anos_], rotulo, RECENTE, 0)
    obs += sem
    edicoes_ = []
    for e in completas():
        linhas = recente[0] if e == RECENTE else [r for ano in NOVOS for r in escores(e, ano, 0)]
        sel = [r for r in linhas if r["ano"] in NOVOS]
        edicoes_ += recortes(sel, "C", e, 0, por_ano=False)
    setores = list(trajetorias(a, recente[0], sem))
    return obs, resumo, edicoes_, setores


def conferir_extensao(linhas, extensao=None):
    """Os escores no polo devem coincidir com os da extensão."""
    if extensao is None:
        from .cadernos import BASE

        with (BASE / "resultados/extensao.csv").open(encoding="utf-8") as f:
            extensao = {(r["subsetor"], int(r["ano"])): r for r in csv.DictReader(f)}
    if len(extensao) != len(linhas):
        raise ValueError("A extensão não cobre as mesmas observações.")
    for r in linhas:
        g = extensao[r["subsetor"], r["ano"]]
        for k in ("vrs", "crs"):
            if abs(float(r[k]) - float(g[k])) > 1e-12:
                raise ValueError(f"{k} diverge da extensão em {r['subsetor']}, {r['ano']}.")


def trajetorias(a, recente, sem):
    """Persistência na fronteira e a maior parcela de cada subsetor nos anos novos."""
    g = grupos()
    for n in SETORES:
        sem_dupla = [r for r in sem if r["subsetor"] == n and r["ano"] in NOVOS]
        tcc = [r for r in a if r["subsetor"] == n]
        porano = {r["ano"]: r for r in recente if r["subsetor"] == n}
        novos = [porano[y] for y in NOVOS]
        partes = {p: mean(distancias(r)[1][p] for r in novos) for p in PARCELAS}
        dist = mean(distancias(r)[0] for r in novos)
        yield {
            "subsetor": n,
            "grupo": g[n],
            "tcc_anos": len(tcc),
            "tcc_fronteira": sum(r["vrs"] == 1 for r in tcc),
            "tcc_vrs": mean(r["vrs"] for r in tcc),
            "tcc_escala": mean(r["escala"] for r in tcc),
            "tcc_tgr": mean(r["tgr"] for r in tcc),
            **{f"vrs_{y}": porano[y]["vrs"] for y in COMUNS + NOVOS},
            "fronteira_novos": sum(r["vrs"] == 1 for r in novos),
            "icms_zero_novos": sum(r["icms_zero"] for r in novos),
            "escala_novos": mean(r["escala"] for r in novos),
            "escala_novos_sem_dupla": mean(r["escala"] for r in sem_dupla) if sem_dupla else "",
            "tgr_novos": mean(r["tgr"] for r in novos),
            "interno_novos": mean(r["interno"] for r in novos),
            "distancia_novos": dist,
            "maior_parcela": max(partes, key=partes.get) if dist else "",
        }


PERIODOS = {
    "2018_2023": (HISTORICO, TCC, 1),
    "2021_2023": (RECENTE, COMUNS, 0),
    "2024_2025": (RECENTE, NOVOS, 0),
}


def perfis():
    """Duas das três razões do k-means, por subsetor, em três períodos.

    Investimento por trabalhador, em reais de 2023, e ICMS restituído por real
    faturado, médias anuais por subsetor como na etapa 08. O salário médio
    fica de fora: a massa salarial do painel do TCC não coincide com a tabela
    de salários dos cadernos. A posição 1 é o maior investimento por
    trabalhador no período. Verificação posterior ao protocolo.
    """
    g = grupos()
    medias = {}
    for periodo, (edicao, anos_, zero) in PERIODOS.items():
        acc = {}
        for a in anos_:
            for n, (i, k, f, l) in reais(edicao, a, zero).items():
                acc.setdefault(n, []).append((k / l, i / f))
        if set(acc) != set(SETORES):
            raise ValueError(f"Faltam subsetores no período {periodo}.")
        medias[periodo] = {n: (mean(x for x, _ in v), mean(y for _, y in v)) for n, v in acc.items()}
    posicao = {
        periodo: {n: i for i, n in enumerate(sorted(m, key=lambda n: -m[n][0]), 1)}
        for periodo, m in medias.items()
    }
    for n in SETORES:
        yield {
            "subsetor": n,
            "grupo": g[n],
            **{f"investimento_trabalhador_{p}": medias[p][n][0] for p in PERIODOS},
            **{f"icms_faturamento_{p}": medias[p][n][1] for p in PERIODOS},
            **{f"posicao_investimento_{p}": posicao[p][n] for p in PERIODOS},
        }
