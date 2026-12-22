"""As duas primeiras perguntas do TCC com 2024 e 2025, sob o desenho da etapa 09."""

import unittest
from fractions import Fraction as Q
from math import log

from pos_artigo.cadernos import RECENTE, painel
from pos_artigo.certificado import resolver
from pos_artigo.perguntas import (
    CINCO,
    DUPLA,
    NOVOS,
    PARCELAS,
    calcular,
    completas,
    distancias,
    escores,
    grupos,
    reais,
    resumir,
)


class Perguntas(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.obs, cls.resumo, cls.edicoes, cls.setores = calcular()

    def linha(self, **chave):
        achados = [
            r for r in self.resumo if all(r[k] == v for k, v in {"zero": 0, **chave}.items())
        ]
        self.assertEqual(len(achados), 1, chave)
        return achados[0]

    def test_grupos_fixos_do_tcc(self):
        g = grupos()
        self.assertEqual([n for n, x in g.items() if x == 1], ["Brinquedos"])
        self.assertEqual(sum(x == 3 for x in g.values()), 6)
        self.assertEqual(g["Ótico"], 3)
        self.assertEqual(g["Couros e Similares"], 2)

    def test_identidade_exata_e_parcelas_nao_negativas(self):
        for r in self.obs:
            self.assertEqual(r["crs"], r["interno"] * r["tgr"] * r["escala"])
            total, partes = distancias(r)
            self.assertGreaterEqual(min(partes.values()), 0)
            self.assertAlmostEqual(sum(partes.values()), total, places=12)
        with self.assertRaises(ArithmeticError):
            distancias({"subsetor": "x", "ano": 0, "crs": Q(1, 2), "interno": Q(1), "tgr": Q(1), "escala": Q(1)})

    def test_recorte_do_tcc_reproduz_os_numeros_publicados(self):
        a = self.linha(recorte="A", zero=1, periodo="todos", grupo="polo")
        self.assertEqual((a["observacoes"], a["na_fronteira"]), (137, 67))
        self.assertAlmostEqual(a["vrs_media"], 0.8172, places=4)
        self.assertAlmostEqual(a["crs_media"], 0.3620, places=4)
        g3 = self.linha(recorte="A", zero=1, periodo="todos", grupo=3)
        self.assertAlmostEqual(g3["tgr_media"], 0.7194, places=4)
        g2 = self.linha(recorte="A", zero=1, periodo="todos", grupo=2)
        self.assertAlmostEqual(g2["tgr_media"], 0.990, places=3)

    def test_fronteira_nos_anos_novos(self):
        for ano in NOVOS:
            r = self.linha(recorte="C", referencia="todos", periodo=str(ano), grupo="polo")
            self.assertEqual((r["subsetores"], r["na_fronteira"], r["fronteira_icms_zero"]), (23, 13, 2))
        c = self.linha(recorte="C", referencia="todos", periodo="todos", grupo="polo")
        b = self.linha(recorte="B", referencia="todos", periodo="todos", grupo="polo")
        self.assertAlmostEqual(c["vrs_media"], 0.838, places=3)
        self.assertAlmostEqual(b["vrs_media"], 0.840, places=3)
        trajetos = {s["subsetor"]: s for s in self.setores}
        for n in CINCO:
            self.assertEqual(trajetos[n]["tcc_fronteira"], 6)
        persistem = {n for n in CINCO if trajetos[n]["fronteira_novos"] == 2}
        self.assertEqual(persistem, set(CINCO) - {"Diversos"})
        self.assertEqual(trajetos["Madeireiro"]["icms_zero_novos"], 2)
        chegaram = {
            n for n, s in trajetos.items() if s["fronteira_novos"] == 2 and s["tcc_fronteira"] == 0
        }
        self.assertEqual(chegaram, {"Vestuário e Calçados", "Produtos Alimentícios"})

    def test_sem_restituicao_so_compara_com_quem_tambem_nao_tem(self):
        for ano in NOVOS:
            dados = reais(RECENTE, ano, 0)
            zeros = {n for n, x in painel(RECENTE, ano).items() if x[0] == 0}
            self.assertEqual(zeros, {"Madeireiro", "Couros e Similares"})
            for n in zeros:
                for vrs in (True, False):
                    pesos = resolver(dados, n, vrs).pesos
                    self.assertTrue({k for k, w in pesos.items() if w > 0} <= zeros)

    def test_escala_e_a_maior_parcela_em_todos_os_recortes(self):
        for r in self.resumo + self.edicoes:
            if r["grupo"] == "polo" and r["periodo"] == "todos":
                partes = {p: r["parcela_" + p] for p in PARCELAS}
                self.assertEqual(max(partes, key=partes.get), "escala", r)
                self.assertAlmostEqual(sum(partes.values()), 1, places=12)

    def test_dupla_define_a_referencia_de_escala_so_nos_anos_novos(self):
        todos = self.linha(recorte="C", referencia="todos", periodo="todos", grupo="polo")
        sem = self.linha(recorte="C", referencia="sem_dupla", periodo="todos", grupo="polo")
        antes = self.linha(recorte="B", referencia="sem_dupla", periodo="todos", grupo="polo")
        self.assertEqual(sem["subsetores"], 21)
        self.assertLess(todos["escala_media"], 0.39)
        self.assertGreater(sem["escala_media"], antes["escala_media"])
        self.assertFalse({r["subsetor"] for r in self.obs if r["referencia"] == "sem_dupla"} & DUPLA)
        for ano, minimo in ((2024, 18), (2025, 19)):
            dados = reais(RECENTE, ano, 0)
            usos = sum(
                resolver(dados, n, False).pesos.get("Brinquedos", 0) > 0
                for n in dados
                if n != "Brinquedos"
            )
            self.assertEqual(usos, minimo)

    def test_nove_edicoes_completas(self):
        self.assertEqual(len(completas()), 9)
        self.assertEqual(completas()[0], "2025-12")
        self.assertEqual(completas()[-1], RECENTE)
        polo = [r for r in self.edicoes if r["grupo"] == "polo"]
        self.assertEqual(len(polo), 9)
        self.assertTrue(all(26 <= r["na_fronteira"] <= 28 for r in polo))

    def test_resumo_da_peso_igual_a_cada_subsetor(self):
        um = {"vrs": Q(1), "crs": Q(1, 2), "escala": Q(1, 2), "interno": Q(1), "tgr": Q(1), "icms_zero": 0}
        linhas = [
            {**um, "subsetor": "A", "ano": 1},
            {**um, "subsetor": "A", "ano": 2},
            {**um, "subsetor": "B", "ano": 1, "crs": Q(1, 4), "escala": Q(1, 4)},
        ]
        r = resumir(linhas)
        self.assertEqual(r["crs_media"], Q(3, 8))
        self.assertAlmostEqual(r["distancia"], (log(2) + log(4)) / 2)
        self.assertEqual(r["parcela_escala"], 1)

    def test_excluir_retira_da_avaliacao_e_das_fronteiras(self):
        linhas = list(escores(RECENTE, 2024, 0, DUPLA))
        self.assertEqual(len(linhas), 21)
        self.assertEqual({r["referencia"] for r in linhas}, {"sem_dupla"})


if __name__ == "__main__":
    unittest.main()
