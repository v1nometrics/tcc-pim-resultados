"""A checagem cruzada usa o ambiente opcional de requirements.txt."""

import importlib.util
import unittest

TEM_LIBS = all(
    importlib.util.find_spec(m) for m in ("scipy", "numpy", "pandas", "sklearn")
)


@unittest.skipUnless(TEM_LIBS, "checagem adicional com HiGHS e scikit-learn")
class Validacao(unittest.TestCase):
    def test_vrs_grupos_trata_icms_zero_apenas_na_matriz_numerica(self):
        from pos_artigo.validacao import lp

        # B produziria mais, mas não pode ter peso com teto fiscal zero.
        dados = {"A": (0, 1, 1, 1), "B": (1, 1, 100, 100)}
        erros = []
        self.assertEqual(lp(dados, "A", erros).theta, 1)
        dados["C"] = (0, 1, 4, 4)
        self.assertEqual(lp(dados, "A", erros).theta, 0.25)
        self.assertEqual(lp(dados, "B", erros).theta, 1)
        self.assertEqual(len(erros), 3)
        self.assertLess(max(erros), 1e-8)

    def test_crs_global_trata_zero_sem_aceitar_pares_inviaveis(self):
        from pos_artigo.validar_ritmo import calcular

        painel = {
            f"{ano}/{nome}": (int(nome == "B"), 1, n, n)
            for nome, v in {"A": (1, 4, 9, 16, 36), "B": (100, 10, 1, 1, 1)}.items()
            for ano, n in enumerate(v, 2021)
        }
        m = calcular(painel)
        self.assertAlmostEqual(m["A"][0], 3)
        self.assertAlmostEqual(m["A"][1], 2)
        self.assertAlmostEqual(m["B"][0], 0.1)
        self.assertAlmostEqual(m["B"][1], 1)
        self.assertEqual(len(calcular(painel, ("A",))), 1)
        # Receita sem variação deixa de ser avaliada contra uma referência de ICMS positivo.
        painel["2021/B"] = (0, 1, 1, 1)
        self.assertAlmostEqual(calcular(painel)["B"][0], 1)

    def test_suporte_e_limite_dual_separam_os_colegas(self):
        import numpy as np

        from pos_artigo.validacao import alcances

        dados = {"A": (1, 1, 1, 1), "B": (1, 1, 2, 2), "C": (1, 1, 3, 3)}
        casos = np.array([[1, 1, 0], [1, 1, 1], [1, 0, 0], [1, 0, 1]], dtype=bool)
        erros = []
        res = alcances(dados, list(dados), casos, "A", erros)
        np.testing.assert_allclose(res, [0.5, 1 / 3, 1, 1 / 3])
        self.assertLess(max(erros), 1e-8)

    def test_perfis_sao_medias_e_o_corte_e_por_coluna(self):
        from pos_artigo.validacao import sensibilidade

        r = sensibilidade()
        self.assertAlmostEqual(r["silhueta"], 0.501165, places=6)
        self.assertAlmostEqual(r["ari_sem_fiscal"], 0.342776, places=6)
        self.assertAlmostEqual(r["winsor_unico"], 0.021068, places=6)
        self.assertAlmostEqual(r["winsor_anual"], 0.030209, places=6)
