"""Tabelas derivadas e certificados verificáveis sem bibliotecas de otimização."""

import csv
from fractions import Fraction as Q
from itertools import pairwise
from statistics import mean

from .analise import (
    ANTES,
    COUROS,
    DEPOIS,
    Registros,
    certificar_mudanca,
    extremo,
    reais,
    referencia,
    trocar,
    variacao,
)
from .cadernos import DADOS, HISTORICO, RECENTE, anos, edicoes, painel
from .certificado import Prova, resolver, verificar

SERIES = {HISTORICO: (2018, 2023, 1), RECENTE: (2021, 2025, 0)}


def anuais():
    """Mantém nominal cada seção anual. Fatores comuns por coluna se cancelam."""
    tab = {}
    reg = Registros()
    for ed in edicoes():
        for ano in anos(ed):
            a = painel(ed, ano)
            sem = {n: (0, *r[1:]) for n, r in a.items()}
            for n in a:
                v = reg.guardar(ed, ano, "vrs", a, n)
                c = reg.guardar(ed, ano, "crs", a, n)
                vs = resolver(sem, n, True).theta
                cs = resolver(sem, n, False).theta
                mx = any(a[n][j] == max(x[j] for x in a.values()) for j in (2, 3))
                ex = extremo(a, n)
                if (v < 1 and (mx or ex)) or vs > v or cs > c or c > v:
                    raise ArithmeticError(f"Inconsistência em {ed}/{ano}/{n}.")
                tab[ed, ano, n] = {
                    "vrs": v,
                    "crs": c,
                    "escala": c / v,
                    "vrs_sem_icms": vs,
                    "crs_sem_icms": cs,
                    "extremo_insumos": int(ex),
                    "maximo_produto": int(mx),
                }
    return tab, reg


def comparacoes(tab):
    saida = {}
    for e, f in pairwise(edicoes()):
        a, b = painel(e, 2023), painel(f, 2023)
        for n in a:
            saida[e, f, n] = variacao(a, b, n, tab[e, 2023, n], tab[f, 2023, n])
    return saida


def estatistica(pares, campo, igual):
    d = {
        k: abs(linha[campo + "_depois"] - linha[campo + "_antes"])
        for k, linha in pares.items()
        if not igual or linha["linha_igual"]
    }
    return {
        "n": len(d),
        "difere": sum(x > 0 for x in d.values()),
        "acima_1pp": sum(x > Q(1, 100) for x in d.values()),
        "acima_10pp": sum(x > Q(1, 10) for x in d.values()),
        "maximo": max(d.values()),
        "onde": max(d, key=d.get),
    }


def compor(tab, ed):
    base = {k: r for k, r in tab.items() if k[0] == ed}
    nomes = sorted({n for _, _, n in base})
    medias = {n: mean(r["vrs"] for (_, _, s), r in base.items() if n == s) for n in nomes}
    uniao = sum(bool(r["extremo_insumos"] or r["maximo_produto"]) for r in base.values())
    return {
        "n": len(base),
        "fronteira": sum(r["vrs"] == 1 for r in base.values()),
        "media_vrs": mean(medias.values()),
        "media_linhas": mean(r["vrs"] for r in base.values()),
        "sempre": [
            n for n in nomes if medias[n] == 1 and all((ed, ano, n) in base for ano in anos(ed))
        ],
        "insumos": sum(r["extremo_insumos"] for r in base.values()),
        "maximo": sum(r["maximo_produto"] for r in base.values()),
        "uniao": uniao,
        "mesmos_vrs": sum(r["vrs"] == r["vrs_sem_icms"] for r in base.values()),
        "mesmos_crs": sum(r["crs"] == r["crs_sem_icms"] for r in base.values()),
    }


def limites():
    a, b = painel(ANTES, 2023), painel(DEPOIS, 2023)
    p = certificar_mudanca(a, b)
    borda = int(p["limite"])
    grade = sorted({*range(0, borda, 25000), borda, borda + 1, p["delta"]})
    return [
        {
            "delta": d,
            "vrs": resolver(trocar(a, d), COUROS, True).theta,
            "crs": resolver(trocar(a, d), COUROS, False).theta,
        }
        for d in grade
    ]


def controle_perimetro(ed):
    """Limite condicional se Limpeza fosse linha adicional de receita não negativa."""
    a = painel(ed, 2023)
    with (DADOS / "conferencia.csv").open(encoding="utf-8") as f:
        r = next(r for r in csv.DictReader(f) if r["edicao"] == ed and r["ano"] == "2023")
    i, k, f, l = a["Têxtil"]
    ci, ck, cf, cl = a[COUROS]
    ii = Q(2 * int(r["limpeza_icms_brl"]) + i, 3)
    kk = Q(2 * int(r["limpeza_investimento_usd"]) + k, 3)
    ll = Q(2 * int(r["limpeza_emprego"]) + l, 3)
    piso = Q(f, 3)
    if ii > ci or kk > ck or ll <= cl or piso <= cf:
        raise ValueError(f"O teste de perímetro não sustenta a cota em {ed}.")
    return {
        "icms": ii,
        "investimento": kk,
        "piso_faturamento": piso,
        "emprego": ll,
        "limite_vrs": max(cl / ll, cf / piso),
    }


def serializar(reg, tipo="nominal"):
    return [
        {
            "base": tipo,
            "edicao": e,
            "ano": a,
            "modelo": m,
            "alvo": n,
            "phi": str(p.phi),
            "pesos": {k: str(v) for k, v in p.pesos.items()},
            "precos": list(map(str, p.precos)),
        }
        for (e, a, m, n), p in sorted(reg.provas.items())
    ]


def auditar_provas(linhas, anuais_apenas=False):
    """Verificação autônoma: só lê os dados e os certificados racionais."""
    tabelas = {}
    for ed in edicoes():
        for ano in anos(ed):
            for m in ("vrs", "crs"):
                tabelas["nominal", ed, ano, m] = painel(ed, ano)
    if not anuais_apenas:
        for ed, (ini, fim, zero) in SERIES.items():
            ref = referencia(ed, ini, fim, zero)
            for ano in range(ini, fim + 1):
                for m in ("vrs", "crs"):
                    tabelas["real", ed, ano, m] = reais(ed, ano, zero)
                tabelas["real", ed, ano, "global"] = ref
    esperadas = {
        (*chave, n)
        for chave, tab in tabelas.items()
        for n in tab
        if chave[-1] != "global" or n.startswith(f"{chave[2]}/")
    }
    for r in linhas:
        chave = r["base"], r["edicao"], r["ano"], r["modelo"]
        if (*chave, r["alvo"]) not in esperadas:
            raise ValueError("Chave de certificado inesperada ou duplicada.")
        esperadas.remove((*chave, r["alvo"]))
        p = Prova(Q(r["phi"]), {n: Q(w) for n, w in r["pesos"].items()}, tuple(map(Q, r["precos"])))
        verificar(tabelas[chave], r["alvo"], r["modelo"] == "vrs", p)
    if esperadas:
        raise ValueError("Certificados ausentes.")
    return len(linhas)


def validar_arquivos(arquivos):
    for nome, conteudo in arquivos.items():
        if not nome.is_file() or nome.read_bytes() != conteudo:
            raise ValueError(f"Arquivo ausente ou divergente: {nome.name}.")
