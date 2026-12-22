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
    perfis,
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


    def test_clusters_diferem_na_origem_da_distancia(self):
        def g(recorte, grupo, referencia="todos"):
            zero = 1 if recorte == "A" else 0
            achados = [
                r for r in self.resumo
                if (r["recorte"], r["grupo"], r["periodo"], r["referencia"], r["zero"])
                == (recorte, grupo, "todos", referencia, zero)
            ]
            self.assertEqual(len(achados), 1)
            return achados[0]

        a2, a3, b3, c2, c3 = g("A", 2), g("A", 3), g("B", 3), g("C", 2), g("C", 3)
        self.assertEqual([round(float(r["vrs_media"]), 3) for r in (a2, a3, c2, c3)], [0.866, 0.660, 0.887, 0.681])
        self.assertEqual([round(float(r["tgr_media"]), 3) for r in (a2, a3, b3, c2, c3)], [0.990, 0.719, 0.744, 0.985, 0.789])
        self.assertEqual([round(float(r["interno_media"]), 3) for r in (a2, a3, c3)], [0.875, 0.933, 0.885])
        self.assertEqual([(r["na_fronteira"], r["observacoes"]) for r in (a2, a3, c2, c3)], [(52, 95), (10, 36), (20, 32), (4, 12)])
        # No diversificado a fronteira do polo quase coincide com a do grupo.
        self.assertTrue(all(float(r["parcela_tgr"]) < 0.02 for r in (a2, c2)))
        # No intensivo em capital, a parcela entre grupos cai com a dupla e quase não cai sem ela.
        s3 = g("C", 3, "sem_dupla")
        self.assertEqual([round(float(r["parcela_tgr"]), 2) for r in (a3, b3, c3, s3)], [0.18, 0.23, 0.11, 0.19])
        self.assertEqual(round(float(s3["tgr_media"]), 3), 0.794)
        self.assertEqual([round(float(r["escala_media"]), 3) for r in (a3, c3, s3)], [0.197, 0.109, 0.357])


class Perfis(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.linhas = {r["subsetor"]: r for r in perfis()}

    def media(self, campo, grupo):
        return sum(float(r[campo]) for r in self.linhas.values() if r["grupo"] == grupo) / sum(
            r["grupo"] == grupo for r in self.linhas.values()
        )

    def test_reproduz_a_tabela_de_perfis_do_tcc(self):
        k = [round(self.media("investimento_trabalhador_2018_2023", g) / 1000) for g in (1, 2, 3)]
        i = [round(self.media("icms_faturamento_2018_2023", g), 3) for g in (1, 2, 3)]
        self.assertEqual(k, [49, 225, 867])
        self.assertEqual(i, [0.631, 0.057, 0.071])

    def test_investimento_por_trabalhador_ainda_separa_o_grupo_3(self):
        g3 = {n for n, r in self.linhas.items() if r["grupo"] == 3}
        topo = lambda p, k: {n for n, r in self.linhas.items() if r[f"posicao_investimento_{p}"] <= k}
        self.assertEqual(topo("2018_2023", 6), g3)
        self.assertEqual(topo("2024_2025", 5), g3 - {"Duas Rodas"})
        self.assertEqual(
            [self.linhas["Duas Rodas"][f"posicao_investimento_{p}"] for p in ("2018_2023", "2021_2023", "2024_2025")],
            [6, 7, 9],
        )
        razoes = [
            self.media(f"investimento_trabalhador_{p}", 3) / self.media(f"investimento_trabalhador_{p}", 2)
            for p in ("2018_2023", "2021_2023", "2024_2025")
        ]
        self.assertEqual([round(x, 1) for x in razoes], [3.9, 4.6, 4.2])

    def test_brinquedos_perde_o_perfil_que_o_isolava(self):
        b = self.linhas["Brinquedos"]
        self.assertGreater(float(b["icms_faturamento_2021_2023"]), 0.8)
        self.assertLess(float(b["icms_faturamento_2024_2025"]), 0.001)
        outros = [float(r["icms_faturamento_2024_2025"]) for n, r in self.linhas.items() if n != "Brinquedos"]
        self.assertLess(max(outros), 0.2)


if __name__ == "__main__":
    unittest.main()
