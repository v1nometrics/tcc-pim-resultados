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
        self.assertEqual(sum(r["dea"] >= 1 - 1e-6 for r in self.rows), 68)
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

    def test_artigo_e_projecoes(self):
        import json
        from statistics import geometric_mean

        source = Path(__file__).resolve().parents[1] / "docs" / "pesquisa.json"
        extra = json.loads(source.read_text(encoding="utf-8"))
        self.assertCountEqual(
            [(n, y) for n, y, _, _ in extra["annual"]],
            [(r["subsetor"], r["ano"]) for r in self.rows],
        )
        self.assertEqual(set(extra["means"]), {r["subsetor"] for r in self.rows})
        series = extra["globalIndex"]
        self.assertEqual(len(series), 9)
        for row in series:
            self.assertAlmostEqual(row["ec"] * row["bpc"], row["m"], delta=0.002)
        self.assertEqual(series[-1]["m"], 1.016)
        by_name = {}
        for r in self.rows:
            if r["malmquist"] is not None:
                by_name.setdefault(r["subsetor"], []).append(r["malmquist"])
        self.assertAlmostEqual(
            geometric_mean(geometric_mean(v) for v in by_name.values()), 0.834, places=3
        )

    def test_detalhes_do_painel(self):
        from statistics import geometric_mean, mean

        series = {(r["subsetor"], r["ano"]): r for r in self.rows}
        self.assertEqual(
            [(n, y) for (n, y), r in series.items() if r["escala"] is None],
            [("Eletroeletrônico", 2020)],
        )
        self.assertAlmostEqual(
            mean(
                r["escala"]
                for r in self.rows
                if r["subsetor"] == "Eletroeletrônico" and r["escala"] is not None
            ),
            0.138,
            places=3,
        )
        self.assertAlmostEqual(
            mean(r["tgr"] for r in self.rows if r["subsetor"].startswith("Isqueiros")),
            0.962,
            places=3,
        )
        self.assertEqual(series["Madeireiro", 2023]["icms"], 0)
        self.assertEqual(series["Madeireiro", 2023]["icms_modelo"], 1)
        global_by_sector = {}
        for (n, y), r in series.items():
            self.assertEqual(r["malmquist_global"] is not None, (n, y - 1) in series)
            if r["malmquist_global"] is not None:
                global_by_sector.setdefault(n, []).append(r["malmquist_global"])
        self.assertAlmostEqual(
            geometric_mean(geometric_mean(v) for v in global_by_sector.values()),
            1.016209,
            places=6,
        )
