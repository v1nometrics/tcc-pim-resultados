"""Contraprovas, versões da fonte e decomposição de produtividade no PIM."""

import csv
from collections import defaultdict
from dataclasses import dataclass, field
from fractions import Fraction as Q
from functools import cache
from itertools import pairwise
from statistics import geometric_mean

from .cadernos import HISTORICO, ORIGINAL, painel, precos
from .certificado import Painel, Prova, resolver

COUROS = "Couros e Similares"
MEC = "Mecânico"
DIV = "Diversos"
VEST = "Vestuário e Calçados"
ANTES, DEPOIS = "2024-10", "2024-11"


@dataclass
class Registros:
    provas: dict[tuple, Prova] = field(default_factory=dict)

    def guardar(self, edicao, ano, modelo, dados, nome):
        chave = edicao, ano, modelo, nome
        if chave in self.provas or modelo not in {"crs", "vrs", "global"}:
            raise ValueError(f"Chave de prova inválida ou repetida: {chave}.")
        p = resolver(dados, nome, modelo == "vrs")
        self.provas[chave] = p
        return p.theta


def mistura(dados, pesos):
    if min(pesos.values()) < 0 or sum(pesos.values()) != 1:
        raise ValueError("A mistura convexa requer pesos não negativos de soma 1.")
    return tuple(sum(peso * dados[n][j] for n, peso in pesos.items()) for j in range(4))


def intervalo(dados, alvo):
    """Limites abertos de β > 0 para o alvo minimizar sozinho I + βK."""
    i, k, *_ = dados[alvo]
    inferior, superior = Q(0), None
    for n, (ij, kj, *_) in dados.items():
        if n == alvo:
            continue
        if kj > k:
            inferior = max(inferior, Q(i - ij, kj - k))
        elif kj < k:
            valor = Q(ij - i, k - kj)
            superior = valor if superior is None else min(superior, valor)
        elif ij <= i:
            return Q(0), Q(0)
    return inferior, superior


def extremo(dados, alvo):
    minimo, maximo = intervalo(dados, alvo)
    return maximo is None or minimo < maximo


def trocar(dados: Painel, delta) -> Painel:
    """Caminho hipotético que preserva a soma. Não atribui causa à revisão."""
    if type(delta) not in (int, Q) or not 0 <= delta <= dados[MEC][0]:
        raise ValueError("Deslocamento de ICMS inválido.")
    sim = dados.copy()
    for n, sinal in ((MEC, -1), (DIV, 1)):
        i, k, f, l = dados[n]
        sim[n] = (i + sinal * delta, k, f, l)
    return sim


def certificar_mudanca(a, b):
    """Prova a classificação de Couros para TODAS as trocas de células out/nov.

    O maior insumo e o menor produto de Diversos, exceto I mantido antigo,
    bastam para atestar dominância. Com I novo, testamos o menor custo de
    cada concorrente, inclusive em combinações hipotéticas entre edições.
    """
    if set(a) != set(b) or a[COUROS] != b[COUROS]:
        raise ValueError("Amostras ou linha de Couros incompatíveis.")
    i, k, f, l = a[COUROS]
    campos = sum(x != y for n in a for x, y in zip(a[n], b[n]))
    delta = b[DIV][0] - a[DIV][0]
    if delta <= 0 or delta != a[MEC][0] - b[MEC][0]:
        raise ValueError("A variação não é compensada entre os dois subsetores.")
    if sum(v[0] for v in a.values()) != sum(v[0] for v in b.values()):
        raise ValueError("O ICMS total mudou.")
    if not (
        a[DIV][0] <= i
        and max(a[DIV][1], b[DIV][1]) <= k
        and min(a[DIV][2], b[DIV][2]) > f
        and min(a[DIV][3], b[DIV][3]) > l
    ):
        raise ValueError("O primeiro certificado de dominância falhou.")
    custo = 5 * i + k
    outros = {}
    for n in a.keys() - {COUROS}:
        ij = b[DIV][0] if n == DIV else min(a[n][0], b[n][0])
        outros[n] = 5 * ij + min(a[n][1], b[n][1])
    segundo = min(outros.values())
    if segundo <= custo:
        raise ValueError("O segundo certificado de custo estrito falhou.")

    # Ponto em que Couros toca o segmento Diversos–Vestuário no plano I,K.
    beta = intervalo(a, COUROS)[0]
    limite = i + beta * (k - a[DIV][1]) - a[DIV][0]
    borda = trocar(a, limite)
    peso = Q(a[VEST][1] - k, a[VEST][1] - a[DIV][1])
    combinado = mistura(borda, {DIV: peso, VEST: 1 - peso})
    if not 0 < limite < delta or combinado[:2] != (i, k) or combinado[2] <= f or combinado[3] <= l:
        raise ValueError("O segmento de referência não certifica o ponto de troca.")
    # Logo após o contato, há β estritamente acima do limite inferior:
    # exceto Diversos, todos os limites superiores são maiores. O custo de
    # Mecânico permanece maior mesmo no extremo final do deslocamento.
    sem_div = {n: v for n, v in trocar(a, delta).items() if n != DIV}
    if intervalo(sem_div, COUROS)[0] != beta or not extremo(sem_div, COUROS):
        raise ValueError("Outro par pode alterar o limite da simulação.")
    return {
        "campos": campos,
        "custo": custo,
        "segundo": segundo,
        "margem": segundo - custo,
        "delta": delta,
        "beta": beta,
        "limite": limite,
        "peso_diversos": peso,
        "faturamento": combinado[2],
        "emprego": combinado[3],
    }


def _trocas(a, b, alvo, antes, depois, vrs):
    if a.keys() != b.keys():
        raise ValueError("Conjuntos de referência incompatíveis.")
    if a[alvo] == b[alvo]:
        return Q(0), depois - antes
    propria = resolver({**a, alvo: b[alvo]}, alvo, vrs).theta
    pares = resolver({**b, alvo: a[alvo]}, alvo, vrs).theta
    efeito = ((propria - antes) + (depois - pares)) / 2
    return efeito, depois - antes - efeito


def decompor(a, b, alvo, vrs):
    """Média das contribuições nas duas ordens. Atribuição descritiva."""
    return _trocas(a, b, alvo, resolver(a, alvo, vrs).theta, resolver(b, alvo, vrs).theta, vrs)


def variacao(a, b, alvo, origem=None, destino=None):
    linha = {"linha_igual": int(a[alvo] == b[alvo])}
    for campo, vrs in (("vrs", True), ("crs", False)):
        antes = origem[campo] if origem else resolver(a, alvo, vrs).theta
        depois = destino[campo] if destino else resolver(b, alvo, vrs).theta
        propria, pares = _trocas(a, b, alvo, antes, depois, vrs)
        linha.update(
            {
                campo + "_antes": antes,
                campo + "_depois": depois,
                campo + "_propria": propria,
                campo + "_pares": pares,
            }
        )
    return linha


def retirar(dados, omitido, vrs, originais=None):
    """Mantém nos dois lados os mesmos avaliados. Só muda quem é referência."""
    outros = {n: r for n, r in dados.items() if n != omitido}
    if len(outros) != len(dados) - 1 or not outros:
        raise ValueError("Exclusão inválida.")
    diferencas = {}
    for n in outros:
        p = originais[n] if originais else resolver(dados, n, vrs)
        # Se a mistura certificada continua viável, o mesmo dual prova o ótimo.
        novo = resolver(outros, n, vrs).theta if omitido in p.pesos else p.theta
        diferencas[n] = novo - p.theta
    if min(diferencas.values()) < 0:
        raise ArithmeticError("Retirar um par não pode reduzir θ.")
    return {
        "avaliados": len(outros),
        "alterados": sum(x > 0 for x in diferencas.values()),
        "media": sum(diferencas.values()) / len(outros),
        "maximo": max(diferencas.values()),
        "maior": max(diferencas, key=diferencas.get) if any(diferencas.values()) else "",
    }


@cache
def congelado():
    """Importa os quatro valores reais gravados, tratados como decimais exatos."""
    cols = ("icms_restituido_real2023", "capex_real2023", "faturamento_real2023", "emprego")
    with ORIGINAL.open(encoding="utf-8") as f:
        return {
            (r["subsetor"], int(r["ano"])): tuple(Q(r[c]) for c in cols) for r in csv.DictReader(f)
        }


def reais(edicao, ano, zero=0, duplicar=False):
    if edicao == HISTORICO and zero == 1:
        return {n: linha for (n, y), linha in congelado().items() if y == ano}
    p, tx = precos()[ano]
    if duplicar and ano == 2025:
        tx = Q("5.5856")  # Sensibilidade à repetição da cotação de 23 de abril.
    return {
        n: (i * p if i else zero, k * tx * p, f * p, l)
        for n, (i, k, f, l) in painel(edicao, ano).items()
    }


def referencia(edicao, ini, fim, zero=0, duplicar=False, excluir=None):
    return {
        f"{ano}/{n}": linha
        for ano in range(ini, fim + 1)
        for n, linha in reais(edicao, ano, zero, duplicar).items()
        if n != excluir
    }


def trajetoria(edicao, ini, fim, zero=0, duplicar=False, excluir=None, registrar=None):
    """CRS global fixa no recorte. O intervalo muda também o conjunto de referência."""
    ref = referencia(edicao, ini, fim, zero, duplicar, excluir)
    r = {}
    for ano in range(ini, fim + 1):
        atual = {n: v for n, v in reais(edicao, ano, zero, duplicar).items() if n != excluir}
        for n in atual:
            chave = f"{ano}/{n}"
            if registrar is not None:
                v = registrar.guardar(edicao, ano, "vrs", atual, n)
                c = registrar.guardar(edicao, ano, "crs", atual, n)
                g = registrar.guardar(edicao, ano, "global", ref, chave)
            else:
                v = resolver(atual, n, True).theta
                c = resolver(atual, n, False).theta
                g = resolver(ref, chave, False).theta
            if not 0 < g <= c <= v <= 1:
                raise ArithmeticError("Fronteiras não encaixadas.")
            r[n, ano] = {"vrs": v, "crs": c, "escala": c / v, "global_crs": g, "pratica": g / c}
    return r


def transicoes(escores):
    r = {}
    for n in sorted({s for s, _ in escores}):
        anos = sorted(ano for setor, ano in escores if setor == n)
        for t, t1 in pairwise(anos):
            if t1 != t + 1:
                raise ValueError(f"Lacuna em {n}, {t}–{t1}.")
            a, b = escores[n, t], escores[n, t1]
            x = {
                k: b[c] / a[c]
                for k, c in zip(
                    ("PEC", "SC", "EC", "BPC", "M"),
                    ("vrs", "escala", "crs", "pratica", "global_crs"),
                )
            }
            if x["PEC"] * x["SC"] != x["EC"] or x["EC"] * x["BPC"] != x["M"]:
                raise ArithmeticError(f"Identidade inválida para {n} em {t}.")
            r[n, t] = x
    return r


def resumo(pares):
    """Aproximações decimais apenas na média geométrica, com peso igual por setor."""
    grupos = defaultdict(list)
    for (n, t), linha in pares.items():
        grupos[n].append(linha)
    return {
        k: geometric_mean(geometric_mean(r[k] for r in g) for g in grupos.values())
        for k in next(iter(pares.values()))
    }
