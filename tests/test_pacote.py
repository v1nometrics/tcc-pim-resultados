"""Pacote offline e os dois estados do painel."""

import json
import unittest
from io import BytesIO
from zipfile import ZipFile

from pos_artigo.exportar import SITE, painel_verificado
from pos_artigo.pacote import arquivar, conferir, fontes_pacote


class Pacote(unittest.TestCase):
    def test_painel_nao_atualiza_entradas_ou_indice_historico(self):
        arquivo = json.loads((SITE / "painel.json").read_text())
        linha = next(r for r in arquivo if r["subsetor"] == "Brinquedos" and r["ano"] == 2023)
        novo = painel_verificado(
            [
                {
                    "subsetor": "Brinquedos",
                    "ano": 2023,
                    "vrs": 0.863,
                    "crs": 0.213,
                    "escala": 0.247,
                    "interno": 1,
                    "tgr": 0.863,
                }
            ],
            [],
            [linha],
        )[0]
        self.assertAlmostEqual(linha["dea"], 1)
        self.assertAlmostEqual(novo["dea"], 0.863)
        for k in ("malmquist", "emprego", "faturamento", "capex", "icms", "grupo"):
            self.assertEqual(novo[k], linha[k])
        with self.assertRaises(ValueError):
            painel_verificado([], [], [linha])

    def test_pacote_sem_anexos_ou_cache(self):
        itens = fontes_pacote()
        self.assertTrue(
            {
                "pos_artigo/certificado.py",
                "data/processed/dea_scores.csv",
                "pos_artigo/dados/ipca.csv",
                "docs/painel.json",
                "tests/test_ponte.py",
                "tests/test_rateio.py",
                "tests/test_colegas.py",
                "tests/test_ritmo.py",
                "tests/test_ocupacao.py",
                "pos_artigo/ocupacao/ocupacao.csv",
                "pos_artigo/ocupacao/trocas.csv",
                "pos_artigo/ocupacao/README.md",
                "pos_artigo/ocupacao/estabilidade.py",
                "pos_artigo/ocupacao/estabilidade.csv",
                "pos_artigo/ocupacao/fatores.csv",
                "pos_artigo/ocupacao/intermediarios.csv",
                "tests/test_ocupacao_estabilidade.py",
                "pos_artigo/ocupacao/limites.py",
                "pos_artigo/ocupacao/__main__.py",
                "pos_artigo/ritmo.md",
                "pos_artigo/resultados/retiradas.csv",
                "pos_artigo/resultados/ritmo.csv",
                "pos_artigo/resultados/ritmo_edicoes.csv",
                "docs/grupos.csv",
                "pos_artigo/resultados/divisoes.csv",
                "data/interim/rateio_federal_descritivo.csv",
                "pos_artigo/resultados/rateio_resumo.csv",
            }
            <= itens.keys()
        )
        self.assertFalse(
            any(
                f.endswith((".pdf", ".docx", ".pyc")) or f.startswith("/") or ".." in f
                for f in itens
            )
        )
        arq = arquivar(itens)
        self.assertEqual(arq, arquivar(dict(reversed(list(itens.items())))))
        conferir(arq, itens)
        self.assertEqual(set(ZipFile(BytesIO(arq)).namelist()), set(itens))
        with self.assertRaises(ValueError):
            conferir(arq, {**itens, "pos_artigo/certificado.py": b""})
