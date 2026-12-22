"""Fronteiras encaixadas e grupos pequenos comparados sem sorteio."""

import unittest
from itertools import combinations
from random import Random
from statistics import mean

from pos_artigo.analise import trajetoria
from pos_artigo.cadernos import HISTORICO
from pos_artigo.certificado import resolver
from pos_artigo.colegas import alternativas, comparar, encaixar, particoes
from pos_artigo.exportar import historico


class Colegas(unittest.TestCase):
    def test_suportes_com_ou_sem_empate(self):
        sorteio = Random(2318)
        for rep in range(6):
            dados = {
                1 << i: tuple(sorteio.randint(k, 7) for k in (0, 1, 1, 1))
                for i in range(7)
            }
            if rep == 0:
                dados[32] = dados[64]
            for alvo in dados:
                escolhas = [
                    sum(c)
                    for k in (1, 3, 5, 6)
                    for c in combinations(dados, k)
                    if alvo in c
                ]
                grupos = list(alternativas(dados, alvo, escolhas))
                a = {m: phi for parte, phi in grupos for m in parte}
                self.assertEqual(len(escolhas), sum(len(x) for x, _ in grupos))
                self.assertEqual(set(a), set(escolhas))
                for m in escolhas:
                    reduzido = {i: linha for i, linha in dados.items() if m & i}
                    self.assertEqual(a[m], resolver(reduzido, alvo, True).phi)

    def test_rejeita_grupo_sem_avaliado(self):
        with self.assertRaises(ValueError):
            list(alternativas({1: (1, 1, 1, 1), 2: (2, 1, 2, 1)}, 1, [1, 2]))

    def test_totais_e_duas_posicoes_fixas(self):
        pequenos, grandes = particoes()
        self.assertEqual(len(set(pequenos)), 54264)
        self.assertEqual(len(set(grandes)), 54264)
        self.assertEqual(sum(m & 1 for m in pequenos), 15504)
        for a, b in zip(pequenos, grandes, strict=True):
            self.assertEqual((a.bit_count(), b.bit_count(), a & b), (6, 16, 0))
            self.assertFalse((a | b) & (1 << 19))
            self.assertTrue(b & (1 << 9))

    def test_duas_fronteiras_podem_se_mover(self):
        hist = list(historico(trajetoria(HISTORICO, 2018, 2023, 1)))
        quadro = list(encaixar(hist))
        self.assertEqual(len(quadro), 137)
        g = [r for r in quadro if r["grupo"] == 3]
        self.assertEqual(len(g), 36)
        self.assertAlmostEqual(float(mean(r["tgr_ano"] for r in g)), 0.719420512432)
        self.assertAlmostEqual(
            float(mean(r["tgr_periodo"] for r in g)), 0.743725, places=6
        )
        self.assertAlmostEqual(float(mean(r["mista_limitada"] for r in g)), 0.78410396)
        self.assertEqual(sum(r["mista"] > 1 for r in g), 16)
        for r in quadro:
            self.assertLessEqual(r["tgr_periodo"], 1)
            self.assertLessEqual(r["polo_periodo"], r["polo_ano"])
            self.assertLessEqual(r["grupo_periodo"], r["grupo_ano"])
        with self.assertRaises(ValueError):
            comparar(hist[1:] + [hist[-1]])

    def test_todas_as_divisoes_e_a_composicao_no_navegador(self):
        from pos_artigo.colegas import web

        hist = list(historico(trajetoria(HISTORICO, 2018, 2023, 1)))
        setores, linhas, resumo = comparar(hist)
        self.assertEqual(len(setores), 22)
        self.assertEqual(len({r["seis"] for r in linhas}), 54264)
        self.assertEqual(sum(r["observado"] for r in linhas), 1)
        self.assertEqual(resumo["ao_menos_observada"], 786)
        self.assertAlmostEqual(float(resumo["media"]), 0.071522169515)
        self.assertAlmostEqual(float(resumo["observada"]), 0.270399282603)
        self.assertEqual(
            resumo["media"] + resumo["avaliados"] + resumo["companheiros"],
            resumo["observada"],
        )
        original = next(s["diferenca"] for s in linhas if s["observado"])
        self.assertEqual(sum(r["diferenca"] >= original for r in linhas), 786)
        o = next(r for r in setores if r["subsetor"] == "Ótico")
        self.assertAlmostEqual(o["minimo"], o["observado"])
        self.assertEqual((o["n_3"], o["no_minimo"]), (15504, 534))
        self.assertAlmostEqual(float(o["media_3"]), 0.655616398411)
        webdata = web(setores, linhas, resumo, list(encaixar(hist)))
        self.assertEqual(sum(webdata["barras"]), 54264)
        self.assertEqual(len(webdata["seis"]), 6)
        self.assertEqual(webdata["casos"]["estudo"]["seis"], "03 04 11 16 19 21")
        self.assertEqual(webdata["casos"]["estudo"]["acima"], 786)
        self.assertEqual(webdata["casos"]["menor"]["acima"], 54264)
        self.assertEqual(webdata["casos"]["maior"]["acima"], 1)
        self.assertEqual(webdata["casos"]["mediana"]["diferenca"], resumo["mediana"])
        for r in setores:
            self.assertEqual(r["n_2"] + r["n_3"], 54264)
            self.assertEqual(
                r["n_3"], 0 if r["subsetor"] == "Couros e Similares" else 15504
            )
