"""DEA radial a produtos em aritmética exata, para quatro colunas I, K, F, L.

A verificação de um certificado não depende do algoritmo usado para encontrá-lo.
A igualdade de valores primal e dual prova o ótimo por dualidade fraca.
"""

from dataclasses import dataclass
from fractions import Fraction as Q
from math import gcd, lcm

Numero = int | Q
Linha = tuple[Numero, Numero, Numero, Numero]
Painel = dict[str, Linha]


@dataclass(frozen=True)
class Prova:
    phi: Q
    pesos: dict[str, Q]
    # Preços dos insumos e produtos, seguidos do intercepto livre em VRS.
    precos: tuple[Q, Q, Q, Q, Q]

    @property
    def theta(self) -> Q:
        return Q(1, self.phi)


def _validar(dados: Painel, alvo: str) -> None:
    if alvo not in dados:
        raise ValueError(f"{alvo} fora do conjunto de referência.")
    for nome, linha in dados.items():
        if (
            len(linha) != 4
            or any(type(x) not in (int, Q) for x in linha)
            or linha[0] < 0
            or min(linha[1:]) <= 0
        ):
            raise ValueError(f"{nome}: informe I ≥ 0 e K, F, L > 0 exatos.")


def verificar(dados: Painel, alvo: str, vrs: bool, prova: Prova) -> None:
    """Confere as condições do problema em unidades originais, sem tolerância."""
    _validar(dados, alvo)
    phi, pesos = prova.phi, prova.pesos
    if len(prova.precos) != 5 or any(
        type(x) not in (int, Q) for x in (phi, *pesos.values(), *prova.precos)
    ):
        raise ValueError("O certificado precisa de números exatos.")
    if phi < 1 or not pesos or pesos.keys() - dados.keys() or min(pesos.values()) < 0:
        raise ValueError("Expansão ou referência inválida.")
    if vrs and sum(pesos.values()) != 1:
        raise ValueError("A mistura VRS deve somar 1.")
    i, k, f, l = dados[alvo]
    proj = [sum(w * dados[n][j] for n, w in pesos.items()) for j in range(4)]
    if proj[0] > i or proj[1] > k or proj[2] < phi * f or proj[3] < phi * l:
        raise ValueError("A projeção excede insumos ou não atinge os dois produtos.")

    a, b, c, d, livre = prova.precos
    if min(a, b, c, d) < 0 or (not vrs and livre != 0) or c * f + d * l != 1:
        raise ValueError("Sinal, intercepto ou normalização dual inválidos.")
    for nome, (ij, kj, fj, lj) in dados.items():
        if a * ij + b * kj + livre < c * fj + d * lj:
            raise ValueError(f"A desigualdade dual falhou para {nome}.")
    if a * i + b * k + livre != phi:
        raise ValueError("O limite superior não coincide com a solução viável.")


def _eliminar(linha, pivo, j):
    """Elimina a coluna j preservando o sinal da desigualdade e inteiros."""
    if not linha[j]:
        return linha
    a, b = pivo[j], linha[j]  # O pivô é sempre positivo.
    nova = [a * x - b * y for x, y in zip(linha, pivo)]
    div = gcd(*nova)
    return [x // div for x in nova] if div > 1 else nova


def _simplex(linhas, base):
    """Simplex primal com regra de Bland, inclusive para empates de razão."""
    objetivo = len(linhas) - 1
    while True:
        j = next((h for h, x in enumerate(linhas[objetivo][:-2]) if x < 0), None)
        if j is None:
            return
        razoes = [(Q(r[-1], r[j]), base[i], i) for i, r in enumerate(linhas[:-1]) if r[j] > 0]
        if not razoes:
            raise ArithmeticError("Problema ilimitado apesar de K positivo.")
        i = min(razoes)[2]
        base[i] = j
        for h in range(len(linhas)):
            if h != i:
                linhas[h] = _eliminar(linhas[h], linhas[i], j)


def resolver(dados: Painel, alvo: str, vrs: bool) -> Prova:
    """Max φ sujeito a Xλ ≤ x, Yλ ≥ φy, λ ≥ 0 e, em VRS, Σλ = 1."""
    _validar(dados, alvo)
    nomes = list(dados)
    n = len(nomes)
    alvo_j = 1 + nomes.index(alvo)
    # Colunas [φ, λ_1 ... λ_n, quatro folgas, z, lado direito].
    base = list(range(n + 1, n + 5))
    linhas, fatores = [], []
    for h, coluna in enumerate(zip(*dados.values())):
        m = lcm(*(x.denominator for x in coluna))
        fatores.append(m)
        valores = [int(x * m) for x in coluna]
        y = valores[alvo_j - 1]
        linha = [0, *valores] if h < 2 else [y, *(-v for v in valores)]
        linha.extend([int(h == j) for j in range(4)])
        linhas.append(linha + [0, y if h < 2 else 0])

    if vrs:
        # A própria unidade é viável. Entra na base com λ=1, mesmo se I=0.
        soma = [0] + [1] * n + [0] * 5 + [1]
        linhas = [_eliminar(r, soma, alvo_j) for r in linhas] + [soma]
        base.append(alvo_j)
    linhas.append([-1] + [0] * (n + 4) + [1, 0])
    _simplex(linhas, base)

    solucao = {j: Q(r[-1], r[j]) for j, r in zip(base, linhas)}
    pesos = {nomes[j - 1]: w for j, w in solucao.items() if 1 <= j <= n and w}
    z = linhas[-1]
    phi = Q(z[-1], z[-2])
    a, b, c, d = (Q(z[n + 1 + j] * m, z[-2]) for j, m in enumerate(fatores))
    i, k, _, _ = dados[alvo]
    livre = phi - a * i - b * k if vrs else Q(0)
    prova = Prova(phi, pesos, (a, b, c, d, livre))
    verificar(dados, alvo, vrs, prova)
    return prova
