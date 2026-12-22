"""Verificações independentes da DEA orientada a produtos."""

import unittest
from dataclasses import replace
from fractions import Fraction as Q

from pos_artigo.certificado import Prova, resolver, verificar


class FronteiraExata(unittest.TestCase):
    def setUp(self):
        self.base = {"A": (0, 1, 1, 1), "B": (1, 3, 2, 2)}

    def test_retornos_zero_e_unidades(self):
        # A tem o maior produto por K e pode triplicar sob CRS.
        for fatores in [(1,) * 4, (10**12, Q(1, 10**8), 111, 121)]:
            dados = {k: tuple(x*y for x, y in zip(v, fatores))
                     for k, v in self.base.items()}
            self.assertEqual(resolver(dados, "B", False).theta, Q(2, 3))
            self.assertEqual(resolver(dados, "B", True).theta, 1)
            self.assertEqual(resolver(dados, "A", False).theta, 1)
            self.assertEqual(resolver(dados, "A", True).theta, 1)

    def test_duplicata_e_restricao_fiscal(self):
        dados = {"A": (0, 1, 1, 1), "B": (1, 1, 5, 5), "C": (1, 1, 5, 5)}
        for vrs in (True, False):
            for alvo in dados:
                self.assertEqual(resolver(dados, alvo, vrs).theta, 1)
            livre = {n: (0, *r[1:]) for n, r in dados.items()}
            self.assertEqual(resolver(livre, "A", vrs).theta, Q(1, 5))

    def test_uma_combinacao_vence_os_pares_isolados(self):
        dados = {"A": (1, 1, 3, 1), "B": (1, 1, 1, 3), "C": (1, 1, 1, 1)}
        for vrs in (False, True):
            p = resolver(dados, "C", vrs)
            self.assertEqual(p.pesos, {"A": Q(1, 2), "B": Q(1, 2)})
            self.assertEqual(p.theta, Q(1, 2))

    def test_brinq_2023_tem_uma_contraprova_mesmo_sem_diversos(self):
        dados = {"Têxtil": (4207662, 1114737, 319680651, 270),
                 "Naval": (2824529, 18139100, 475884941, 1190),
                 "Brinquedos": (64344759, 8057621, 336461276, 554)}
        p = resolver(dados, "Brinquedos", True)
        self.assertLess(p.theta, Q(89, 100))

    def test_um_ponto_viavel_sozinho_nao_prova_otimalidade(self):
        p = Prova(Q(3, 2), {"A": Q(3)}, (0, Q(1, 2), Q(1, 2), 0, 0))
        verificar(self.base, "B", False, p)
        for defeito in [
            replace(p, pesos={"A": Q(4)}),
            replace(p, pesos={"A": Q(2)}),
            replace(p, pesos={"B": Q(-1), "A": Q(5)}),
            replace(p, precos=(0, Q(1, 2), Q(1, 2), 0, 1)),
            replace(p, precos=(0, Q(1, 2), 1, 0, 0)),
            replace(p, precos=(0, 1, Q(1, 2), 0, 0)),
            # Autoavaliação viável com preço que viola a desigualdade de A.
            Prova(Q(1), {"B": 1}, (1, 0, Q(1, 2), 0, 0)),
        ]:
            with self.assertRaises(ValueError):
                verificar(self.base, "B", False, defeito)
        with self.assertRaises(ValueError):
            verificar(self.base, "B", True, p)

    def test_falha_fechada_para_entrada_invalida(self):
        for linha in [(-1, 1, 1, 1), (0, 0, 1, 1), (1, 1, 0, 1),
                      (0, 1, 2), (0, 1.1, 1, 1)]:
            with self.assertRaises(ValueError):
                resolver({"A": linha}, "A", False)
        with self.assertRaises(ValueError):
            resolver(self.base, "Z", True)
