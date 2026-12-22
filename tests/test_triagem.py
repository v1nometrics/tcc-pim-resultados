"""Intervalos VRS deduzidos dos dados novos e de um certificado anterior."""

import unittest
from dataclasses import replace
from fractions import Fraction as Q
from random import Random

from pos_artigo.certificado import resolver
from pos_artigo.triagem import delimitar, sensibilidade, situacao


class Triagem(unittest.TestCase):
    def test_compara_com_um_ponto_exato(self):
        meio = Q(1, 2)
        self.assertEqual(situacao(meio, Q(49, 100), Q(51, 100)), "dispensada")
        self.assertEqual(situacao(meio, Q(1, 8), Q(49, 100)), "aberta")
        self.assertEqual(situacao(meio, Q(1, 8), Q(48, 100)), "queda")
        self.assertEqual(situacao(meio, Q(52, 100), 1), "alta")
        self.assertEqual(situacao(meio, meio, meio), "invariante")
        with self.assertRaises(ValueError):
            situacao(meio, 1, meio)

    def test_prova_antiga_basta_mesmo_com_mudanca_real(self):
        a = {"A": (0, 1, 1, 1), "B": (0, 1, 2, 2)}
        p = resolver(a, "A", True)
        self.assertEqual(p.theta, Q(1, 2))
        for valor in (1, 2, 3):
            b = {**a, "B": (0, 1, valor, valor)}
            self.assertEqual(delimitar(a, b, "A", p), (Q(1, valor), Q(1, valor)))
        with self.assertRaises(ValueError):
            delimitar(a, {"A": a["A"]}, "A", p)
        with self.assertRaises(ValueError):
            delimitar(a, {**a, "A": (1, 1, 1, 1)}, "A", p)
        with self.assertRaises(ValueError):
            delimitar(a, a, "A", replace(p, phi=Q(3)))
        with self.assertRaises(ValueError):
            delimitar(a, {**a, "B": (-1, 1, 2, 2)}, "A", p)

    def test_mistura_deixa_de_caber_e_o_proprio_alvo_e_viavel(self):
        a = {"A": (1, 1, 1, 1), "B": (0, 1, 2, 2)}
        b = {**a, "B": (2, 1, 2, 2)}
        p = resolver(a, "A", True)
        self.assertEqual(delimitar(a, b, "A", p)[1], 1)

    def test_contencao_em_empates_zeros_e_dados_revistos(self):
        rng = Random(2202026)
        for _ in range(125):

            def linha():
                return tuple(rng.randint(k, 6) for k in (0, 1, 1, 1))

            a = {n: linha() for n in "ABCDEF"}
            b = {n: linha() if n != "A" and rng.random() < 0.5 else a[n] for n in a}
            p = resolver(a, "A", True)
            minimo, maximo = delimitar(a, b, "A", p)
            novo = resolver(b, "A", True).theta
            self.assertLessEqual(minimo, novo)
            self.assertLessEqual(novo, maximo)
            self.assertEqual(delimitar(a, a, "A", p), (p.theta, p.theta))
            self.assertEqual(
                delimitar(a, dict(reversed(list(b.items()))), "A", p), (minimo, maximo)
            )

    def test_outros_limiares_sem_confundir_o_intervalo_com_o_resultado(self):
        dados = [
            {
                "ano": 2023,
                "antes": "a",
                "depois": "b",
                "vrs_antes": Q(1, 2),
                "minimo": Q(49, 100),
                "maximo": Q(51, 100),
                "vrs_depois": Q(51, 100),
                "tabela_revista": 1,
            },
            {
                "ano": 2020,
                "antes": "x",
                "depois": "y",
                "vrs_antes": Q(1),
                "minimo": Q(1),
                "maximo": Q(1),
                "vrs_depois": Q(1),
                "tabela_revista": 0,
            },
            {
                "ano": 2021,
                "antes": "x",
                "depois": "y",
                "vrs_antes": Q(1),
                "minimo": Q(1, 4),
                "maximo": Q(1),
                "vrs_depois": Q(1),
                "tabela_revista": 1,
            },
        ]
        tab = sensibilidade(dados)
        self.assertEqual(tab["todas"]["0"], [3, 1, 1])
        self.assertEqual(tab["todas"]["1"], [3, 2, 0])
        self.assertEqual(tab["todas"]["0.5"], [3, 1, 1])
        self.assertEqual(tab["revistas"]["1"], [2, 1, 0])
        self.assertEqual(tab["2023"]["1"], [1, 1, 0])
        dados[0]["vrs_depois"] = Q(3, 4)
        with self.assertRaises(ValueError):
            sensibilidade(dados)
