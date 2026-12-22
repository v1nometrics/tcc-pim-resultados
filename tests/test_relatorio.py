"""Saídas legíveis, prova recarregada e agregação sem arredondar os insumos."""

import unittest
from fractions import Fraction as Q

from pos_artigo.analise import COUROS
from pos_artigo.cadernos import HISTORICO, RECENTE
from pos_artigo.relatorio import (
    anuais,
    auditar_provas,
    comparacoes,
    compor,
    controle_perimetro,
    estatistica,
    limites,
    serializar,
    validar_arquivos,
)


class CadernoDeResultados(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.esc, cls.reg = anuais()
        cls.pares = comparacoes(cls.esc)

    def test_painel_nao_confunde_anos_e_edicoes(self):
        self.assertEqual(len(self.esc), 1287)
        self.assertEqual(len(self.pares), 736)
        self.assertEqual(len(self.reg.provas), 2574)
        l = self.esc[HISTORICO, 2023, "Eletroeletrônico"]
        self.assertEqual(l["crs"], Q(4541226976, 109360593233))
        self.assertEqual(l["crs_sem_icms"], l["crs"])
        self.assertLess(
            self.esc[RECENTE, 2023, "Eletroeletrônico"]["crs_sem_icms"],
            self.esc[RECENTE, 2023, "Eletroeletrônico"]["crs"],
        )
        self.assertFalse(self.esc["2024-10", 2023, COUROS]["extremo_insumos"])
        self.assertTrue(self.esc["2024-11", 2023, COUROS]["extremo_insumos"])

    def test_frequencias_sao_de_pares_de_edicoes(self):
        r = estatistica(self.pares, "vrs", True)
        self.assertEqual((r["n"], r["acima_1pp"], r["acima_10pp"]), (591, 6, 2))
        self.assertEqual(estatistica(self.pares, "vrs", False)["acima_1pp"], 21)

    def test_rele_provas_e_recusa_adulteracao(self):
        dados = serializar(self.reg)
        self.assertEqual(auditar_provas(dados, anuais_apenas=True), 2574)
        for ruim in [dados[:-1], [*dados, dados[0]], [{**dados[0], "phi": "4/3"}, *dados[1:]]]:
            with self.assertRaises(ValueError):
                auditar_provas(ruim, anuais_apenas=True)

    def test_simulacao_acessivel_com_pontos_dos_dois_lados(self):
        c = limites()
        por_x = {p["delta"]: p["vrs"] for p in c}
        self.assertAlmostEqual(float(por_x[2110665]), 0.265631291607)
        self.assertEqual(por_x[2110666], 1)
        self.assertEqual(por_x[12576210], 1)

    def test_cobertura_sem_inventar_o_faturamento_de_limpeza(self):
        for e in ["2024-10", "2024-11"]:
            r = controle_perimetro(e)
            self.assertEqual(r["emprego"], Q(350, 3))
            self.assertEqual(r["limite_vrs"], Q(219, 350))
            self.assertGreater(r["piso_faturamento"], 28249407)

    def test_medias_recebem_o_mesmo_peso_por_subsetor(self):
        s = compor(self.esc, HISTORICO)
        self.assertAlmostEqual(s["media_vrs"], 0.81715028148)
        self.assertEqual(
            s["sempre"], ["Diversos", "Duas Rodas", "Eletroeletrônico", "Madeireiro", "Têxtil"]
        )
        self.assertEqual((s["fronteira"], s["insumos"], s["maximo"]), (67, 14, 6))

    def test_arquivo_faltante_ou_alterado_falha_na_checagem(self):
        import tempfile
        from pathlib import Path

        with tempfile.TemporaryDirectory() as nome:
            dest = Path(nome) / "teste.csv"
            with self.assertRaises(ValueError):
                validar_arquivos({dest: b"ok"})
            dest.write_bytes(b"outra")
            with self.assertRaises(ValueError):
                validar_arquivos({dest: b"ok"})
