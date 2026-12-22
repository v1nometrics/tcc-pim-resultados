"""Conferências contra as páginas 13, 27, 98 e 102–107 da SUFRAMA."""

import unittest
from fractions import Fraction as Q
from pathlib import Path
from tempfile import TemporaryDirectory

from pos_artigo.cadernos import (
    CADERNOS,
    anos,
    edicoes,
    ler,
    painel,
    precos,
    validar_original,
    validar_pdf,
)


class Cadernos(unittest.TestCase):
    def test_campos_no_painel_e_informatica_sem_duplicacao(self):
        antigo = painel("2023-12", 2023)
        novo = painel("2026-10", 2023)
        self.assertEqual(len(antigo), 23)
        self.assertEqual(antigo["Eletroeletrônico"], (5778928402, 3066184857, 75019123089, 41052))
        self.assertEqual(antigo["Diversos"], (503932, 331864, 568982619, 107))
        self.assertEqual(novo["Diversos"], (13080142, 12022620, 438501035, 452))
        self.assertEqual(antigo["Madeireiro"][0], 0)
        self.assertNotIn("Couros e Similares", painel("2023-12", 2018))
        self.assertEqual(validar_original(), 137 * 4)

    def test_url_repetida_ou_ano_parcial_nao_viram_observacao(self):
        self.assertEqual(len(edicoes()), 33)
        self.assertNotIn("2026-04", edicoes())
        self.assertNotIn("2026-09", edicoes())
        self.assertEqual(
            painel("2025-06", 2023)["Couros e Similares"], (2362335, 3149842, 28249407, 73)
        )
        with self.assertRaises(ValueError):
            painel("2026-10", 2026)

    def test_so_anos_fechados_comparaveis(self):
        self.assertEqual(list(anos("2024-01")), list(range(2019, 2024)))
        self.assertEqual(list(anos("2025-06")), list(range(2020, 2025)))
        self.assertEqual(list(anos("2025-12")), list(range(2020, 2026)))
        self.assertEqual(sum(len(anos(e)) for e in edicoes()), 168)
        self.assertEqual(len(ler()), 168)
        with self.assertRaises(ValueError):
            painel("2025-11", 2025)

    def test_nao_aceita_pdf_substituido(self):
        with self.assertRaises(ValueError):
            validar_pdf("2024-10", b"%PDF-1.6 modificado")

    def test_dados_ausentes_duplicados_ou_fora_de_ordem(self):
        linhas = CADERNOS.read_text().splitlines()
        with TemporaryDirectory() as tmp:
            arq = Path(tmp) / "teste.csv"
            for caso in (
                linhas[:-1],
                [*linhas, linhas[1]],
                [linhas[0].replace("icms_brl", "outra"), *linhas[1:]],
            ):
                arq.write_text("\n".join(caso) + "\n")
                with self.assertRaises(ValueError):
                    ler(arq)

    def test_mesma_linha_mesmo_total_mas_outra_distribuicao(self):
        a, b = [painel(k, 2023) for k in ("2024-10", "2024-11")]
        self.assertEqual(a["Couros e Similares"], b["Couros e Similares"])
        self.assertEqual(sum(r[0] for r in a.values()), sum(r[0] for r in b.values()))
        self.assertEqual(b["Diversos"][0] - a["Diversos"][0], 12576210)
        self.assertEqual(b["Mecânico"][0] - a["Mecânico"][0], -12576210)

    def test_precos_anuais_e_media_das_cotacoes(self):
        p = precos()
        self.assertEqual(p[2023], (1, Q("4.9950")))
        self.assertEqual(p[2025][1], Q("5.5852"))
        self.assertGreater(p[2018][0], 1)
        self.assertLess(p[2025][0], 1)


class Transcricao(unittest.TestCase):
    def test_campos_selecionados_em_cada_tabela(self):
        from pos_artigo.extrair import valores

        self.assertEqual(valores("1.000 3.000 4.000", "I", 4), 3000)
        self.assertEqual(valores("1 0,00 2 0,00 3 0,01 4 0,02 1.234 2,42 9 2,05", "F", 4), 1234)
        self.assertIsNone(valores("- 1 2 3 4 5", "L", 0))
        for t in ["1.000 3.000", "1.000 3.00 4.000", "1.000 3.000 7.000"]:
            with self.assertRaises(ValueError):
                valores(t, "I", 0)

    def test_um_dia_tem_peso_unico_e_conflito_exige_revisao(self):
        from pos_artigo.extrair import diarias

        a = {
            "dataHoraCotacao": "2025-04-23 13:06:30.416",
            "cotacaoCompra": 5.6874,
            "cotacaoVenda": 5.688,
        }
        b = dict(a, dataHoraCotacao="2025-04-23 13:06:30.443")
        self.assertEqual(list(diarias([a, b])), [["2025-04-23", "5.6874", "5.6880"]])
        with self.assertRaises(ValueError):
            list(diarias([a, dict(b, cotacaoVenda=5.6881)]))
