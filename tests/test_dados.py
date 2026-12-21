import tempfile
import unittest
from pathlib import Path
from scripts.publicar import build, index


class Dados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = build()

    def test_ano_base(self):
        rows = [r for r in self.rows if r["ano"] == 2023]
        self.assertEqual(sum(r["emprego"] for r in rows), 112555)
        self.assertAlmostEqual(
            sum(r["faturamento"] for r in rows) / 1e9, 173.47, places=2
        )
        self.assertAlmostEqual(sum(r["icms"] for r in rows) / 1e9, 13.24, places=2)

    def test_grupos_estaveis(self):
        groups = {}
        for row in self.rows:
            self.assertEqual(
                groups.setdefault(row["subsetor"], row["grupo"]), row["grupo"]
            )
        self.assertEqual(
            sorted(list(groups.values()).count(i) for i in set(groups.values())),
            [1, 6, 16],
        )

    def test_chave_duplicada(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "dados.csv"
            path.write_text("subsetor,ano\nNaval,2023\nNaval,2023\n")
            with self.assertRaisesRegex(ValueError, "repetida"):
                index(path)

    def test_cobertura(self):
        self.assertEqual(len(self.rows), 137)
        self.assertFalse(
            any(
                r["ano"] == 2018 and r["subsetor"] == "Couros e Similares"
                for r in self.rows
            )
        )
        self.assertEqual(sum(r["malmquist"] is not None for r in self.rows), 91)
        self.assertAlmostEqual(
            sum(r["dea"] for r in self.rows) / 137, 0.82080165, places=7
        )
