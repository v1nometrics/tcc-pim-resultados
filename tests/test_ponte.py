"""Troca de edições para uma janela constante, com provas nos extremos."""

import unittest
from copy import deepcopy
from fractions import Fraction as Q
from unittest.mock import patch

from pos_artigo.analise import DIV, referencia
from pos_artigo.cadernos import HISTORICO, SETORES
from pos_artigo.ponte import comparar, grade, produto


class RevisaoGlobal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tabelas, cls.selo = comparar()

    def test_sinal_antes_de_arredondar(self):
        pares = [(Q(1), Q(10**36 - 1, 10**36)), (Q(2, 3), Q(2, 3))]
        self.assertLess(produto(pares), 1)
        self.assertEqual(float(produto(pares)), 1.0)

    def test_janela_fixa_e_ordem_das_linhas(self):
        a = referencia(HISTORICO, 2019, 2023)
        b = referencia("2024-12", 2019, 2023)
        opcoes = dict(grade(a, b))
        self.assertEqual(len(opcoes), 64)
        self.assertEqual(opcoes["000000"], a)
        self.assertEqual(opcoes["111111"], b)
        self.assertEqual(
            {k for k in a if opcoes["000011"][k] != a[k]}, {"2022/Diversos", "2023/Diversos"}
        )
        for tab in opcoes.values():
            self.assertEqual(len(tab), 115)
        del b["2019/Naval"]
        with self.assertRaises(ValueError):
            dict(grade(a, b))

    def test_duas_linhas_e_demais_combinacoes(self):
        cenarios = self.tabelas["cenarios"]
        d = {r["cenario"]: r for r in cenarios}
        self.assertEqual(len(cenarios), 64)
        for k, valor in [
            ("000000", 0.9906544222),
            ("111111", 1.0194480185),
            ("000011", 1.0201317931),
            ("111100", 0.9902353885),
            ("111110", 0.9898178723),
        ]:
            self.assertAlmostEqual(d[k]["M"], valor, places=9)
        self.assertEqual(
            [
                sum(r["sinal"] > 0 for k, r in d.items() if k.endswith(s))
                for s in ["00", "01", "10", "11"]
            ],
            [0, 4, 0, 16],
        )

    def test_unico_bloco_e_ponte_comum(self):
        trocas = self.tabelas["troca_setor"]
        self.assertEqual({r["subsetor"] for r in trocas}, set(SETORES))
        self.assertEqual(
            [r["subsetor"] for r in trocas if r["atualizar"] > 1 or r["repor"] < 1], [DIV]
        )
        r = self.tabelas["ponte"]
        self.assertEqual(len(r), 23)
        self.assertAlmostEqual(sum(x["dados_log"] for x in r), -1.2394, places=4)
        self.assertAlmostEqual(sum(x["referencia_log"] for x in r), 4.1045, places=4)
        for x in r:
            self.assertAlmostEqual(x["dados_log"] + x["referencia_log"], x["total_log"], places=12)

    def test_verifica_sem_solver_e_falha_se_trocar_limite(self):
        with patch("pos_artigo.ponte.resolver", side_effect=AssertionError):
            self.assertEqual(comparar(self.selo)[0], self.tabelas)
            ruim = deepcopy(self.selo)
            ruim["provas"][0][0] = "1/2"
            with self.assertRaises(ValueError):
                comparar(ruim)
            falta = deepcopy(self.selo)
            falta["usos"].pop("000011")
            with self.assertRaises(ValueError):
                comparar(falta)
