"""Reestima os cenários de emprego e certifica a comparação dos biênios."""

import argparse

from .emprego import comparar
from .estabilidade import verificar_estabilidade
from .limites import conferir_leitura, executar_limites, resumos
from .trocas import calcular


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    escolha = parser.add_mutually_exclusive_group(required=True)
    escolha.add_argument("--gravar", action="store_true", help="Regenerar as oito tabelas.")
    escolha.add_argument("--check", action="store_true", help="Reestimar e conferir as tabelas.")
    gravar = parser.parse_args().gravar
    dados = conferir_leitura()
    comparar(
        {
            "cenarios.csv": resumos(dados),
            **executar_limites(dados),
            **calcular(dados),
            **verificar_estabilidade(dados),
        },
        gravar,
    )


if __name__ == "__main__":
    main()
