from fractions import Fraction as Q
from unittest import TestCase

from pos_artigo.ocupacao.emprego import ANO
from pos_artigo.ocupacao.trocas import combinacoes, confronto, juntar, taxas


class Trocas(TestCase):
    def test_quatro_taxas_conservam_as_medias_dos_bienios(self):
        serie = {f"{a}/K": Q(k, 8) for a, k in zip(ANO, [1, 2, 4, 1, 4], strict=True)}
        r = taxas(serie, ["K"])
        self.assertEqual([float(r[f"m{a}"]) for a in ANO[1:]], [2, 2, 0.25, 4])
        self.assertEqual((float(r["antes"]), float(r["depois"])), (2, 1))
        serie["2022/K"] = Q(1, 2)
        q = taxas(serie, ["K"])
        self.assertEqual(q["antes"], r["antes"])
        self.assertNotEqual(q["m2022"], r["m2022"])

    def test_igualdade_exata_dos_escores_e_nao_da_media_arredondada(self):
        hi = {"2021/K": Q(1, 2), "2023/K": Q(1), "2025/K": Q(1, 3)}
        lo = hi | {"2023/K": Q(1) - Q(1, 10**18)}
        self.assertEqual(confronto(hi, hi), (3, 3))
        self.assertEqual(confronto(lo, hi), (3, 2))
        with self.assertRaises(ValueError):
            confronto(hi, lo)
        with self.assertRaises(ValueError):
            confronto(lo, {})

    def test_arranjos(self):
        lista = list(combinacoes())
        self.assertEqual(len(lista), 32)
        self.assertEqual(len(dict(lista)), 32)
        self.assertEqual(sum(m == 1 for k, m in lista), 8)
        self.assertEqual(sum(m == 0 for k, m in lista), 2)
        self.assertIn(("AARRR", 1), lista)
        self.assertIn(("ARARA", 4), lista)

    def test_uma_regra_por_ano_sem_mudar_outros_campos(self):
        e = {f"{a}/{n}": (1, 2, 3, 7) for a in ANO for n in ("K", "L")}
        l = {k: (1, 2, 3, 9) for k in e}
        p = juntar(e, l, "RRAAR")
        self.assertEqual(p["2022/L"], (1, 2, 3, 7))
        self.assertEqual(p["2023/K"], (1, 2, 3, 9))
        self.assertEqual(p["2024/L"], (1, 2, 3, 9))
        for s in ("RRAAX", "RA", "ARARRR"):
            with self.assertRaises(ValueError):
                juntar(e, l, s)
        with self.assertRaises(ValueError):
            juntar(e, l | {"2022/K": (1, 2, 4, 9)}, "RRAAR")
