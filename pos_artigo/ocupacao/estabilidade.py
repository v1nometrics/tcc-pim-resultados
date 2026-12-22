"""Reforço dos limites por trajetória e por uma célula da referência."""

from fractions import Fraction as Q
from math import prod

from pos_artigo.cadernos import RECENTE
from pos_artigo.certificado import resolver
from pos_artigo.ritmo import PONTAS

from .limites import cenarios, interpolar, modelos, multiplicador, pct


def dividir_celula(e, l, k, a, b):
    """Recorta uma só observação, preservando a liberdade das demais."""
    if a >= b:
        raise ValueError("É necessário um intervalo crescente.")
    x, y = {k: e[k]}, {k: l[k]}
    return e | interpolar(x, y, a), l | interpolar(x, y, b)


def cota(e, l, nomes, sentido, a=0, b=1):
    """Limita (B/A)^(2n). Só o alvo de cada programa fica restrito a [a,b]."""
    if sentido not in ("inferior", "superior") or a >= b:
        raise ValueError("Verifique o lado da cota e o intervalo.")
    bordas = interpolar(e, l, a), interpolar(e, l, b)
    theta = {}
    for nome in nomes:
        for ano in PONTAS:
            k = f"{ano}/{nome}"
            # Para o maior produto queremos os maiores θ nas pontas e
            # o menor em 2023. Os demais registros vão ao extremo oposto.
            alto = (sentido == "superior") != (ano == 2023)
            ref = e if alto else l
            theta[k] = resolver(ref | {k: bordas[int(alto)][k]}, k, False).theta
    return multiplicador(theta, nomes)


def reunir(blocos, sentido):
    """Cada fator pode atingir seu pior limite em um intervalo diferente."""
    if sentido not in ("inferior", "superior") or not blocos or not all(blocos.values()):
        raise ValueError("Faltam limites por intervalo.")
    extremo = min if sentido == "inferior" else max
    return prod(extremo(valores) for valores in blocos.values())


def verificar_estabilidade(obs):
    dados = modelos(obs, RECENTE)
    linhas, resumos = [], []
    for (caso, nomes, e), (caso_l, nomes_l, l) in zip(
        cenarios(dados["restrita"]), cenarios(dados["ampla"]), strict=True
    ):
        if (caso, nomes) != (caso_l, nomes_l):
            raise ValueError("Painéis incompatíveis.")
        sentido = "inferior" if caso == "todos" else "superior"
        partes = 8 if caso == "media" else 2
        # Quando retiramos a dupla também da referência, dividimos apenas
        # o intervalo do Naval de 2025 e fazemos o produto de todos em cada caixa.
        livre = caso == "ambas"
        chaves = ["2025/Naval"] if livre else nomes
        blocos = {k: [] for k in chaves}
        for k in chaves:
            for j in range(partes):
                a, b = Q(j, partes), Q(j + 1, partes)
                if livre:
                    x, y = dividir_celula(e, l, k, a, b)
                    r = cota(x, y, nomes, sentido)
                else:
                    r = cota(e, l, [k], sentido, a, b)
                blocos[k].append(r)
                linhas.append(
                    {
                        "cenario": caso,
                        "chave": k,
                        "t_inicial": a,
                        "t_final": b,
                        "lado": sentido,
                        "fator": r,
                    }
                )
        m = reunir(blocos, sentido)
        provado = m > 1 if sentido == "inferior" else m < 1
        resumos.append(
            {
                "cenario": caso,
                "n": len(nomes),
                "pesos": "livres" if livre else "por_trajetoria",
                "partes": partes,
                "lado": sentido,
                "limite_pct": pct(m, len(nomes)),
                "produto_exato": m,
                "conclusao": ("acelera" if m > 1 else "desacelera") if provado else "inconclusivo",
            }
        )
    return {"fatores.csv": linhas, "estabilidade.csv": resumos}
