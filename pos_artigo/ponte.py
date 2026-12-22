"""Revisões no painel balanceado de 2019 a 2023, com os mesmos 92 pares.

Sob a mesma fronteira global em todos os anos, M**92 é um produto de
23 razões entre os extremos. Os anos intermediários estão no referencial.
O sinal é decidido pelo produto racional, antes da raiz e dos logaritmos.
"""

from collections import defaultdict
from decimal import Decimal, localcontext
from fractions import Fraction as Q
from itertools import product
from math import log, prod

from .analise import DIV, referencia
from .cadernos import HISTORICO, SETORES
from .certificado import Prova, resolver, verificar

INICIO, FIM = 2019, 2023
EDICOES = HISTORICO, "2024-12"
N = len(SETORES) * (FIM - INICIO)


def produto(pares):
    return prod(fim / inicio for inicio, fim in pares)


def indice(pares):
    p = produto(pares)
    with localcontext() as ctx:
        ctx.prec = 40
        razao = Decimal(p.numerator) / Decimal(p.denominator)
        return float(razao ** (Decimal(1) / N))


def grade(a, b):
    """Bit 0: resto do painel. Bits 1 a 5: Diversos, de 2019 a 2023."""
    div = [f"{ano}/{DIV}" for ano in range(INICIO, FIM + 1)]
    if a.keys() != b.keys() or set(a) != {
        f"{ano}/{n}" for n in SETORES for ano in range(INICIO, FIM + 1)
    }:
        raise ValueError("É necessário o mesmo painel balanceado de 2019 a 2023.")
    for bits in product("01", repeat=6):
        base = [a, b][int(bits[0])].copy()
        for k, bit in zip(div, bits[1:], strict=True):
            base[k] = [a, b][int(bit)][k]
        yield "".join(bits), base


class Certificados:
    """Uma solução que continua viável e satisfaz o dual pode ser reusada.

    Cada uso passa por nova conferência contra TODAS as linhas do cenário.
    No modo de leitura somente se testam as provas indicadas, sem otimização.
    """

    def __init__(self, selo):
        self.leitura = selo is not None
        self.provas = []
        self.por_alvo = defaultdict(list)
        self.usos = {}
        self.pendentes = {}
        if self.leitura:
            self.pendentes = selo["usos"].copy()
            for phi, pesos, precos in selo["provas"]:
                self.provas.append(
                    Prova(Q(phi), {k: Q(x) for k, x in pesos.items()}, tuple(map(Q, precos)))
                )

    def _escolher(self, ref, alvo):
        chave = alvo, ref[alvo]
        for j in reversed(self.por_alvo[chave]):
            try:
                verificar(ref, alvo, False, self.provas[j])
            except ValueError:
                continue
            return j
        j = len(self.provas)
        self.provas.append(resolver(ref, alvo, False))
        self.por_alvo[chave].append(j)
        return j

    def calcular(self, rotulo, ref, prefixo=""):
        if rotulo in self.usos:
            raise ValueError("Cenário duplicado.")
        usos = self.pendentes.pop(rotulo, [])
        if self.leitura and len(usos) != 2 * len(SETORES):
            raise ValueError(f"{rotulo}: faltam provas da janela comum.")
        chaves = []
        pontas = []
        for n in SETORES:
            dupla = []
            for t in (INICIO, FIM):
                k = f"{prefixo}{t}/{n}"
                if self.leitura:
                    j = usos[len(chaves)]
                    if type(j) is not int or not 0 <= j < len(self.provas):
                        raise ValueError("Índice de prova inválido.")
                    verificar(ref, k, False, self.provas[j])
                else:
                    j = self._escolher(ref, k)
                dupla.append(self.provas[j].theta)
                chaves.append(j)
            pontas.append(tuple(dupla))
        self.usos[rotulo] = chaves
        return pontas

    def serializar(self):
        usados = {j for js in self.usos.values() for j in js}
        if self.pendentes or usados != set(range(len(self.provas))):
            raise ValueError("Certificado ou cenário sem correspondência.")
        return {
            "provas": [
                [str(p.phi), {n: str(v) for n, v in p.pesos.items()}, list(map(str, p.precos))]
                for p in self.provas
            ],
            "usos": self.usos,
        }


def comparar(selo=None):
    a, b = [referencia(ed, INICIO, FIM) for ed in EDICOES]
    cert = Certificados(selo)
    cenarios = []
    originais = []
    for chave, ref in grade(a, b):
        pares = cert.calcular(chave, ref)
        p = produto(pares)
        cenarios.append(
            dict(
                cenario=chave,
                outros=EDICOES[int(chave[0])],
                **{f"diversos_{t}": EDICOES[int(bit)] for t, bit in enumerate(chave[1:], INICIO)},
                M=indice(pares),
                sinal=(p > 1) - (p < 1),
            )
        )
        if chave in ("000000", "111111"):
            originais.append(pares)
    trocas = []
    for n in SETORES:
        linha = {"subsetor": n}
        for nome, x, y in [("atualizar", a, b), ("repor", b, a)]:
            ref = {k: y[k] if k.split("/", 1)[1] == n else x[k] for k in x}
            linha[nome] = indice(cert.calcular(f"{nome}/{n}", ref))
        trocas.append(linha)

    # Reunir as duas edições garante viabilidade, inclusive com ICMS zero.
    comum = {f"{ed}/{k}": v for ed, base in zip(EDICOES, (a, b)) for k, v in base.items()}
    unidas = [cert.calcular(f"comum/{e}", comum, f"{e}/") for e in EDICOES]
    ponte = []
    for n, x, y, xa, ya in zip(SETORES, *originais, *unidas, strict=True):
        total = 100 * log(produto([y]) / produto([x])) / N
        dados = 100 * log(produto([ya]) / produto([xa])) / N
        ponte.append(
            {
                "subsetor": n,
                "antigo_inicio": x[0],
                "antigo_fim": x[1],
                "novo_inicio": y[0],
                "novo_fim": y[1],
                "comum_antigo_inicio": xa[0],
                "comum_antigo_fim": xa[1],
                "comum_novo_inicio": ya[0],
                "comum_novo_fim": ya[1],
                "dados_log": dados,
                "referencia_log": total - dados,
                "total_log": total,
            }
        )
    medidas = []
    for e, ref, original, unida in zip(EDICOES, (a, b), originais, unidas, strict=True):
        livre = {k: (0, *v[1:]) for k, v in ref.items()}
        sem = cert.calcular(f"sem_icms/{e}", livre)
        medidas.append(
            {
                "edicao": e,
                "propria": indice(original),
                "conjunta": indice(unida),
                "sem_icms": indice(sem),
            }
        )
    return {
        "cenarios": cenarios,
        "troca_setor": trocas,
        "ponte": ponte,
        "referenciais": medidas,
    }, cert.serializar()
