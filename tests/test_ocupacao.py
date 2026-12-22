import unittest

from pos_artigo.ocupacao.emprego import checar_painel, tabela


class Tabela(unittest.TestCase):
    def exemplo(self):
        return """SETOR INDUSTRIAL
Média Mensal (*)
SALÁRIOS X MÃO-DE-OBRA OCUPADA - 2024
R$ 1.000,00
Brinquedos 90,2 48 1.879,17
Couros e similares 204,8 102 2.007,84
Totais 295,0 150 1.966,67
(*) Exceto mão-de-obra terceirizada e temporária
Fonte: CGPRO/SAP"""

    def test_leitura_das_unidades_e_dos_denominadores(self):
        nomes = ["Brinquedos", "Couros e Similares"]
        tab = tabela(self.exemplo(), 2024, nomes)
        self.assertEqual(tab["Brinquedos"], (90200, 48, 187917))
        self.assertEqual(tab["Couros e Similares"], (204800, 102, 200784))
        self.assertEqual(tab["Totais"], (295000, 150, 196667))

    def test_recusa_misturar_anos_tabelas_ou_unidades(self):
        for a, b in [
            ("2024", "2025"),
            ("R$", "US$"),
            ("Exceto", "Inclui"),
            ("1.879,17", "1.879,27"),
            ("150", "151"),
            ("295,0", "294,8"),
            ("Couros e similares", "Brinquedos"),
            (" 90,2 ", " 90,22 "),
            ("Brinquedos 90,2 48 1.879,17", ""),
        ]:
            with self.subTest(a=a), self.assertRaises(ValueError):
                tabela(self.exemplo().replace(a, b), 2024, ["Brinquedos", "Couros e Similares"])

    def test_comparabilidade(self):
        self.assertEqual(checar_painel(554, 466), 88)
        self.assertEqual(checar_painel(102, 102), 0)
        for args in [(21, 22), (0, 0), (10, 0), (9, 8.5)]:
            with self.assertRaises(ValueError):
                checar_painel(*args)
