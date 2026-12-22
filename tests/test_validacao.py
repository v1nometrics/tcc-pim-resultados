"""A checagem cruzada usa o ambiente opcional de requirements.txt."""

import importlib.util
import unittest

TEM_LIBS = all(
    importlib.util.find_spec(m) for m in ("scipy", "numpy", "pandas", "sklearn")
)


@unittest.skipUnless(TEM_LIBS, "checagem adicional com HiGHS e scikit-learn")
class Validacao(unittest.TestCase):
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
