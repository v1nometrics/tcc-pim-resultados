"""Influência de trajetórias inteiras na comparação de 2021–23 com 2023–25."""

from itertools import combinations
from math import log, prod, sqrt

from .analise import referencia
from .cadernos import RECENTE, anos, edicoes
from .certificado import resolver

DUPLA = ("Brinquedos", "Couros e Similares")
PONTAS = (2021, 2023, 2025)


def dividir(ref):
    """As quatro transições telescopam. Todos os anos definem a fronteira global."""
    nomes = {k.split("/", 1)[1] for k in ref if "/" in k}
    if not nomes or set(ref) != {f"{a}/{n}" for n in nomes for a in range(2021, 2026)}:
        raise ValueError("É necessário um painel balanceado de 2021 a 2025.")
    return {k: resolver(ref, k, False) for k in ref if int(k[:4]) in PONTAS}


def _razoes(escores):
    a, b, c = escores
    return b / a, c / b


def comparar(ref, fora=()):
    return _comparar(ref, dividir(ref), fora)


def cenarios_dupla(ref):
    """Calcula os três recortes uma vez para cada definição do segundo produto."""
    provas = dividir(ref)
    todos, _ = _comparar(ref, provas, ())
    fixa, nova = _comparar(ref, provas, DUPLA)
    for caso, valores in (("todos", todos), ("media", fixa), ("ambas", nova)):
        linha = resumir(valores)
        for campo in ("antes", "depois"):
            linha[campo] = format(linha[campo], ".12f")
        yield {"cenario": caso, **linha}


def _comparar(ref, provas, fora):
    nomes = {k.split("/", 1)[1] for k in ref}
    if len(set(fora)) != len(fora) or not set(fora) < nomes:
        raise ValueError("Informe trajetórias únicas e preserve ao menos uma.")
    menor = {k: v for k, v in ref.items() if k.split("/", 1)[1] not in fora}

    def novo(k):
        # O limite dual vale em qualquer subconjunto. Se a projeção ainda está
        # disponível, ela atinge o limite. Caso contrário, resolver novamente.
        p = provas[k]
        if all(par in menor for par in p.pesos):
            return p.theta
        return resolver(menor, k, False).theta

    fixa, nova = {}, {}
    for n in sorted(nomes - set(fora)):
        chaves = [f"{a}/{n}" for a in PONTAS]
        fixa[n] = _razoes(provas[k].theta for k in chaves)
        nova[n] = _razoes(novo(k) for k in chaves)
    return fixa, nova


def resumir(dados):
    """Duas transições por período e subsetor. Comparações com frações exatas."""
    if not dados:
        raise ValueError("Não há trajetórias para agregar.")
    a, b = zip(*dados.values(), strict=True)
    p, q = prod(a), prod(b)
    expoente = 1 / (2 * len(a))
    return {
        "n": len(a),
        "antes": float(p) ** expoente,
        "depois": float(q) ** expoente,
        "sinal": int(q > p) - int(q < p),
        "crescem_antes": sum(x > 1 for x in a),
        "crescem_depois": sum(x > 1 for x in b),
        "maior": sum(y > x for x, y in dados.values()),
        "igual": sum(y == x for x, y in dados.values()),
        "menor": sum(y < x for x, y in dados.values()),
    }


def _setores(base):
    for nome, (a, b) in base.items():
        yield {
            "subsetor": nome,
            "antes": sqrt(a),
            "depois": sqrt(b),
            "razao": sqrt(b / a),
            "sinal": int(b > a) - int(b < a),
            "contribuicao_log": 100 * log(b / a) / (2 * len(base)),
        }


def _retiradas(ref, provas, base):
    for n in (1, 2):
        for fora in combinations(sorted(base), n):
            linha = {"primeiro": fora[0], "segundo": fora[1] if n == 2 else ""}
            for prefixo, dados in zip(("fixa", "nova"), _comparar(ref, provas, fora), strict=True):
                linha.update({f"{prefixo}_{k}": v for k, v in resumir(dados).items()})
            yield linha


def experimentar():
    setores, retiradas, tabela = [], [], []
    for e in edicoes():
        if not {2021, 2025} <= set(anos(e)):
            continue
        for modelo in ("base", "um_real", "sem_icms"):
            ref = referencia(e, 2021, 2025, zero=int(modelo == "um_real"))
            if modelo == "sem_icms":
                ref = {k: (0, *v[1:]) for k, v in ref.items()}
            provas = dividir(ref)
            base, _ = _comparar(ref, provas, ())
            media, ambas = _comparar(ref, provas, DUPLA)
            for caso, dados in (("nenhuma", base), ("media", media), ("ambas", ambas)):
                tabela.append(dict(edicao=e, modelo=modelo, exclusao=caso, **resumir(dados)))
            if (e, modelo) == (RECENTE, "base"):
                setores = list(_setores(base))
                retiradas = list(_retiradas(ref, provas, base))
    return setores, retiradas, tabela
