"""Limites em uma nova edição sem resolver o novo programa linear.

Apenas para uma linha intacta em DEA VRS, com o mesmo universo e orientação
a produtos. As duas edições usam as mesmas unidades. Nenhuma previsão.
"""

from fractions import Fraction as Q

from .analise import mistura
from .cadernos import painel
from .certificado import Painel, Prova, _validar, verificar
from .confronto import passagens


def delimitar(antigo: Painel, novo: Painel, alvo: str, prova: Prova) -> tuple[Q, Q]:
    """Limites inferior e superior do novo θ. Não recebe o escore novo."""
    verificar(antigo, alvo, True, prova)
    _validar(novo, alvo)
    if antigo.keys() != novo.keys() or antigo[alvo] != novo[alvo]:
        raise ValueError("A cobertura e a linha avaliada precisam permanecer iguais.")
    i, k, f, l = novo[alvo]
    a, b, c, d, _ = prova.precos
    # Intercepto livre mínimo que torna os quatro preços antigos viáveis.
    u = max(c * fj + d * lj - a * ij - b * kj for ij, kj, fj, lj in novo.values())
    superior_phi = a * i + b * k + u
    # A própria unidade continua viável. Se couber, a mistura antiga pode
    # entregar uma expansão maior em ambas as dimensões.
    ip, kp, fp, lp = mistura(novo, prova.pesos)
    inferior_phi = Q(1)
    if ip <= i and kp <= k:
        inferior_phi = max(inferior_phi, min(Q(fp, f), Q(lp, l)))
    if superior_phi < inferior_phi:
        raise ArithmeticError("Limites primal e dual invertidos.")
    return Q(1, superior_phi), Q(1, inferior_phi)


def situacao(anterior, minimo, maximo):
    """Classificar em frações. Uma diferença de exatamente um ponto não excede a meta."""
    if not (0 < minimo <= maximo <= 1 and 0 < anterior <= 1):
        raise ValueError("Intervalo ou escore fora do domínio.")
    margem = Q(1, 100)
    if minimo == maximo == anterior:
        return "invariante"
    if minimo > anterior + margem:
        return "alta"
    if maximo < anterior - margem:
        return "queda"
    if minimo >= anterior - margem and maximo <= anterior + margem:
        return "dispensada"
    return "aberta"


def intervalos(provas):
    for e, f, ano in passagens():
        a, b = painel(e, ano), painel(f, ano)
        for n in a:
            if a[n] != b[n]:
                continue
            p = provas[e, ano, "vrs", n]
            minimo, maximo = delimitar(a, b, n, p)
            estado = situacao(p.theta, minimo, maximo)
            # O novo ótimo só entra após a classificação, para auditar a cobertura.
            novo = provas[f, ano, "vrs", n].theta
            if not minimo <= novo <= maximo:
                raise ArithmeticError(f"Falha de cobertura em {e}/{f}/{ano}/{n}.")
            yield {
                "ano": ano,
                "antes": e,
                "depois": f,
                "subsetor": n,
                "tabela_revista": int(a != b),
                "vrs_antes": p.theta,
                "minimo": minimo,
                "maximo": maximo,
                "situacao": estado,
                "vrs_depois": novo,
                "acima_1pp": int(abs(novo - p.theta) > Q(1, 100)),
            }


def sensibilidade(linhas):
    """[total, variação acima do corte descartada, acima do corte na reestimação]."""
    for r in linhas:
        if not r["minimo"] <= r["vrs_depois"] <= r["maximo"]:
            raise ValueError("Novo escore fora do intervalo.")
    amostras = {
        "todas": linhas,
        "revistas": [r for r in linhas if r["tabela_revista"]],
        "2023": [r for r in linhas if r["ano"] == 2023],
    }
    tabelas = {}
    for amostra, lista in amostras.items():
        tab = {}
        for pp in ["0", "0.1", "0.5", "1", "2", "5", "10"]:
            margem = Q(pp) / 100
            descartadas = sum(
                r["minimo"] >= r["vrs_antes"] - margem and r["maximo"] <= r["vrs_antes"] + margem
                for r in lista
            )
            superam = sum(abs(r["vrs_antes"] - r["vrs_depois"]) > margem for r in lista)
            tab[pp] = [len(lista), descartadas, superam]
        tabelas[amostra] = tab
    return tabelas
