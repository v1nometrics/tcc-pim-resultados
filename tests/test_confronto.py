"""Especificação retrospectiva definida em pos_artigo/protocolo.md."""

from fractions import Fraction as Q
from unittest import TestCase

from pos_artigo.confronto import classificar, contagem, passagens


class Confronto(TestCase):
    def test_anos_fechados_comuns_sem_interpolar_pdfs(self):
        pares = list(passagens())
        self.assertEqual(len(set(pares)), 160)
        self.assertEqual(len(pares), 160)
        self.assertEqual(sum(y == 2025 for _, _, y in pares), 8)
        self.assertEqual(sum(y == 2023 for _, _, y in pares), 32)
        self.assertIn(("2026-03", "2026-05", 2024), pares)
        self.assertNotIn(("2025-11", "2025-12", 2025), pares)
        self.assertNotIn(("2023-12", "2024-01", 2018), pares)

    def test_mais_de_um_bloco_mantem_um_so_episodio_e_conta_apenas_estaveis(self):
        a = {n: (10, 20, 30, 40) for n in "ABCDEFG"}
        b = {n: (10 + k, 20, 30, 40) for n, k in zip("ABCDEFG", (-1, 1, -2, 2, 0, 0, 0))}
        b["G"] = 10, 20, 30, 39
        base = {"E": (Q(1), Q(99, 100)), "F": (Q(1), Q(98999, 100000))}
        registro, grupos, casos = classificar(a, b, base)
        self.assertEqual(registro["blocos"], 2)
        self.assertEqual(registro["iguais"], 2)
        self.assertEqual(registro["acima_1pp"], 1)
        self.assertEqual([x["subsetor"] for x in casos], ["F"])
        self.assertEqual(len(grupos), 2)
        self.assertEqual(registro["estrito"], 1)
        self.assertEqual(
            contagem([registro], "sinal", 1), {"linhas": 2, "casos": 1, "cortes": 1, "afetados": 1}
        )
        with self.assertRaises(ValueError):
            classificar(a, b, {"E": (Q(1), Q(1))})

    def test_sem_estaveis_e_sem_compensacao_nao_constituem_contraexemplos(self):
        a = {n: (10, 20, 30, 40) for n in "AB"}
        b = {"A": (9, 21, 30, 40), "B": (11, 20, 30, 40)}
        r, g, casos = classificar(a, b, {})
        self.assertEqual((r["sinal"], r["estrito"], r["icms"]), (1, 0, 1))
        self.assertEqual(contagem([r], "sinal", 1)["cortes"], 0)
        self.assertIsNone(g[0]["maximo_agrupado"])
        self.assertFalse(casos)
        b["B"] = a["B"]
        r, g, _ = classificar(a, b, {"B": (Q(1), Q(1))})
        self.assertEqual((r["sinal"], r["estrito"], r["icms"]), (0, 0, 1))
        self.assertFalse(g)
        self.assertEqual(contagem([r], "sinal", 0)["cortes"], 1)
