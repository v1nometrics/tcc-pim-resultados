"""Todas as 32 transições e os controles de agregação."""

from itertools import pairwise
from unittest import TestCase

from pos_artigo.blocos import diagnostico, grupos
from pos_artigo.cadernos import edicoes, painel


class Agregacao(TestCase):
    def test_so_blocos_minimos_sem_escolher_pelo_escore(self):
        a = {n: (10, 20, 30, 40) for n in "ABCDE"}
        b = {n: (10 + k, 20, 35, 40) for n, k in zip("ABCDE", (-1, 1, -2, 2, 0))}
        self.assertEqual(list(grupos(a, b)), [("A", "B"), ("C", "D")])
        b["A"] = (9, 21, 30, 40)
        self.assertEqual(list(grupos(a, b, 0)), [("C", "D")])
        b["A"] = (9, 21, 30, 41)
        self.assertEqual(list(grupos(a, b)), [("C", "D")])

    def test_episodios_da_base_com_e_sem_arredondamento(self):
        for tol, esperado in (
            (0, ["2024-11", "2025-08"]),
            (1, ["2024-11", "2025-08", "2025-12", "2026-06"]),
        ):
            self.assertEqual(
                [
                    f
                    for e, f in pairwise(edicoes())
                    for _ in grupos(painel(e, 2023), painel(f, 2023), tol)
                ],
                esperado,
            )

    def test_efeito_nas_linhas_que_nao_mudaram(self):
        linhas, detalhe, alternativas = diagnostico()
        self.assertEqual(len(linhas), 32)
        self.assertEqual(sum(r["iguais"] for r in linhas), 591)
        self.assertEqual(sum(r["acima_1pp"] for r in linhas), 6)
        marcadas = [r for r in linhas if r["bloco"]]
        self.assertEqual(len(marcadas), 4)
        self.assertEqual(sum(r["iguais"] for r in marcadas), 77)
        self.assertEqual(sum(r["acima_1pp"] for r in marcadas), 5)
        self.assertEqual(sum(r["agrupado_acima_1pp"] for r in marcadas), 0)
        self.assertEqual(len(detalhe), 77)
        self.assertEqual(len(alternativas), 21 + 1 + 1 + 4)
        self.assertEqual(sum(r["selecionado"] for r in alternativas), 4)
        self.assertAlmostEqual(max(r["agrupado_max"] for r in marcadas), 0.00037064158, places=9)
        self.assertTrue(all(r["agrupado_max"] is None for r in linhas if not r["bloco"]))
