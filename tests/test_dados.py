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

    def test_anexo_b(self):
        # Médias transcritas do anexo B do artigo de 2026. A base histórica
        # omite um escore CRS, sem descartar o VRS do mesmo ano.
        from statistics import mean

        expected = {
            "Brinquedos": (1, 1.000, 0.348, 0.348, 1.000),
            "Eletroeletrônico": (2, 1.000, 0.138, 0.138, 1.000),
            "Madeireiro": (2, 1.000, 1.000, 1.000, 1.000),
            "Diversos": (2, 1.000, 1.000, 1.000, 1.000),
            "Têxtil": (2, 1.000, 0.959, 0.959, 1.000),
            "Mecânico": (2, 0.997, 0.205, 0.206, 0.997),
            "Bebidas": (2, 0.983, 0.322, 0.324, 0.990),
            "Metalúrgico": (2, 0.961, 0.169, 0.176, 0.969),
            "Relojoeiro": (2, 0.961, 0.258, 0.270, 0.985),
            "Papel e Papelão": (2, 0.944, 0.261, 0.271, 0.994),
            "Naval": (2, 0.911, 0.647, 0.672, 0.955),
            "Mobiliário": (2, 0.830, 0.593, 0.704, 1.000),
            "Beneficiamento de Borracha": (2, 0.828, 0.392, 0.450, 0.987),
            "Produtos Alimentícios": (2, 0.769, 0.224, 0.294, 0.960),
            "Editorial e Gráfico": (2, 0.708, 0.390, 0.551, 1.000),
            "Vestuário e Calçados": (2, 0.513, 0.411, 0.850, 1.000),
            "Couros e Similares": (2, 0.454, 0.338, 0.743, 1.000),
            "Duas Rodas": (3, 1.000, 0.187, 0.187, 1.000),
            "Isqueiros, Canetas e Barbeadores": (3, 0.962, 0.102, 0.106, 0.962),
            "Termoplástico": (3, 0.726, 0.090, 0.123, 0.967),
            "Químico": (3, 0.547, 0.078, 0.141, 0.664),
            "Ótico": (3, 0.383, 0.092, 0.236, 0.383),
            "Mineral Não Metálico": (3, 0.341, 0.125, 0.399, 0.341),
        }
        self.assertEqual(set(expected), {r["subsetor"] for r in self.rows})
        for name, (group, *values) in expected.items():
            sector = [r for r in self.rows if r["subsetor"] == name]
            self.assertEqual({r["grupo"] + 1 for r in sector}, {group})
            for key, value in zip(("dea", "crs", "escala", "tgr"), values):
                with self.subTest(subsetor=name, medida=key):
                    self.assertAlmostEqual(
                        mean(r[key] for r in sector if r[key] is not None),
                        value,
                        places=3,
                    )

    def test_escala_e_diagnostico_anual(self):
        rows = [r for r in self.rows if r["ano"] == 2023]
        bottom = sorted(rows, key=lambda r: r["dea"])[:3]
        self.assertEqual(
            [(r["subsetor"], round(r["dea"], 3), round(r["interna"], 3)) for r in bottom],
            [
                ("Couros e Similares", 0.224, 0.224),
                ("Ótico", 0.371, 1.000),
                ("Químico", 0.479, 0.556),
            ],
        )
        self.assertEqual(
            [(r["subsetor"], r["ano"]) for r in self.rows if r["icms"] > r["faturamento"]],
            [("Beneficiamento de Borracha", 2018), ("Brinquedos", 2021), ("Brinquedos", 2022)],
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
