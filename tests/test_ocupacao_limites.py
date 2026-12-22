import unittest
from fractions import Fraction as Q
from itertools import product

from pos_artigo.certificado import resolver
from pos_artigo.ocupacao.limites import (
    caixa,
    classificar,
    conferir_leitura,
    interpolar,
    intervalo,
    multiplicador,
    particionar,
)


class Limites(unittest.TestCase):
    def setUp(self):
        self.x = {"a": (1, 1, 1, 1), "b": (1, 1, 4, 2), "c": (0, 1, 2, 1)}
        self.y = {"a": (1, 1, 1, 3), "b": (1, 1, 4, 5), "c": (0, 1, 2, 4)}

    def test_painel_e_inconsistencias(self):
        d = conferir_leitura()
        self.assertEqual(len(d), 1035)
        self.assertEqual(d["2026-10", "2024/Brinquedos"], (49, 48, 90200))
        self.assertEqual(d["2026-10", "2023/Couros e Similares"], (73, 73, 117900))

    def test_mesma_regra(self):
        meio = interpolar(self.x, self.y, Q(1, 2))
        self.assertEqual(meio["b"][3], Q(7, 2))
        self.assertEqual(meio["c"][:3], self.y["c"][:3])
        for x, y, t in [
            (self.x, self.y, 0.5),
            (self.x, self.y, -1),
            (self.x, self.y, 2),
            (self.y, self.x, 1),
            (self.x, self.y | {"c": (1, 1, 2, 4)}, 1),
            (self.x, {"a": self.y["a"]}, 1),
        ]:
            with self.assertRaises(ValueError):
                interpolar(x, y, t)

    def test_caixa_atinge_extremos_individuais_inclusive_com_alvo_na_fronteira(self):
        pontos = {i: [] for i in self.x}
        for v in product([0, Q(1, 2), 1], repeat=3):
            m = {i: interpolar(self.x, self.y, t)[i] for i, t in zip(self.x, v)}
            for i in self.x:
                pontos[i].append(resolver(m, i, False).theta)
        limites = caixa(self.x, self.y, list(self.x))
        self.assertEqual(limites, {i: (min(s), max(s)) for i, s in pontos.items()})
        self.assertEqual(limites["a"], (Q(1, 4), Q(1)))
        self.assertEqual(limites["c"], (1, 1))

    def test_produto_com_sinais_do_denominador(self):
        m = {"2021/z": (Q(1, 4), Q(1, 2)), "2023/z": (Q(1, 2), 1), "2025/z": (1, 1)}
        self.assertEqual(intervalo(m, ["z"]), (Q(1, 4), 2))
        self.assertEqual(multiplicador({k: v[0] for k, v in m.items()}, ["z"]), 1)
        self.assertEqual(classificar(Q(1), 2), 0)
        self.assertEqual(classificar(1, 1), 0)
        self.assertEqual(classificar(Q(2, 3), Q(3, 4)), -1)
        self.assertEqual(classificar(Q(7, 6), 2), 1)

    def test_bissecao_nao_confunde_amostra_com_prova(self):
        # O limite no intervalo inteiro é [1/2, 5/2], só se torna
        # estritamente positivo nas partes de comprimento inferior a 1/2.
        def limites(a, b):
            return Q(3, 2) - (b - a), Q(3, 2) + (b - a)

        def avaliar(t):
            return Q(3, 2)

        estado, folhas, contra = particionar(limites, avaliar, 1, 2)
        self.assertEqual((estado, len(folhas), contra), ("provado", 4, None))
        self.assertEqual(sum(b - a for a, b, *_ in folhas), 1)
        self.assertEqual(particionar(limites, avaliar, 1, 1)[0], "inconclusivo")
        estado, folhas, contra = particionar(limites, lambda t: Q(3, 4) if not t else Q(3, 2), 1, 3)
        self.assertEqual(estado, "contraexemplo")
        self.assertEqual(contra[0], 0)

    def test_tres_produtos_separados_da_hipotese_de_peso(self):
        from pos_artigo.cadernos import RECENTE, SETORES
        from pos_artigo.ocupacao.limites import cenarios, modelos, resumos

        obs = conferir_leitura()
        dados = modelos(obs, RECENTE)
        assert set(dados) == {"ampla", "restrita", "massa"}
        for ref in dados.values():
            self.assertEqual(len(ref), 115)
            for k, v in ref.items():
                self.assertEqual(v[:3], dados["ampla"][k][:3])
        self.assertEqual(dados["massa"]["2023/Brinquedos"][3], 1302200)
        self.assertEqual(dados["restrita"]["2023/Brinquedos"][3], 466)
        self.assertEqual(dados["ampla"]["2023/Brinquedos"][3], 554)
        for id, nomes, ref in cenarios(dados["ampla"]):
            self.assertEqual(len(nomes), 23 if id == "todos" else 21)
            self.assertEqual(len(ref), 105 if id == "ambas" else 115)
            self.assertTrue(set(nomes).issubset(SETORES))
        r = resumos(obs, [RECENTE])
        self.assertEqual(len(r), 9)
        self.assertEqual([x["n"] for x in r], [23, 21, 21] * 3)
        self.assertAlmostEqual(float(r[0]["antes"]), 1.032614848307, places=11)
        self.assertAlmostEqual(float(r[1]["depois"]), 1.029428712012, places=11)
        self.assertAlmostEqual(float(r[2]["depois"]), 1.013798699384, places=11)
