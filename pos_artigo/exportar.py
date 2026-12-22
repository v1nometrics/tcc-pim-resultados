"""Publicação determinística dos cálculos da nota. Sem escrita no acervo original."""

import csv
import json
from fractions import Fraction as Q
from io import StringIO
from statistics import geometric_mean, mean

from . import colegas, ocupacao, perguntas, ritmo
from .analise import (
    ANTES,
    COUROS,
    DEPOIS,
    Registros,
    certificar_mudanca,
    decompor,
    reais,
    referencia,
    resumo,
    retirar,
    trajetoria,
    transicoes,
)
from .blocos import diagnostico
from .cadernos import (
    AMPLAS,
    BASE,
    HISTORICO,
    RECENTE,
    SETORES,
    anos,
    edicoes,
    fontes,
    painel,
    validar_original,
)
from .certificado import resolver
from .confronto import confrontar
from .ponte import comparar
from .rateio import agregar, auditar_pesos, estimar
from .relatorio import (
    SERIES,
    anuais,
    auditar_provas,
    comparacoes,
    compor,
    controle_perimetro,
    estatistica,
    limites,
    serializar,
)
from .triagem import intervalos, sensibilidade

DESTINO = BASE / "resultados"
SITE = BASE.parent / "docs"


def csv_bytes(campos, linhas):
    io = StringIO()
    w = csv.DictWriter(io, fieldnames=campos, lineterminator="\n")
    w.writeheader()
    for r in linhas:
        w.writerow(
            {k: f"{float(v):.12f}" if isinstance(v, (Q, float)) else v for k, v in r.items()}
        )
    return io.getvalue().encode()


def json_bytes(objeto):
    return (
        json.dumps(
            objeto,
            ensure_ascii=False,
            default=float,
            allow_nan=False,
            separators=(",", ":"),
            sort_keys=True,
        )
        + "\n"
    ).encode()


def resumo_dinamica(pares):
    return dict(subsetores=len({n for n, _ in pares}), transicoes=len(pares), **resumo(pares))


def janelas():
    # Todas as interseções com o horizonte original e a extensão pós-2023.
    for ini, fim in [(2018, 2023), (2019, 2023), (2020, 2023), (2021, 2023), (2021, 2025)]:
        for ed in AMPLAS:
            if ini in anos(ed) and fim in anos(ed):
                yield ed, ini, fim


def sem_um(ed, serie, reg, omitido):
    """Quebra a retirada em composição e nova tecnologia de referência.

    Com a fronteira global constante em cada exercício, o produto dos M é
    a razão entre os extremos. Se nenhum λ positivo saiu, tanto a projeção
    como os preços ainda certificam o ótimo. Demais extremos são reestimados.
    """
    ini, fim, zero = SERIES[ed]
    ref = referencia(ed, ini, fim, zero, excluir=omitido)
    indices = []
    for n in SETORES:
        if n == omitido:
            continue
        primeiro = min(y for s, y in serie if s == n)
        pontas = []
        for ano in (primeiro, fim):
            alvo = f"{ano}/{n}"
            prova = reg.provas[ed, ano, "global", alvo]
            if any(k not in ref for k in prova.pesos):
                prova = resolver(ref, alvo, False)
            pontas.append(prova.theta)
        indices.append(float(pontas[1] / pontas[0]) ** (1 / (fim - primeiro)))
    retidos = {k: v for k, v in serie.items() if k[0] != omitido}
    pares = transicoes(retidos)
    return {
        "edicao": ed,
        "omitido": omitido,
        "transicoes": len(pares),
        "completo": resumo(transicoes(serie))["M"],
        "fixo": resumo(pares)["M"],
        "reestimado": geometric_mean(indices),
    }


def historico(serie):
    """Reestima também o conjunto interno de cada grupo mantendo os rótulos."""
    with (BASE.parent / "data/processed/dea_scores.csv").open(encoding="utf-8") as f:
        itens = list(csv.DictReader(f))
    orig = {(r["subsetor"], int(r["ano"])): r for r in itens}
    if set(orig) != set(serie) or len(itens) != len(serie):
        raise ValueError("Chaves da etapa 09 incompatíveis.")
    for (n, ano), r in serie.items():
        ant = orig[n, ano]
        g = int(ant["cluster"]) + 1
        subset = {
            s: v
            for s, v in reais(HISTORICO, ano, 1).items()
            if orig[s, ano]["cluster"] == ant["cluster"]
        }
        interno = resolver(subset, n, True).theta
        if interno < r["vrs"]:
            raise ArithmeticError("A fronteira do grupo excede a metafronteira.")
        yield dict(
            subsetor=n,
            ano=ano,
            grupo=g,
            vrs_arquivo=ant["eff_vrs"],
            crs_arquivo=ant["eff_crs"],
            escala_arquivo=ant["scale_eff"],
            tgr_arquivo=ant["tgr"],
            **r,
            interno=interno,
            tgr=r["vrs"] / interno,
        )


def resumo_setores(hist):
    for n in SETORES:
        linhas = [r for r in hist if r["subsetor"] == n]
        yield dict(
            subsetor=n,
            grupo=linhas[0]["grupo"],
            anos=len(linhas),
            na_fronteira=sum(r["vrs"] == 1 for r in linhas),
            **{k: mean(r[k] for r in linhas) for k in ("vrs", "crs", "escala", "tgr")},
        )


def por_grupo(setores):
    """Uma média por subsetor antes da média de grupo, inclusive para Couros."""
    for g in (1, 2, 3):
        linhas = [r for r in setores if r["grupo"] == g]
        yield dict(
            grupo=g,
            subsetores=len(linhas),
            **{k: mean(r[k] for r in linhas) for k in ("vrs", "crs", "escala", "tgr")},
        )


def quadro(hist, pares):
    """As nove linhas do Malmquist da etapa 12, antes e depois do recálculo."""
    grupo = {r["subsetor"]: r["grupo"] for r in hist}
    nomes = ("PEC", "SC", "EC", "BPC", "M")
    with (SITE / "malmquist-global.csv").open(encoding="utf-8") as f:
        legado = {}
        for r in csv.DictReader(f):
            k = r["subsetor"], int(r["t"])
            if k in legado or int(r["t1"]) != k[1] + 1 or int(r["grupo"]) != grupo[k[0]]:
                raise ValueError(f"Chave divergente no Malmquist da etapa 12: {k}.")
            legado[k] = {c: Q(r[c]) for c in nomes}
    if pares.keys() != legado.keys() or len(pares) != 114:
        raise ValueError("As transições divergem da etapa 12.")
    blocos = {f"{t}–{t + 1}": [k for k in pares if k[1] == t] for t in range(2018, 2023)}
    blocos.update({f"Grupo {g}": [k for k in pares if grupo[k[0]] == g] for g in (1, 2, 3)})
    blocos["Total"] = list(pares)
    for rotulo, chaves in blocos.items():
        anterior = resumo({k: legado[k] for k in chaves})
        atual = resumo({k: pares[k] for k in chaves})
        yield dict(
            bloco=rotulo, pares=len(chaves), **{f"{c}_arquivo": anterior[c] for c in nomes}, **atual
        )


def dinamica():
    reg = Registros()
    base, pares, provas, retiradas, tabela, periodos = {}, [], [], [], [], []
    for ed, (ini, fim, zero) in SERIES.items():
        s = trajetoria(ed, ini, fim, zero=zero, registrar=reg)
        base[ed] = s
        p = transicoes(s)
        for (n, t), obs in p.items():
            pares.append(dict(edicao=ed, subsetor=n, t=t, t1=t + 1, **obs))
        for t in range(ini, fim):
            l = {k: r for k, r in p.items() if k[1] == t}
            periodos.append(dict(edicao=ed, t=t, t1=t + 1, **resumo_dinamica(l)))
        retiradas.extend(sem_um(ed, s, reg, n) for n in SETORES)
        print(f"{ed}: {len(s)} pontos, {len(p)} pares e 23 retiradas.", flush=True)
    provas.extend(serializar(reg, "real"))
    for ed, ini, fim in janelas():
        principal = ed in SERIES and SERIES[ed][:2] == (ini, fim)
        s = base[ed] if principal else trajetoria(ed, ini, fim)
        regra = "arquivo" if principal and ed == HISTORICO else "observado"
        tabela.append(
            dict(edicao=ed, inicio=ini, fim=fim, regra=regra, **resumo_dinamica(transicoes(s)))
        )
    for ed, regra, zero, dup in [
        (HISTORICO, "observado", 0, False),
        (RECENTE, "piso_1", 1, False),
        (RECENTE, "duplicata_ptax", 0, True),
    ]:
        ini, fim, _ = SERIES[ed]
        s = trajetoria(ed, ini, fim, zero=zero, duplicar=dup)
        tabela.append(
            dict(edicao=ed, inicio=ini, fim=fim, regra=regra, **resumo_dinamica(transicoes(s)))
        )
    return base, pares, provas, retiradas, tabela, periodos


def caderno_web(tab):
    series, registros = {}, []
    chaves = ("vrs", "crs", "escala")
    urls = fontes()
    for ed in edicoes():
        series[ed] = []
        a = painel(ed, 2023)
        for n in SETORES:
            v = tab[ed, 2023, n]
            series[ed].append([*a[n], *(round(float(v[k]), 9) for k in chaves)])
            registros.append(
                dict(
                    edicao=ed,
                    ano=2023,
                    subsetor=n,
                    icms_brl=a[n][0],
                    investimento_usd=a[n][1],
                    faturamento_brl=a[n][2],
                    emprego=a[n][3],
                    **{k: v[k] for k in chaves},
                    fonte=urls[ed]["url"],
                )
            )
    pontos = [[p["delta"], round(float(p["vrs"]), 9), round(float(p["crs"]), 9)] for p in limites()]
    return {
        "setores": list(SETORES),
        "valores": series,
        "pontos": pontos,
        "fontes": {e: urls[e]["url"] for e in series},
    }, registros


def painel_verificado(hist, pares, acervo):
    """Preserva as colunas observadas, o grupo e o Malmquist da etapa 10."""
    atual = {(r["subsetor"], r["ano"]): r for r in hist}
    m = {(p["subsetor"], p["t1"]): p["M"] for p in pares if p["edicao"] == HISTORICO}
    if len(atual) != len(hist) or len(acervo) != len(hist):
        raise ValueError("Chaves divergentes entre arquivo e reestimação.")
    linhas = []
    for r in acervo:
        k = r["subsetor"], r["ano"]
        if k not in atual:
            raise ValueError("Ano ou subsetor ausente ou repetido no painel.")
        x = atual.pop(k)
        linhas.append(
            {
                **r,
                "dea": x["vrs"],
                "crs": x["crs"],
                "escala": x["escala"],
                "interna": x["interno"],
                "tgr": x["tgr"],
                "malmquist_global": m.pop(k, None),
            }
        )
    if atual or m:
        raise ValueError("Observações sem correspondência no painel.")
    return linhas


def substituir(x, y, n, j):
    linha = (*x[n][:j], y[n][j], *x[n][j + 1 :])
    return resolver({**x, n: linha}, COUROS, True).theta


def montar():
    arquivos = {}

    def salvar(nome, linhas):
        linhas = list(linhas)
        arquivos[DESTINO / (nome + ".csv")] = csv_bytes(tuple(linhas[0]), linhas)

    print(f"{validar_original()} valores originais conferidos.", flush=True)
    tab, reg = anuais()
    p = comparacoes(tab)
    episodios, detalhe, alternativas = diagnostico()
    for nome, linhas in confrontar(tab).items():
        salvar(nome, linhas)
    triagem = list(intervalos(reg.provas))
    salvar("triagem", triagem)
    salvar("blocos", episodios)
    salvar("agregacao", detalhe)
    salvar("alternativas", alternativas)
    dados, registros = caderno_web(tab)
    dados["triagem"] = sensibilidade(triagem)
    arquivos[SITE / "revisoes-2023.csv"] = csv_bytes(tuple(registros[0]), registros)
    salvar("anuais", (dict(edicao=e, ano=a, subsetor=n, **r) for (e, a, n), r in tab.items()))
    salvar("revisoes", (dict(antes=e, depois=f, subsetor=n, **r) for (e, f, n), r in p.items()))
    salvar("simulacao", limites())
    recortes = (HISTORICO, ANTES, DEPOIS, "2024-12", "2025-12", RECENTE)
    influencias, extremos = [], []
    for ed in recortes:
        a = painel(ed, 2023)
        for m in ("vrs", "crs"):
            provas = {n: reg.provas[ed, 2023, m, n] for n in a}
            for n in a:
                inf = retirar(a, n, m == "vrs", provas)
                influencias.append(dict(edicao=ed, omitido=n, modelo=m, **inf))
    for n in SETORES:
        a, b = painel(HISTORICO, 2023), painel(RECENTE, 2023)
        for m in ("vrs", "crs"):
            direta, indireta = decompor(a, b, n, m == "vrs")
            extremos.append(
                {
                    "subsetor": n,
                    "modelo": m,
                    "antes": tab[HISTORICO, 2023, n][m],
                    "depois": tab[RECENTE, 2023, n][m],
                    "propria": direta,
                    "referencias": indireta,
                }
            )
    salvar("influencia_anual", influencias)
    salvar("primeira_ultima", extremos)
    # Testes de uma célula de cada vez em ambos os sentidos.
    a, b = painel(ANTES, 2023), painel(DEPOIS, 2023)
    celulas = []
    for n in SETORES:
        for j, campo in enumerate("IKFL"):
            if a[n][j] == b[n][j]:
                continue
            celulas.append(
                {
                    "subsetor": n,
                    "campo": campo,
                    "antes": a[n][j],
                    "depois": b[n][j],
                    "vrs_substituir_em_outubro": substituir(a, b, n, j),
                    "vrs_repor_em_novembro": substituir(b, a, n, j),
                }
            )
    salvar("celulas", celulas)
    print(f"{len(tab)} unidades por edição/ano. {len(p)} comparações de 2023.", flush=True)
    series, pares, reais_cert, sem, janelas_serie, periodos = dinamica()
    hist = list(historico(series[HISTORICO]))
    with (SITE / "painel.json").open(encoding="utf-8") as f:
        verificado = painel_verificado(hist, pares, json.load(f))
    arquivos[SITE / "painel-verificado.json"] = json_bytes(verificado)
    salvar("auditoria", hist)
    setores = list(resumo_setores(hist))
    salvar("subsetores", setores)
    salvar("grupos", por_grupo(setores))
    tgr = list(colegas.encaixar(hist))
    membros, grupos, estatisticas = colegas.comparar(hist)
    salvar("tgr", tgr)
    salvar("colegas", membros)
    salvar("divisoes", [estatisticas])
    arquivos[SITE / "grupos.csv"] = csv_bytes(tuple(grupos[0]), grupos)
    dados["grupos"] = colegas.web(membros, grupos, estatisticas, tgr)
    salvar("tabela4", quadro(hist, transicoes(series[HISTORICO])))
    salvar("extensao", (dict(subsetor=n, ano=y, **r) for (n, y), r in series[RECENTE].items()))
    obs, quadros, por_edicao, trajetos = perguntas.calcular(hist, series[RECENTE])
    salvar("perguntas", obs)
    salvar("perguntas_resumo", quadros)
    salvar("perguntas_edicoes", por_edicao)
    salvar("perguntas_subsetores", trajetos)
    salvar("perguntas_perfis", perguntas.perfis())
    salvar("pares", pares)
    salvar("influencia_global", sem)
    salvar("janelas", janelas_serie)
    salvar("periodos", periodos)
    tabelas, selo = comparar()
    for nome, linhas in tabelas.items():
        salvar(nome, linhas)
    arquivos[DESTINO / "provas_janela.json"] = json_bytes(selo)
    dados["cenarios"] = {x["cenario"]: round(x["M"], 10) for x in tabelas["cenarios"]}
    for m in tabelas["referenciais"]:
        r = next(
            r
            for r in janelas_serie
            if r["edicao"] == m["edicao"] and r["inicio"] == 2019 and r["fim"] == 2023
        )
        if abs(r["M"] - m["propria"]) > 1e-12:
            raise ValueError("Resultados divergentes para a janela balanceada.")
    simulacoes = estimar()
    totais, dados["rateio"] = agregar(simulacoes)
    original = {(r["subsetor"], r["ano"]): r["vrs"] for r in hist}
    if any(r["I"] != original[r["subsetor"], r["ano"]] for r in simulacoes):
        raise ArithmeticError("As partilhas neutras deveriam preservar todos os VRS.")
    salvar("pesos_rateio", auditar_pesos())
    salvar("rateio", simulacoes)
    salvar("rateio_resumo", totais)
    perfis, retiradas, ritmos = ritmo.experimentar()
    salvar("ritmo", perfis)
    salvar("retiradas", retiradas)
    salvar("ritmo_edicoes", ritmos)
    completa = next(
        r
        for r in ritmos
        if (r["edicao"], r["modelo"], r["exclusao"]) == (RECENTE, "base", "nenhuma")
    )
    dados["ritmo"] = {
        "todos": [completa[k] for k in ("antes", "depois")],
        "retiradas": [
            [
                r[k]
                for k in (
                    "primeiro",
                    "segundo",
                    "fixa_antes",
                    "fixa_depois",
                    "nova_antes",
                    "nova_depois",
                )
            ]
            for r in retiradas
        ],
    }
    dados["emprego"] = ocupacao.opcoes()
    arquivos[SITE / "revisoes.json"] = json_bytes(dados)
    prova = serializar(reg) + reais_cert
    arquivos[DESTINO / "certificados.jsonl"] = b"".join(json_bytes(r) for r in prova)
    auditar_provas(prova)
    analise = {
        "bases": {ed: compor(tab, ed) for ed in AMPLAS},
        "comparacoes": {
            m: {
                label: estatistica(p, m, flag)
                for label, flag in [("todas", False), ("iguais", True)]
            }
            for m in ("vrs", "crs")
        },
        "perimetro": {ed: controle_perimetro(ed) for ed in (ANTES, DEPOIS)},
        "couros": {k: str(v) for k, v in certificar_mudanca(a, b).items()},
        "certificados": len(prova),
        "usos_janela": sum(map(len, selo["usos"].values())),
    }
    arquivos[DESTINO / "resumo.json"] = (
        json.dumps(
            analise,
            ensure_ascii=False,
            default=float,
            indent=2,
            allow_nan=False,
        )
        + "\n"
    ).encode()
    return arquivos
