"""Verificação independente da Tabela 4 com o painel do repositório."""

import contextlib
import importlib
import importlib.util
import io
import json
import tempfile
import unittest
from pathlib import Path

HAS_SCIENCE = all(importlib.util.find_spec(m) for m in ("numpy", "pandas", "scipy"))
if HAS_SCIENCE:
    import numpy as np
    import pandas as pd

    global_index = importlib.import_module("scripts.12_malmquist_global")


@unittest.skipUnless(
    HAS_SCIENCE, "Requer as dependências científicas de requirements.txt"
)
class ReproducaoGlobal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.out = Path(tmp.name) / "global"
        with contextlib.redirect_stdout(io.StringIO()):
            global_index.reproduce(global_index.DATA, cls.out)
        cls.pairs = pd.read_csv(cls.out / "malmquist_global.csv")
        cls.table = pd.read_csv(cls.out / "tabela_4.csv", index_col=0)

    def test_artigo_tabela_4(self):
        # Transcrição do artigo de 2026, Tabela 4. A rotina de estimação
        # não lê estes números nem as tabelas publicadas no painel.
        expected = {
            "2018–2019": [0.967, 0.995, 0.962, 1.198, 1.153],
            "2019–2020": [0.973, 0.876, 0.852, 1.022, 0.870],
            "2020–2021": [1.013, 1.041, 1.054, 1.028, 1.084],
            "2021–2022": [1.067, 0.667, 0.711, 1.384, 0.985],
            "2022–2023": [0.983, 0.868, 0.854, 1.215, 1.037],
            "Grupo 1": [1.000, 0.918, 0.918, 1.013, 0.930],
            "Grupo 2": [0.994, 0.919, 0.913, 1.134, 1.035],
            "Grupo 3": [1.005, 0.775, 0.778, 1.261, 0.981],
            "Total": [0.997, 0.879, 0.876, 1.160, 1.016],
        }
        self.assertEqual(list(self.table.columns), ["PEC", "SC", "EC", "BPC", "M"])
        self.assertEqual(list(self.table.index), list(expected))
        for label, row in expected.items():
            with self.subTest(linha=label):
                self.assertEqual(self.table.loc[label].round(3).tolist(), row)

    def test_transicoes_e_identidades(self):
        p = self.pairs
        self.assertEqual(len(p), 114)
        self.assertFalse(p.duplicated(["subsetor", "t"]).any())
        self.assertEqual(p.groupby("t").size().tolist(), [22, 23, 23, 23, 23])
        self.assertTrue((p.t1 == p.t + 1).all())
        np.testing.assert_allclose(p.M, p.EC * p.BPC, rtol=1e-12)
        np.testing.assert_allclose(p.EC, p.PEC * p.SC, rtol=1e-12)
        # Pela circularidade, o produto temporal é a razão entre os
        # escores globais da última e da primeira observação do subsetor.
        scores = pd.read_csv(self.out / "escores_globais.csv").sort_values("ano")
        by_sector = scores.groupby("subsetor").theta_global
        self.assertEqual(len(scores), 137)
        self.assertEqual(by_sector.ngroups, 23)
        np.testing.assert_allclose(
            p.groupby("subsetor").M.prod(),
            by_sector.last() / by_sector.first(),
            rtol=1e-12,
        )

    def test_reestimacao_da_escala(self):
        scores = pd.read_csv(self.out / "escores_globais.csv")
        sector = scores[scores.subsetor == "Eletroeletrônico"].set_index("ano")
        scale = sector.theta_crs / sector.theta_vrs
        self.assertEqual(scale.count(), 6)
        self.assertAlmostEqual(scale[2020], 0.176, places=3)
        self.assertAlmostEqual(scale.mean(), 0.145, places=3)

    def test_decomposicao_no_site(self):
        path = Path(__file__).resolve().parents[1] / "docs" / "pesquisa.json"
        series = json.loads(path.read_text(encoding="utf-8"))["globalIndex"]
        self.assertEqual(
            [r["p"] for r in series],
            [
                "2018–19",
                "2019–20",
                "2020–21",
                "2021–22",
                "2022–23",
                "Brinquedos",
                "Diversificado",
                "Capital intensivo",
                "total",
            ],
        )
        self.assertEqual(
            [[r[k.lower()] for k in self.table.columns] for r in series],
            self.table.round(3).values.tolist(),
        )

    def test_csv_publicado(self):
        path = Path(__file__).resolve().parents[1] / "docs" / "malmquist-global.csv"
        pd.testing.assert_frame_equal(
            pd.read_csv(path), self.pairs, rtol=1e-6, atol=1e-7
        )

    def test_peso_igual_por_subsetor(self):
        # Com 4 pares para Couros e 5 para os demais, a média simples
        # dos logaritmos dos 114 pares não implementa a nota da Tabela 4.
        from statistics import geometric_mean

        per_sector = [
            geometric_mean(group.M) for _, group in self.pairs.groupby("subsetor")
        ]
        self.assertAlmostEqual(
            self.table.loc["Total", "M"], geometric_mean(per_sector), places=12
        )
        self.assertNotAlmostEqual(
            self.table.loc["Total", "M"], geometric_mean(self.pairs.M), places=3
        )

    def test_variantes_e_preservacao(self):
        for name in ("tabela_4_phi1", "tabela_4_milhares"):
            variant = pd.read_csv(self.out / (name + ".csv"), index_col=0)
            self.assertAlmostEqual(variant.loc["Total", "M"], 1.016, places=3)
        with self.assertRaises(FileExistsError):
            global_index.reproduce(global_index.DATA, self.out)

    def test_rejeita_lacuna_nao_prevista(self):
        with tempfile.TemporaryDirectory() as tmp:
            file = "painel_com_cluster.csv"
            panel = pd.read_csv(global_index.DATA / file)
            panel.iloc[1:].to_csv(Path(tmp) / file, index=False)
            with self.assertRaisesRegex(ValueError, "Cobertura"):
                global_index.load_panel(Path(tmp))
