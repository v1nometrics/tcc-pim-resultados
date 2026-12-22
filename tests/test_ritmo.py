"""Mesmo referencial para os dois biênios. Os anos intermediários também contam."""

import unittest
from fractions import Fraction as Q
from itertools import combinations
from math import log, prod, sqrt

from pos_artigo.analise import referencia, trajetoria, transicoes
from pos_artigo.cadernos import RECENTE, SETORES
from pos_artigo.certificado import resolver
from pos_artigo.ritmo import DUPLA, comparar, dividir, experimentar, resumir


def pequeno():
    # O único ano eficiente de C em K é o de 2022.
    return {
        f"{ano}/{nome}": (0, 1, n, n)
        for nome, valores in {
            "A": (1, 2, 4, 5, 6),
            "B": (2, 2, 2, 2, 3),
            "C": (2, 10, 4, 2, 1),
            "D": (3, 5, 5, 4, 4),
        }.items()
        for ano, n in enumerate(valores, 2021)
    }


class Ritmo(unittest.TestCase):
    def test_compara_produto_exato_antes_de_extrair_raizes(self):
        dados = {"A": (Q(1, 2), Q(1)), "B": (Q(1), Q(1, 2)), "C": (Q(1), Q(1))}
        r = resumir(dados)
        self.assertAlmostEqual(r["antes"], (1 / 2) ** (1 / 6))
        self.assertEqual(r["depois"], r["antes"])
        self.assertEqual([r[k] for k in ("maior", "igual", "menor", "sinal")], [1, 1, 1, 0])
        self.assertEqual(resumir({"x": (Q(1), 1 + Q(1, 10**40))})["sinal"], 1)
        with self.assertRaises(ValueError):
            resumir({})

    def test_trajetorias_incompletas_e_retiradas_invalidas(self):
        ref = pequeno()
        del ref["2024/A"]
        with self.assertRaises(ValueError):
            comparar(ref)
        for fora in (("x",), ("B", "B"), ("A", "B", "C", "D")):
            with self.assertRaises(ValueError):
                comparar(pequeno(), fora)

    def test_reotimizacao_confere_com_duas_fronteiras_diretas(self):
        ref = pequeno()
        for n in (0, 1, 2):
            for fora in combinations("ABCD", n):
                fixa, nova = comparar(ref, fora)
                self.assertEqual(set(fixa), set("ABCD") - set(fora))
                self.assertEqual(set(nova), set(fixa))
                reduzida = {k: v for k, v in ref.items() if k.split("/")[1] not in fora}
                for painel, resultado in [(ref, fixa), (reduzida, nova)]:
                    for nome, (antes, depois) in resultado.items():
                        serie = [
                            resolver(painel, f"{a}/{nome}", False).theta for a in range(2021, 2026)
                        ]
                        self.assertEqual(
                            (antes, depois), (serie[2] / serie[0], serie[4] / serie[2])
                        )
        self.assertEqual(dividir(pequeno())["2021/A"].theta, Q(1, 10))

    def test_pares_entre_anos_consecutivos_confirmam_as_pontas(self):
        ref = referencia(RECENTE, 2021, 2025)
        fixa, nova = comparar(ref)
        self.assertEqual(fixa, nova)
        self.assertEqual(set(fixa), set(SETORES))
        pares = transicoes(trajetoria(RECENTE, 2021, 2025))
        for nome, (antes, depois) in fixa.items():
            linha = [pares[nome, t]["M"] for t in range(2021, 2025)]
            self.assertEqual(len(linha), 4)
            self.assertAlmostEqual(float(antes), float(prod(linha[:2])))
            self.assertAlmostEqual(float(depois), float(prod(linha[2:])))
        r = resumir(fixa)
        self.assertAlmostEqual(sqrt(r["antes"] * r["depois"]), 1.067964, places=6)

    def test_matriz_de_retiradas_e_edicoes(self):
        setores, retiradas, edicoes = experimentar()
        self.assertEqual(len(setores), 23)
        self.assertEqual(len(retiradas), 23 + 253)
        self.assertEqual(len(edicoes), 9 * 3 * 3)
        self.assertEqual(
            len({(r["edicao"], r["modelo"], r["exclusao"]) for r in edicoes}),
            len(edicoes),
        )
        self.assertEqual(
            {(r["primeiro"], r["segundo"]) for r in retiradas},
            {*((s, "") for s in SETORES), *combinations(sorted(SETORES), 2)},
        )
        # Outra via: o sinal da soma das contribuições de quem fica.
        parcelas = {r["subsetor"]: r["contribuicao_log"] for r in setores}
        for r in retiradas:
            ficam = set(parcelas) - {r["primeiro"], r["segundo"]}
            soma = sum(parcelas[n] for n in sorted(ficam))
            self.assertAlmostEqual(
                soma, 100 * log(r["fixa_depois"] / r["fixa_antes"]) * len(ficam) / 23
            )
            self.assertEqual(r["fixa_sinal"], 1 if soma > 0 else -1)
        self.assertEqual(sum(r["sinal"] > 0 for r in setores), 11)
        self.assertEqual(sum(r["nova_sinal"] < 0 for r in retiradas), 5)
        self.assertEqual(sum(r["fixa_sinal"] < 0 for r in retiradas), 1)
        self.assertTrue(
            all(r["nova_sinal"] > 0 and r["fixa_sinal"] > 0 for r in retiradas if not r["segundo"])
        )
        for modelo, esperado in [
            ("base", [9, 0, 5]),
            ("um_real", [9, 5, 5]),
            ("sem_icms", [9, 0, 0]),
        ]:
            sinais = [
                sum(r["sinal"] > 0 for r in edicoes if r["modelo"] == modelo and r["exclusao"] == e)
                for e in ("nenhuma", "media", "ambas")
            ]
            self.assertEqual(sinais, esperado)
        duplo = next(r for r in retiradas if (r["primeiro"], r["segundo"]) == DUPLA)
        for exc, prefixo in [("media", "fixa"), ("ambas", "nova")]:
            base = next(
                r
                for r in edicoes
                if (r["edicao"], r["modelo"], r["exclusao"]) == (RECENTE, "base", exc)
            )
            self.assertEqual(base["n"], 21)
            for k in ("antes", "depois", "sinal"):
                self.assertEqual(duplo[f"{prefixo}_{k}"], base[k])
