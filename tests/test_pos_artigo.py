"""A evidência e os limites das comparações entre edições e entre períodos."""

import unittest
from fractions import Fraction as Q

from pos_artigo.analise import (
    Registros,
    certificar_mudanca,
    decompor,
    intervalo,
    mistura,
    resumo,
    retirar,
    trajetoria,
    transicoes,
    trocar,
    variacao,
)
from pos_artigo.cadernos import HISTORICO, RECENTE, painel
from pos_artigo.certificado import resolver


class Revisoes(unittest.TestCase):
    def setUp(self):
        self.a, self.b = [painel(e, 2023) for e in ("2024-10", "2024-11")]
        self.c = "Couros e Similares"

    def test_contraprova_cabe_numa_calculadora(self):
        t = painel(HISTORICO, 2023)
        v = mistura(t, {"Têxtil": Q(3, 5), "Naval": Q(2, 5)})
        self.assertEqual(v, (Q("3654408.8"), Q("7924482.2"), 382162367, 638))
        i, k, f, l = t["Brinquedos"]
        self.assertTrue(v[0] < i and v[1] < k and v[2] > f and v[3] > l)
        with self.assertRaises(ValueError):
            mistura(t, {"Têxtil": Q(3, 5)})

    def test_22_campos_prova_independe_dos_demais(self):
        p = certificar_mudanca(self.a, self.b)
        self.assertEqual(p["campos"], 22)
        self.assertEqual(p["custo"], 14961517)
        self.assertEqual(p["segundo"], 15285824)
        self.assertEqual(p["margem"], 324307)
        falso = dict(self.b, Naval=(1, 1, 1, 1))
        with self.assertRaises(ValueError):
            certificar_mudanca(self.a, falso)

    def test_limite_exato_e_total_fixo(self):
        t = intervalo(self.a, self.c)[0]
        self.assertEqual(t, Q(103307, 842470))
        ponto = certificar_mudanca(self.a, self.b)["limite"]
        self.assertEqual(ponto, Q(1778172039117, 842470))
        for delta in [0, int(ponto), ponto, int(ponto) + 1, 12576210]:
            base = trocar(self.a, delta)
            self.assertEqual(sum(r[0] for r in base.values()), sum(r[0] for r in self.a.values()))
            self.assertEqual(self.a[self.c], base[self.c])
            self.assertEqual(resolver(base, self.c, True).theta == 1, delta > ponto)
        self.assertEqual(self.a["Diversos"][0], 503932)
        with self.assertRaises(ValueError):
            trocar(self.a, -1)

    def test_inversao_sem_alterar_o_proprio_subsetor(self):
        pre = resolver(self.a, self.c, True).theta
        self.assertAlmostEqual(float(pre), 0.22950931655970655)
        self.assertEqual(resolver(self.b, self.c, True).theta, 1)
        self.assertEqual(decompor(self.a, self.b, self.c, True), (0, 1 - pre))
        self.assertEqual(decompor(self.b, self.a, self.c, True), (0, pre - 1))

    def test_media_das_ordens_e_influencia_sem_troca_de_amostra(self):
        a, b = painel(HISTORICO, 2023), painel(RECENTE, 2023)
        alvo = "Eletroeletrônico"
        propria, pares = decompor(a, b, alvo, False)
        self.assertAlmostEqual(float(propria), 0.004224711018641)
        self.assertEqual(
            propria + pares, resolver(b, alvo, False).theta - resolver(a, alvo, False).theta
        )
        self.assertEqual(retirar(a, "Diversos", False)["alterados"], 20)
        self.assertEqual(retirar(b, "Diversos", False)["alterados"], 0)
        with self.assertRaises(ValueError):
            decompor(a, {n: v for n, v in b.items() if n != "Naval"}, alvo, False)

    def test_historico_sem_perder_uma_chave(self):
        reg = Registros()
        for e in (HISTORICO, RECENTE):
            reg.guardar(e, 2023, "vrs", painel(e, 2023), "Brinquedos")
        with self.assertRaises(ValueError):
            reg.guardar(HISTORICO, 2023, "vrs", painel(HISTORICO, 2023), "Brinquedos")
        self.assertEqual(len(reg.provas), 2)

    def test_amplitudes_separam_repeticao_de_mudanca(self):
        visao = variacao(self.a, self.b, self.c)
        self.assertTrue(visao["linha_igual"])
        self.assertEqual(visao["vrs_depois"], 1)
        self.assertEqual(visao["vrs_propria"], 0)
        self.assertAlmostEqual(float(visao["vrs_pares"]), 0.77049068344)


class Indices(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tab = trajetoria(HISTORICO, 2018, 2023, zero=1)

    def test_todas_as_transicoes_e_identidades(self):
        self.assertEqual(len(self.tab), 137)
        self.assertEqual(sum(r["vrs"] == 1 for r in self.tab.values()), 67)
        fluxos = transicoes(self.tab)
        self.assertEqual(len(fluxos), 114)
        for r in fluxos.values():
            self.assertEqual(r["PEC"] * r["SC"], r["EC"])
            self.assertEqual(r["EC"] * r["BPC"], r["M"])
        self.assertAlmostEqual(resumo(fluxos)["M"], 1.016234, places=6)
        self.assertEqual(
            self.tab["Brinquedos", 2023]["vrs"], Q(3110374815559320400, 3604990044740323159)
        )
        self.assertEqual(self.tab["Eletroeletrônico", 2023]["crs"], Q(4541226976, 109360593233))

    def test_lacuna_nao_vira_variacao_anual(self):
        dados = self.tab.copy()
        del dados["Têxtil", 2021]
        with self.assertRaises(ValueError):
            transicoes(dados)

    def test_media_primeiro_por_subsetor(self):
        valores = {("A", 2018): {"M": Q(1)}, ("A", 2019): {"M": Q(1)}, ("B", 2019): {"M": Q(4)}}
        self.assertAlmostEqual(resumo(valores)["M"], 2)
