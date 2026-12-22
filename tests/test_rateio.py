"""Propriedades do rateio em VRS e conferência dos pesos históricos."""

import unittest
from fractions import Fraction as Q
from random import Random

from pos_artigo.analise import reais
from pos_artigo.cadernos import HISTORICO
from pos_artigo.certificado import resolver
from pos_artigo.rateio import (
    COTAS,
    agregar,
    auditar_pesos,
    distribuir,
    estimar,
    validar_pesos,
)


class Rateio(unittest.TestCase):
    def setUp(self):
        self.painel = {
            "a": (1, 3, 10, 5),
            "b": (3, 1, 15, 8),
            "c": (1, 2, 20, 15),
            "d": (4, 1, 30, 20),
        }

    def test_exemplo_de_tres_linhas(self):
        p = {"A": (1, 3, 10, 5), "B": (1, 2, 20, 15), "C": (4, 1, 30, 20)}
        for chave, alvo in zip(["K", "I", "igual", "F"], [Q(1, 3), Q(1, 2), Q(1, 2), 1]):
            nova = distribuir(p, 12, {chave: 1})
            self.assertEqual(resolver(nova, "A", True).theta, alvo)

    def test_reexecucao_exige_participacoes_da_base_final(self):
        from pos_artigo.rateio import ANTIGO, conferir_reexecucao, ler_pesos

        arquivo = ler_pesos(ANTIGO)
        with self.assertRaises(ValueError):
            conferir_reexecucao(arquivo)
        for linha in auditar_pesos():
            arquivo[linha["ano"], linha["subsetor"]] = linha["peso_painel"]
        self.assertEqual(conferir_reexecucao(arquivo), 137)
        del arquivo[2019, "Têxtil"]
        with self.assertRaises(ValueError):
            conferir_reexecucao(arquivo)

    def test_um_orcamento_e_quatro_partilhas(self):
        for chave in ("I", "K", "F", "igual"):
            p = distribuir(self.painel, 13, {chave: 1})
            self.assertEqual(sum(r[0] for r in p.values()), 22)
            for n, linha in p.items():
                self.assertEqual(linha[1:], self.painel[n][1:])
                self.assertGreaterEqual(linha[0], self.painel[n][0])
        self.assertEqual(self.painel["b"], (3, 1, 15, 8))

    def test_rejeita_valores_que_violam_as_hipoteses(self):
        for v in [
            (1, {"F": 0.5, "I": 0.5}),
            (1, {}),
            (-1, {"F": 1}),
            (1, {"K": -1, "F": 2}),
            (1, {"F": 2}),
            (1, {"desconhecido": 1}),
        ]:
            with self.subTest(v=v), self.assertRaises(ValueError):
                distribuir(self.painel, *v)
        zeros = {"a": (0, 1, 1, 1)}
        with self.assertRaises(ValueError):
            distribuir(zeros, 1, {"I": 1})
        self.assertEqual(distribuir(zeros, 7, {"F": 1})["a"][0], 7)
        self.assertEqual(distribuir(self.painel, 0, {"K": 1}), self.painel)

    def test_as_duas_regras_podem_alterar_o_escore_em_sentidos_opostos(self):
        p = self.painel
        self.assertEqual(resolver(p, "b", True).theta, 1)
        self.assertLess(
            resolver(distribuir(p, 20, {"K": 1}), "a", True).theta, resolver(p, "a", True).theta
        )
        self.assertGreater(
            resolver(distribuir(p, 20, {"F": 1}), "a", True).theta, resolver(p, "a", True).theta
        )

    def test_misturas_entre_limites_inclusive_com_zeros_e_empates(self):
        rng = Random(1078)
        for rodada in range(18):
            p = {
                str(n): (rng.randrange(6), *(rng.randint(1, 7) for _ in range(3))) for n in range(6)
            }
            p["6"] = p["0"]
            total = 3 + rodada
            pesos = [rng.randint(1, 9) for _ in range(4)]
            fracao = {n: Q(w, sum(pesos)) for n, w in zip(("F", "I", "K", "igual"), pesos)}
            cenarios = [distribuir(p, total, {c: 1}) for c in ("K", "F", "I", "igual")]
            cenarios.append(distribuir(p, total, fracao))
            for n, (i, _, f, _) in p.items():
                base = resolver(p, n, True).theta
                k, receita, icms, uniforme, mistura = [resolver(t, n, True).theta for t in cenarios]
                self.assertEqual(base, icms)
                self.assertEqual(base, uniforme)
                self.assertLessEqual(k, min(mistura, base))
                self.assertLessEqual(max(mistura, base), receita)
                parte = Q(f * total, sum(r[2] for r in p.values()))
                self.assertGreaterEqual(receita, parte / (parte + i))

    def test_as_duas_pontas_nao_dependem_da_unidade_de_investimento(self):
        alt = {n: (i, 7 * k, f, l) for n, (i, k, f, l) in self.painel.items()}
        for p in (self.painel, alt):
            self.assertEqual(distribuir(p, 27, {"K": 1})["a"][0], Q(88, 7))

    def test_confere_os_137_pesos_sem_inventar_operacao_para_couros(self):
        linhas = auditar_pesos()
        self.assertEqual(len(linhas), 137)
        self.assertEqual(sum(r["diverge"] for r in linhas), 115)
        self.assertEqual(sum(r["peso_arquivo"] == 0 for r in linhas), 17)
        self.assertFalse(any(r["diverge"] for r in linhas if r["ano"] == 2018))
        for ano in range(2018, 2024):
            self.assertEqual(sum(r["peso_painel"] for r in linhas if r["ano"] == ano), 1)
        with self.assertRaises(ValueError):
            validar_pesos([])
        with self.assertRaises(ValueError):
            validar_pesos([{"ano": 2018, "subsetor": "erro", "fat_share": "1"}] * 2)

    def test_cobertura_agregacao_e_limites_no_painel_real(self):
        p = reais(HISTORICO, 2023, zero=1)
        self.assertEqual(p["Madeireiro"][0], 1)
        tab = estimar()
        self.assertEqual(len(tab), 137 * len(COTAS))
        self.assertEqual(len({(r["ano"], r["subsetor"], r["pct_icms"]) for r in tab}), len(tab))
        resumo, grafico = agregar(tab)
        self.assertEqual(len(grafico), 24)
        self.assertEqual(len(resumo), len(COTAS))
        self.assertEqual(resumo[0]["pct_icms"], 0)
        self.assertAlmostEqual(float(resumo[0]["media_I"]), 0.81980016847)
        self.assertEqual(resumo[0]["fronteira_I"], 67)
        for r in resumo:
            self.assertLessEqual(r["media_K"], r["media_I"])
            self.assertLessEqual(r["media_I"], r["media_F"])
            self.assertLessEqual(r["fronteira_K"], r["fronteira_I"])
            self.assertLessEqual(r["fronteira_I"], r["fronteira_F"])
        with self.assertRaises(ValueError):
            agregar(tab[:-1])


if __name__ == "__main__":
    unittest.main()
