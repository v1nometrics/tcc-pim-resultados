"""Tamanho, composição e companheiros na razão de hiato tecnológico do PIM.

A unidade que muda de grupo é a trajetória inteira. Protocolo em protocolo_grupos.md.
"""

from fractions import Fraction as Q
from functools import reduce
from itertools import combinations
from math import ceil
from operator import or_
from statistics import mean

from .analise import COUROS, congelado
from .cadernos import SETORES
from .certificado import resolver

BITS = {nome: 1 << i for i, nome in enumerate(SETORES)}
FIXOS = {COUROS, "Brinquedos"}
PRECISAO = 10**18
UNIDADE = 30 * PRECISAO  # mmc(5, 6) para as médias temporais.
ESCALA = 48 * UNIDADE  # mmc(6, 16) para as médias de grupo.


def _conferir(hist):
    totais = {(r["subsetor"], r["ano"]) for r in hist}
    if len(hist) != len(totais) or totais != congelado().keys():
        raise ValueError("Chaves incompletas ou duplicadas no painel anual.")
    grupos = {r["subsetor"]: r["grupo"] for r in hist}
    if (
        any(grupos[r["subsetor"]] != r["grupo"] for r in hist)
        or grupos["Brinquedos"] != 1
        or grupos[COUROS] != 2
        or sorted(grupos.values()) != [1] + [2] * 16 + [3] * 6
    ):
        raise ValueError("Os grupos ou as duas posições fixas mudaram.")
    return grupos


def encaixar(hist):
    """Quatro VRS. O quociente polo anual / grupo reunido não é um TGR."""
    grupos = _conferir(hist)
    periodo = congelado()
    for r in hist:
        n, ano, g = r["subsetor"], r["ano"], r["grupo"]
        interno = {k: v for k, v in periodo.items() if grupos[k[0]] == g}
        polo = resolver(periodo, (n, ano), True).theta
        grupo = resolver(interno, (n, ano), True).theta
        if not (polo <= grupo <= r["interno"] and polo <= r["vrs"] <= r["interno"]):
            raise ArithmeticError("A referência maior não pode aumentar a eficiência.")
        mista = r["vrs"] / grupo
        yield {
            "subsetor": n,
            "ano": ano,
            "grupo": g,
            "polo_ano": r["vrs"],
            "grupo_ano": r["interno"],
            "tgr_ano": r["tgr"],
            "polo_periodo": polo,
            "grupo_periodo": grupo,
            "tgr_periodo": polo / grupo,
            "mista": mista,
            "mista_limitada": min(mista, 1),
        }


def particoes():
    """Um bit por subsetor. Couros fica no grupo maior mesmo quando ausente."""
    livres = [bit for n, bit in BITS.items() if n not in FIXOS]
    total = sum(livres) | BITS[COUROS]
    pequenos = [sum(c) for c in combinations(livres, 6)]
    return pequenos, [total ^ m for m in pequenos]


def alternativas(dados, alvo, escolhas):
    """Reutiliza uma prova para todas as escolhas que contêm seu suporte.

    O dual da união vale para cada subconjunto. Se todos os pares com peso positivo
    continuam disponíveis, a mesma expansão é atingível. Para o restante, separar
    pelo primeiro par ausente reduz a união e cria ramos disjuntos.
    """
    if not escolhas or any(not m & alvo for m in escolhas):
        raise ValueError("O avaliado precisa pertencer a todas as referências.")

    def visitar(opcoes):
        uniao = reduce(or_, opcoes)
        painel = {k: v for k, v in dados.items() if k & uniao}
        prova = resolver(painel, alvo, True)
        if prova.phi != 1:
            for par in prova.pesos:
                faltam = [m for m in opcoes if not m & par]
                if faltam:
                    yield from visitar(faltam)
                    opcoes = [m for m in opcoes if m & par]
                    if not opcoes:
                        return
        yield opcoes, prova.phi

    yield from visitar(escolhas)


def _medias(dados, anuais, alvo, escolhas):
    # Arredondar só depois de dividir os escores exatos. O erro máximo em D é
    # 10^-18. Em cada média o peso dos anos soma 1, inclusive para Couros.
    valores = dict.fromkeys(escolhas, 0)
    anos = [a for a in dados if alvo in dados[a]]
    fator = 30 // len(anos)
    for a in anos:
        meta = anuais[alvo, a]
        for bloco, phi in alternativas(dados[a], alvo, escolhas):
            razao = meta * phi
            if not 0 < razao <= 1:
                raise ArithmeticError("TGR fora de (0,1] em referências encaixadas.")
            parcela = round(PRECISAO * razao) * fator
            for m in bloco:
                valores[m] += parcela
    return valores


def _rotulo(m):
    return " ".join(f"{i + 1:02d}" for i in range(len(SETORES)) if m & (1 << i))


def comparar(hist):
    """Todas as partições condicionais, a posição observada e a ponte de médias."""
    grupos = _conferir(hist)
    pequenos, grandes = particoes()
    totais = {3: dict.fromkeys(pequenos, 0), 2: dict.fromkeys(grandes, 0)}
    reais = {g: sum(BITS[n] for n in SETORES if grupos[n] == g) for g in (2, 3)}
    anuais = {(BITS[r["subsetor"]], r["ano"]): r["vrs"] for r in hist}
    dados = {a: {} for a in range(2018, 2024)}
    for (n, a), linha in congelado().items():
        dados[a][BITS[n]] = linha

    setores = []
    for nome, bit in BITS.items():
        g = grupos[nome]
        if g == 1:
            continue
        observado = mean(r["tgr"] for r in hist if r["subsetor"] == nome)
        linha = {
            "id": bit.bit_length(),
            "subsetor": nome,
            "grupo": g,
            "observado": observado,
        }
        for grupo, somas in totais.items():
            escolhas = [m for m in somas if m & bit]
            linha[f"n_{grupo}"] = len(escolhas)
            if not escolhas:
                linha[f"media_{grupo}"] = None
                continue
            valores = _medias(dados, anuais, bit, escolhas)
            linha[f"media_{grupo}"] = Q(sum(valores.values()), UNIDADE * len(valores))
            if grupo == g:
                if abs(Q(valores[reais[g]], UNIDADE) - observado) > Q(1, 2 * PRECISAO):
                    raise ArithmeticError(
                        "A divisão de origem não reproduziu o TGR anual."
                    )
                linha["pares_observados"] = observado - linha[f"media_{g}"]
                minimo = min(valores.values())
                linha["minimo"] = Q(minimo, UNIDADE)
                linha["no_minimo"] = sum(v == minimo for v in valores.values())
                linha["maximo"] = Q(max(valores.values()), UNIDADE)
            for m, v in valores.items():
                somas[m] += v
        setores.append(linha)

    def distancia(campo):
        def media(g):
            return mean(r[campo or f"media_{g}"] for r in setores if r["grupo"] == g)

        return media(2) - media(3)

    observada = distancia("observado")
    condicional = distancia(None)
    linhas, diferencas = [], []
    for m, b in zip(pequenos, grandes, strict=True):
        maior, menor = 3 * totais[2][b], 8 * totais[3][m]
        dif = maior - menor
        # A posição é exata só se o intervalo numérico não permitir troca de ordem.
        if m != reais[3] and abs(dif - ESCALA * observada) <= ESCALA // PRECISAO:
            raise ArithmeticError(
                "Recalcule o empate com frações exatas antes de ordenar."
            )
        diferencas.append(dif)
        linhas.append(
            {
                "seis": _rotulo(m),
                "observado": int(m == reais[3]),
                "maior": Q(maior, ESCALA),
                "menor": Q(menor, ESCALA),
                "diferenca": Q(dif, ESCALA),
            }
        )
    n = len(diferencas)
    d = sorted(diferencas)

    acima = {v: i for i, v in enumerate(reversed(d), 1)}
    for r, dif in zip(linhas, diferencas, strict=True):
        r["acima"] = acima[dif]

    def quantil(p):
        return Q(d[ceil(n * Q(p, 100)) - 1], ESCALA)

    media = Q(sum(d), ESCALA * n)
    resumo = {
        "divisoes": n,
        "ao_menos_observada": next(r["acima"] for r in linhas if r["observado"]),
        "minimo": Q(d[0], ESCALA),
        "q05": quantil(5),
        "mediana": quantil(50),
        "q95": quantil(95),
        "maximo": Q(d[-1], ESCALA),
        "media": media,
        "condicional": condicional,
        "observada": observada,
        "avaliados": condicional - media,
        "companheiros": observada - condicional,
    }
    return setores, linhas, resumo


def web(setores, linhas, resumo, tgr):
    """Quatro divisões imediatas. As demais só são lidas quando o usuário escolhe."""
    barras = [0] * 30
    for r in linhas:
        j = (r["diferenca"] * 50) // 1 + 8
        if not 0 <= j < len(barras):
            raise ValueError("A diferença saiu da área reservada ao histograma.")
        barras[j] += 1
    casos = {
        "estudo": next(r for r in linhas if r["observado"]),
        "menor": min(linhas, key=lambda r: r["diferenca"]),
        "maior": max(linhas, key=lambda r: r["diferenca"]),
        "mediana": next(r for r in linhas if r["diferenca"] == resumo["mediana"]),
    }
    seis = []
    for r in setores:
        if r["grupo"] == 3:
            linhas_n = [x for x in tgr if x["subsetor"] == r["subsetor"]]
            seis.append(
                {
                    "nome": r["subsetor"],
                    "estudo": r["observado"],
                    "media": r["media_3"],
                    "periodo": mean(x["tgr_periodo"] for x in linhas_n),
                }
            )
    return {"casos": casos, "barras": barras, "seis": seis, "media": resumo["media"]}
