from importlib.util import find_spec
from unittest import TestCase, skipUnless

TEM_LIBS = find_spec("numpy") and find_spec("scipy")
if TEM_LIBS:
    from numpy import array

    from pos_artigo.ocupacao.controle import dual, indices


@skipUnless(TEM_LIBS, "verificação numérica adicional com SciPy")
class Controle(TestCase):
    def test_limitantes_distintos_e_zero(self):
        # A só consegue usar as linhas que também têm ICMS nulo.
        # B consegue usar D e não é eficiente.
        painel = array([[0, 1, 1, 1], [1, 1, 4, 4], [0, 2, 2, 4], [1, 1, 10, 10]], float)
        self.assertAlmostEqual(dual(painel, 0), 1)
        self.assertAlmostEqual(dual(painel, 1), 0.4)
        self.assertAlmostEqual(dual(painel, 3), 1)
        painel[2, 2] = 4
        self.assertAlmostEqual(dual(painel, 0), 0.5)
        # Dois pares especializados constroem juntos o ótimo.
        p = array([[1, 1, 1, 1], [1, 1, 3, 1], [1, 1, 1, 3]], float)
        self.assertAlmostEqual(dual(p, 0), 0.5)

    def test_pares_agrupados(self):
        painel = array(
            [[[1, 1, k, k] for k in (1, 2, 4, 8, 36)], [[1, 1, k, k] for k in (4, 3, 1, 1, 4)]],
            float,
        )
        a, b, maior = indices(painel, [0, 1])
        self.assertAlmostEqual(a, 1)
        self.assertAlmostEqual(b, 6**0.5)
        self.assertEqual(maior, 2)
        taxas = indices(painel, [0, 1], com_anos=True)[-1]
        self.assertAlmostEqual(taxas[0] * taxas[1], a**2)
        self.assertAlmostEqual(taxas[2] * taxas[3], b**2)
