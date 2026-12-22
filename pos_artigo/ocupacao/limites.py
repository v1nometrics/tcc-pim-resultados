"""Duas definições de emprego. Limites em frações exatas, sem supor linearidade da DEA."""

import csv
from fractions import Fraction as Q
from functools import cache
from itertools import pairwise
from math import prod

from pos_artigo.analise import referencia
from pos_artigo.cadernos import RECENTE, SETORES, painel, precos
from pos_artigo.certificado import resolver
from pos_artigo.ritmo import DUPLA, PONTAS, cenarios_dupla

from .emprego import ANO, BASE, EDICOES, checar_painel


def conferir_leitura():
    registros = {}
    with (BASE / "ocupacao.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            d, n, a = r["edicao"], r["subsetor"], int(r["ano"])
            chave = d, f"{a}/{n}"
            if chave in registros or int(r["pagina"]) != 81 + a - (int(d[:4]) - 5):
                raise ValueError(f"Chave ou página inválida em {chave}.")
            l, e, s, c = [
                int(r[x])
                for x in ("ampla", "restrita", "massa_mensal_brl", "salario_medio_centavos")
            ]
            if checar_painel(l, e) != int(r["diferenca"]) or l != painel(d, a)[n][3]:
                raise ValueError(f"Ocupação divergente em {chave}.")
            if min(s, c) <= 0 or abs(Q(s * 100, e) - c) > Q(1, 2):
                raise ValueError(f"Salários incompatíveis em {chave}.")
            registros[chave] = l, e, s
    if set(registros) != {(d, f"{a}/{n}") for d in EDICOES for a in ANO for n in SETORES}:
        raise ValueError("Cobertura incompleta.")
    with (BASE / "conferencia.csv").open(encoding="utf-8") as f:
        controles = list(csv.DictReader(f))
    if len(controles) != 45 or {(r["edicao"], int(r["ano"])) for r in controles} != {
        (d, a) for d in EDICOES for a in ANO
    }:
        raise ValueError("Faltam controles.")
    for q in controles:
        d, a = q["edicao"], q["ano"]
        for j, c in [(1, "restrita"), (2, "massa_brl")]:
            v = sum(registros[d, f"{a}/{n}"][j] for n in SETORES)
            if int(q["residuo_" + c]) != 0 or v + int(q["limpeza_" + c]) != int(q["total_" + c]):
                raise ValueError(f"Total divergente em {d}, {a}, {c}.")
    return registros


def modelos(obs, d):
    ampla = referencia(d, 2021, 2025)
    restrita = {k: (*v[:3], obs[d, k][1]) for k, v in ampla.items()}
    massa = {k: (*v[:3], obs[d, k][2] * precos()[int(k[:4])][0]) for k, v in ampla.items()}
    return {"ampla": ampla, "restrita": restrita, "massa": massa}


def interpolar(x, y, t):
    if x.keys() != y.keys() or type(t) not in (int, Q) or not 0 <= t <= 1:
        raise ValueError("Chaves ou fração inválidas.")
    z = {}
    for k, v in x.items():
        if v[:3] != y[k][:3] or not 0 < v[3] <= y[k][3]:
            raise ValueError("Só a quarta coluna pode variar, em ordem crescente.")
        z[k] = (*v[:3], v[3] + t * (y[k][3] - v[3]))
    return z


def caixa(x, y, chaves):
    """Para θ mínimo, baixa o alvo e eleva os demais. Para o máximo, inverte."""
    interpolar(x, y, 0)
    limites = {}
    for k in chaves:
        inferior = resolver(y | {k: x[k]}, k, False).theta
        superior = resolver(x | {k: y[k]}, k, False).theta
        if not 0 < inferior <= superior <= 1:
            raise ArithmeticError((k, inferior, superior))
        limites[k] = inferior, superior
    return limites


def multiplicador(theta, nomes):
    """Potência 2n da razão entre os índices do segundo e do primeiro biênios."""
    return prod(Q(theta["2025/" + n] * theta["2021/" + n], theta["2023/" + n] ** 2) for n in nomes)


def intervalo(m, nomes):
    def extremo(k):
        return multiplicador(
            {ch: v[1 - k if ch.startswith("2023/") else k] for ch, v in m.items()}, nomes
        )

    return extremo(0), extremo(1)


def classificar(a, b):
    if a > b or a <= 0:
        raise ValueError("Intervalo incorreto.")
    return int(a > 1) - int(b < 1)


def particionar(limites, avaliar, sinal, maximo=12):
    """Partição adaptativa. Basta um contraexemplo para refutar o sinal estrito."""
    if sinal not in (-1, 1):
        raise ValueError("Sinal esperado não estrito.")

    @cache
    def avaliar_uma_vez(t):
        return avaliar(t)

    pilha = [(Q(0), Q(1), 0)]
    folhas = []
    inconclusivo = False
    while pilha:
        a, b, prof = pilha.pop()
        inferior, superior = limites(a, b)
        estado = classificar(inferior, superior)
        if estado == sinal:
            folhas.append((a, b, inferior, superior, estado))
            continue
        meio = (a + b) / 2
        for t in (a, meio, b):
            r = avaliar_uma_vez(t)
            if r < inferior or r > superior:
                raise ArithmeticError("Observação fora do intervalo.")
            if classificar(r, r) != sinal:
                return "contraexemplo", folhas, (t, r)
        if prof >= maximo:
            inconclusivo = True
            folhas.append((a, b, inferior, superior, estado))
        else:
            pilha.extend(((meio, b, prof + 1), (a, meio, prof + 1)))
    if (
        not folhas
        or folhas[0][0] != 0
        or folhas[-1][1] != 1
        or any(x[1] != y[0] for x, y in pairwise(folhas))
    ):
        raise ArithmeticError("Cobertura incompleta.")
    return ("inconclusivo" if inconclusivo else "provado"), folhas, None


def cenarios(painel):
    sem = [n for n in SETORES if n not in DUPLA]
    yield "todos", SETORES, painel
    yield "media", sem, painel
    yield "ambas", sem, {k: v for k, v in painel.items() if k.split("/", 1)[1] in sem}


def resumos(obs, edicoes=EDICOES):
    linhas = []
    for d in edicoes:
        for nome, ref in modelos(obs, d).items():
            for linha in cenarios_dupla(ref):
                linhas.append({"edicao": d, "medida": nome, **linha})
    return linhas


def pct(r, n):
    # A conta que determina o sinal usa a fração r, sem conversão.
    return format(100 * (float(r) ** (1 / (2 * n)) - 1), ".9f")


def certificar(caso, nomes, e, l):
    """Certifica um único conjunto de avaliados e referências."""
    provas, pontos = [], []
    alvos = [f"{a}/{n}" for a in PONTAS for n in nomes]
    n = len(nomes)

    def valor(t):
        ref = interpolar(e, l, t)
        theta = {k: resolver(ref, k, False).theta for k in alvos}
        return multiplicador(theta, nomes)

    @cache
    def limites(a, b):
        faixas = caixa(interpolar(e, l, a), interpolar(e, l, b), alvos)
        if a == 0 and b == 1:
            for k, (u, v) in faixas.items():
                pontos.append(
                    {
                        "cenario": caso,
                        "ano": int(k[:4]),
                        "subsetor": k[5:],
                        "minimo": round(float(u), 12),
                        "maximo": round(float(v), 12),
                        "minimo_exato": u,
                        "maximo_exato": v,
                    }
                )
        return intervalo(faixas, nomes)

    razao = valor(Q(1))
    sinal = classificar(razao, razao)
    inicio, fim = limites(Q(0), Q(1))
    estado, folhas, contra = particionar(limites, valor, sinal)
    for a, b, u, v, ss in folhas:
        provas.append(
            {
                "cenario": caso,
                "t_inicial": a,
                "t_final": b,
                "menor_pct": pct(u, n),
                "maior_pct": pct(v, n),
                "sinal": ss,
                "menor_exato": u,
                "maior_exato": v,
            }
        )
    res = {
        "cenario": caso,
        "n": n,
        "sinal_amplo": sinal,
        "razao_ampla_pct": pct(razao, n),
        "independente_min_pct": pct(inicio, n),
        "independente_max_pct": pct(fim, n),
        "sinal_independente": classificar(inicio, fim),
        "resultado_comum": estado,
        "partes": len(folhas),
        "minimo_comum_pct": pct(min(q[2] for q in folhas), n) if not contra else "",
        "maximo_comum_pct": pct(max(q[3] for q in folhas), n) if not contra else "",
        "contraexemplo_t": contra[0] if contra else "",
        "contraexemplo_pct": pct(contra[1], n) if contra else "",
    }
    return res, provas, pontos


def executar_limites(obs):
    dados = modelos(obs, RECENTE)
    res, provas, pontos = [], [], []
    for (caso, nomes, e), (_, _, l) in zip(
        cenarios(dados["restrita"]), cenarios(dados["ampla"]), strict=True
    ):
        resultado, blocos, extremos = certificar(caso, nomes, e, l)
        res.append(resultado)
        provas.extend(blocos)
        pontos.extend(extremos)
    return {"intervalos.csv": res, "particao.csv": provas, "extremos.csv": pontos}
