"""Confronta os 32 arranjos oferecidos ao leitor com o cálculo anual."""

import csv
import json
import unittest
from itertools import product

from pos_artigo.exportar import SITE
from pos_artigo.ocupacao import opcoes
from pos_artigo.ocupacao.emprego import BASE


class Opcoes(unittest.TestCase):
    def setUp(self):
        with (BASE / "trocas.csv").open(encoding="utf-8") as f:
            self.tabela = list(csv.DictReader(f))

    def test_painel_tem_todas_as_regras_e_sinais_publicados(self):
        valores = opcoes(self.tabela)
        self.assertEqual(len(valores), 32)
        self.assertEqual(valores, json.loads((SITE / "revisoes.json").read_text())["emprego"])
        for regra in product("AR", repeat=5):
            a, b, maior, i, j, k, l = valores["".join(regra)]
            self.assertEqual(b < a, regra[::2] == ("R", "A", "R"))
            self.assertAlmostEqual(i * j, a * a, places=10)
            self.assertAlmostEqual(k * l, b * b, places=10)
            self.assertTrue(0 <= maior <= 23)
        self.assertEqual(valores["RRARR"][:3], [1.090978895162, 1.060207391805, 7])
        self.assertEqual(valores["AAAAA"][:3], [1.032614848307, 1.104524016077, 11])
        self.assertEqual(valores["RRRRR"][:3], [1.0444058773, 1.10748504398, 8])
        self.assertEqual(valores["RRARR"][:3], valores["RAAAR"][:3])
        self.assertNotEqual(valores["RRARR"][3:], valores["RAAAR"][3:])

    def test_falha_se_a_mesma_regra_aparece_duas_vezes_ou_se_o_indice_for_invalido(self):
        with self.assertRaises(ValueError):
            opcoes(self.tabela[:-3])
        with self.assertRaises(ValueError):
            opcoes(self.tabela + [self.tabela[0]])
        for item in (
            {"antes": "nan"},
            {"depois": "-1"},
            {"maior": "24"},
            {"m2022": "0.0001"},
            {"m2024": "nan"},
            {"n": "21"},
            {"sinal": "-1"},
            {"regra": "XRARR"},
        ):
            with self.assertRaises(ValueError):
                opcoes([self.tabela[0] | item, *self.tabela[1:]])
