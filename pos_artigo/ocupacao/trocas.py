"""Teste adicional de junção de medidas de emprego ano a ano."""

from itertools import pairwise, product
from math import prod

from pos_artigo.cadernos import RECENTE
from pos_artigo.certificado import resolver
from pos_artigo.ritmo import PONTAS, resumir

from .emprego import ANO
from .limites import cenarios, interpolar, modelos


def combinacoes():
    for seq in product("AR", repeat=len(ANO)):
        yield "".join(seq), sum(x != y for x, y in pairwise(seq))


def juntar(e, l, seq):
    if len(seq) != len(ANO) or set(seq) - set("AR"):
        raise ValueError("Uma medida por ano, ampla (A) ou restrita (R).")
    interpolar(e, l, 0)
    medidas = dict(zip(ANO, seq, strict=True))
    return {k: (l if medidas[int(k[:4])] == "A" else e)[k] for k in e}


def taxas(escores, nomes):
    por_ano = {
        b: {n: escores[f"{b}/{n}"] / escores[f"{a}/{n}"] for n in nomes} for a, b in pairwise(ANO)
    }
    medias = resumir(
        {
            n: (por_ano[2022][n] * por_ano[2023][n], por_ano[2024][n] * por_ano[2025][n])
            for n in nomes
        }
    )
    for campo in ("antes", "depois"):
        medias[campo] = format(medias[campo], ".12f")
    for ano, valores in por_ano.items():
        medias[f"m{ano}"] = format(float(prod(valores.values())) ** (1 / len(nomes)), ".12f")
    return medias


def confronto(ampla, restrita):
    # Ampliar uma referência nunca aumenta θ de um alvo inalterado.
    if (
        not ampla
        or ampla.keys() != restrita.keys()
        or any(v > restrita[k] for k, v in ampla.items())
    ):
        raise ValueError("Limites de θ incompatíveis.")
    return len(ampla), sum(v == restrita[k] for k, v in ampla.items())


def calcular(obs):
    dados = modelos(obs, RECENTE)
    linhas, provas = [], []
    extremos = {}
    for chave, contagem in combinacoes():
        ref = juntar(dados["restrita"], dados["ampla"], chave)
        por_painel = {}
        for caso, nomes, painel in cenarios(ref):
            # A retirada só da média mantém o painel e todos os escores.
            if caso != "media":
                escores = {k: resolver(painel, k, False).theta for k in painel}
                por_painel[caso] = escores
                if chave[1] == chave[3]:
                    extremos[caso, chave[::2], chave[1]] = {
                        k: v for k, v in escores.items() if int(k[:4]) in PONTAS
                    }
            base = por_painel["todos" if caso == "media" else caso]
            linhas.append(
                {"regra": chave, "trocas": contagem, "cenario": caso, **taxas(base, nomes)}
            )
    for caso, letras in product(("todos", "ambas"), product("AR", repeat=3)):
        regra = "".join(letras)
        total, iguais = confronto(extremos[caso, regra, "A"], extremos[caso, regra, "R"])
        provas.append(
            {"cenario": caso, "regra_21_23_25": regra, "escores": total, "iguais": iguais}
        )
    return {"trocas.csv": linhas, "intermediarios.csv": provas}
