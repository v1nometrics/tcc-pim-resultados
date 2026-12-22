"""Saída reproduzível da nota de pesquisa."""

import csv
import json
import unittest
from fractions import Fraction as Q
from io import StringIO

from pos_artigo.analise import Registros, trajetoria, transicoes
from pos_artigo.cadernos import HISTORICO, RECENTE
from pos_artigo.exportar import csv_bytes, janelas, json_bytes, resumo_dinamica, sem_um


class PublicarNota(unittest.TestCase):
    def test_formatos_mantem_decimais_pequenos_e_virgulas(self):
        campos = ("nome", "valor")
        linhas = [{"nome": "Teste, 1", "valor": Q(1, 10000000)}]
        t = csv_bytes(campos, linhas).decode()
        self.assertEqual(
            list(csv.reader(StringIO(t))), [["nome", "valor"], ["Teste, 1", "0.000000100000"]]
        )
        self.assertEqual(json.loads(json_bytes(linhas))[0]["valor"], 1e-7)
        with self.assertRaises(ValueError):
            json_bytes([float("nan")])

    def test_janelas_reestimadas_para_a_mesma_cobertura(self):
        periodos = list(janelas())
        self.assertIn(("2024-12", 2019, 2023), periodos)
        self.assertIn((HISTORICO, 2019, 2023), periodos)
        self.assertIn((RECENTE, 2021, 2025), periodos)
        self.assertNotIn((RECENTE, 2018, 2023), periodos)
        self.assertEqual(len(periodos), len(set(periodos)))

    def test_retirada_verdadeira_versus_mudar_so_os_pesos(self):
        reg = Registros()
        serie = trajetoria(HISTORICO, 2018, 2023, registrar=reg, zero=1)
        pares = transicoes(serie)
        self.assertEqual(resumo_dinamica(pares)["transicoes"], 114)
        resultado = sem_um(HISTORICO, serie, reg, "Diversos")
        self.assertAlmostEqual(resultado["reestimado"], 1.038785, places=6)
        self.assertEqual(resultado["transicoes"], 109)
        self.assertNotAlmostEqual(resultado["fixo"], resultado["reestimado"], places=5)
        sem = trajetoria(HISTORICO, 2018, 2023, zero=1, excluir="Diversos")
        self.assertAlmostEqual(
            resumo_dinamica(transicoes(sem))["M"], resultado["reestimado"], places=12
        )

    def test_painel_de_edicoes_entrega_os_dois_lados_do_salto(self):
        from pos_artigo.exportar import caderno_web
        from pos_artigo.relatorio import anuais

        tab, _ = anuais()
        dados, registros = caderno_web(tab)
        self.assertEqual(len(registros), 33 * 23)
        i = dados["setores"].index("Couros e Similares")
        a, b = [dados["valores"][e][i] for e in ("2024-10", "2024-11")]
        self.assertEqual(a[:4], [2362335, 3149842, 28249407, 73])
        self.assertEqual(a[:4], b[:4])
        self.assertAlmostEqual(a[4], 0.22950932)
        self.assertEqual(b[4], 1)
        self.assertIn("IndicaNOV24", dados["fontes"]["2024-11"])

    def test_quadro_por_grupo_e_total_sem_dupla_ponderacao(self):
        from pos_artigo.exportar import historico, por_grupo, quadro, resumo_setores

        base = trajetoria(HISTORICO, 2018, 2023, zero=1)
        dados = list(historico(base))
        grupos = {r["grupo"]: r for r in por_grupo(list(resumo_setores(dados)))}
        self.assertEqual([grupos[i]["subsetores"] for i in [1, 2, 3]], [1, 16, 6])
        self.assertAlmostEqual(float(grupos[1]["vrs"]), 0.97713284)
        self.assertAlmostEqual(float(grupos[3]["tgr"]), 0.719421, places=6)
        pares = transicoes(base)
        linhas = list(quadro(dados, pares))
        self.assertEqual(len(linhas), 9)
        self.assertAlmostEqual(linhas[0]["M_arquivo"], 1.153106277)
        self.assertAlmostEqual(linhas[0]["M"], 1.1528100667)
        self.assertAlmostEqual(linhas[-1]["PEC"], 0.99555025)
        self.assertEqual(linhas[5]["pares"], 5)
        self.assertNotEqual(round(linhas[5]["SC_arquivo"], 3), round(linhas[5]["SC"], 3))
        pares.pop(("Naval", 2020))
        with self.assertRaises(ValueError):
            list(quadro(dados, pares))
