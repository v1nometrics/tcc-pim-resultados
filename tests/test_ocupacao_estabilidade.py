import csv
from fractions import Fraction as Q
from itertools import product
from unittest import TestCase

from pos_artigo.certificado import resolver
from pos_artigo.ocupacao.emprego import BASE
from pos_artigo.ocupacao.estabilidade import cota, dividir_celula, reunir
from pos_artigo.ocupacao.limites import interpolar, multiplicador


class Estabilidade(TestCase):
    def test_margens_declaradas_e_cobertura_sem_lacunas(self):
        def ler(nome):
            with (BASE / nome).open(encoding="utf-8") as f:
                return list(csv.DictReader(f))

        linhas = ler("fatores.csv")
        resumos = {q["cenario"]: q for q in ler("estabilidade.csv")}
        for caso, n, partes, pontos in [
            ("todos", 23, 2, 23),
            ("media", 21, 8, -11),
            ("ambas", 21, 2, -57),
        ]:
            grupos = {}
            for r in linhas:
                if r["cenario"] == caso:
                    grupos.setdefault(r["chave"], []).append(r)
            self.assertEqual(len(grupos), 1 if caso == "ambas" else n)
            for registros in grupos.values():
                self.assertEqual(
                    [(Q(v["t_inicial"]), Q(v["t_final"])) for v in registros],
                    [(Q(i, partes), Q(i + 1, partes)) for i in range(partes)],
                )
            z = reunir(
                {k: [Q(v["fator"]) for v in vs] for k, vs in grupos.items()}, resumos[caso]["lado"]
            )
            self.assertEqual(z, Q(resumos[caso]["produto_exato"]))
            limite = (1 + Q(pontos, 10000)) ** (2 * n)
            self.assertGreater((z - limite) * pontos, 0)
        dados = ler("intermediarios.csv")
        self.assertEqual(sum(int(v["iguais"]) for v in dados), 1056)
        self.assertTrue(all(v["iguais"] == v["escores"] for v in dados))

    def setUp(self):
        self.x = {
            "2021/z": (1, 1, 1, 1),
            "2023/z": (1, 1, 1, 2),
            "2025/z": (1, 1, 2, 1),
            "2024/w": (0, 1, 2, 4),
        }
        self.y = {k: (*v[:3], 2 * v[3]) for k, v in self.x.items()}

    def test_somente_a_celula_escolhida_muda_na_particao(self):
        x, y = self.x, self.y
        k = "2024/w"
        a, b = dividir_celula(x, y, k, Q(1, 2), 1)
        self.assertEqual(a[k][-1], 6)
        self.assertEqual(b, y)
        self.assertEqual(x[k][-1], 4)
        self.assertEqual(a | {k: x[k]}, x)
        for t, u in [(0, 0), (1, 0), (0, 2), (Q(-1, 2), 1)]:
            with self.assertRaises(ValueError):
                dividir_celula(x, y, k, t, u)

    def test_cota_nao_impoe_peso_comum_aos_pares(self):
        x, y = self.x, self.y
        a, b = Q(1, 3), Q(2, 3)
        baixo = cota(x, y, ["z"], "inferior", a, b)
        alto = cota(x, y, ["z"], "superior", a, b)
        for t, outro in product([a, Q(1, 2), b], [0, Q(1, 2), 1]):
            dados = interpolar(x, y, t) | {"2024/w": interpolar(x, y, outro)["2024/w"]}
            m = multiplicador({k: resolver(dados, k, False).theta for k in x}, ["z"])
            self.assertLessEqual(baixo, m)
            self.assertLessEqual(m, alto)
        with self.assertRaises(ValueError):
            cota(x, y, ["z"], "outro")

    def test_combinar_os_piores_trechos_de_cada_trajetoria(self):
        # O menor resultado em A vem da primeira metade e em B da segunda.
        blocos = {"A": [Q(2), Q(3)], "B": [Q(1, 2), Q(1, 3)]}
        self.assertEqual(reunir(blocos, "inferior"), Q(2, 3))
        self.assertEqual(reunir(blocos, "superior"), Q(3, 2))
        with self.assertRaises(ValueError):
            reunir({"A": []}, "superior")
        with self.assertRaises(ValueError):
            reunir({}, "superior")
