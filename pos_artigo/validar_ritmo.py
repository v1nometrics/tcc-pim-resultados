"""Confere as médias da extensão pela rota longa, com cinco LPs por trajetória.

Usa o mesmo painel monetário e outro algoritmo. Não importa o solucionador
racional nem a seleção de suportes da análise. Requer requirements.txt.
"""

import csv
from itertools import combinations
from statistics import geometric_mean

import numpy as np
from scipy.optimize import linprog

from .analise import referencia
from .cadernos import BASE, RECENTE, SETORES, anos, edicoes


def _crs(dados, alvo):
    # Se o alvo não tem restituição, qualquer peso positivo num insumo
    # fiscal positivo é inviável. Só essa situação permite remover tais linhas.
    if not alvo[0]:
        dados = dados[dados[:, 0] == 0]
        alvo = np.array([1, *alvo[1:]], dtype=float)
    h = dados / alvo
    w = 1 / h[:, :2].max(axis=1)
    # O R$ 1 produz razões inferiores ao corte numérico padrão do HiGHS.
    # Escalar as quatro restrições inteiras conserva o problema.
    a = np.c_[(w[:, None] * h * [1, 1, -1, -1]).T, [0, 0, 1, 1]]
    res = linprog(
        np.r_[np.zeros(len(w)), -1],
        a * 10000,
        [10000, 10000, 0, 0],
        method="highs-ipm",
        options={
            "ipm_optimality_tolerance": 1e-11,
            "dual_feasibility_tolerance": 1e-9,
            "primal_feasibility_tolerance": 1e-9,
        },
    )
    if not res.success or not np.isfinite(res.fun) or res.fun > -1 + 1e-8:
        raise ArithmeticError(f"Falha no LP global de controle em {alvo}: {res.message}.")
    return -1 / res.fun


def calcular(ref, fora=()):
    nomes = sorted({k.split("/", 1)[1] for k in ref} - set(fora))
    dados = np.array([ref[f"{a}/{n}"] for n in nomes for a in range(2021, 2026)], dtype=float)
    resultados = {}
    for i, n in enumerate(nomes):
        escores = [_crs(dados, alvo) for alvo in dados[i * 5 : i * 5 + 5]]
        m = np.array(escores[1:]) / escores[:-1]
        resultados[n] = (geometric_mean(m[:2]), geometric_mean(m[2:]))
    return resultados


def _ler(nome, *chaves):
    with (BASE / "resultados" / (nome + ".csv")).open(encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    saida = {tuple(r[c] for c in chaves): r for r in rows}
    if len(saida) != len(rows):
        raise ValueError(f"Chaves duplicadas em {nome}.")
    return saida


def conferir():
    base = _ler("ritmo_edicoes", "edicao", "modelo", "exclusao")
    omissoes = _ler("retiradas", "primeiro", "segundo")
    erros = []

    def verificar(tabela, resultado, fora=(), prefixo=""):
        linhas = [v for n, v in resultado.items() if n not in fora]
        a, b = (geometric_mean(serie) for serie in zip(*linhas, strict=True))
        if len(linhas) != int(tabela[prefixo + "n"]) or int(b > a) - int(b < a) != int(
            tabela[prefixo + "sinal"]
        ):
            raise ValueError(f"Sinal ou contagem divergente em {tabela}.")
        for valor, chave in ((a, "antes"), (b, "depois")):
            erros.append(abs(valor - float(tabela[prefixo + chave])))
            if erros[-1] > 1e-8:
                raise ArithmeticError(f"Divergência de {erros[-1]} em {tabela}.")

    dupla = ("Brinquedos", "Couros e Similares")
    lps = 0
    for ed in edicoes():
        if not {2021, 2025} <= set(anos(ed)):
            continue
        for modelo in ("base", "um_real", "sem_icms"):
            ref = referencia(ed, 2021, 2025, zero=int(modelo == "um_real"))
            if modelo == "sem_icms":
                ref = {k: (0, *linha[1:]) for k, linha in ref.items()}
            serie = calcular(ref)
            lps += len(serie) * 5
            verificar(base.pop((ed, modelo, "nenhuma")), serie)
            verificar(base.pop((ed, modelo, "media")), serie, dupla)
            completa = (ed, modelo) == (RECENTE, "base")
            casos = (
                (*combinations(sorted(SETORES), 1), *combinations(sorted(SETORES), 2))
                if completa
                else (dupla,)
            )
            for fora in casos:
                nova = calcular(ref, fora)
                lps += len(nova) * 5
                if fora == dupla:
                    verificar(base.pop((ed, modelo, "ambas")), nova)
                if completa:
                    linha = omissoes.pop((fora[0], fora[1] if len(fora) == 2 else ""))
                    verificar(linha, serie, fora, "fixa_")
                    verificar(linha, nova, prefixo="nova_")
    if omissoes or base:
        raise ValueError("Há cenários sem verificação.")
    print(f"{lps} LPs globais. {len(erros)} médias conferidas. Maior desvio {max(erros):.3g}.")


if __name__ == "__main__":
    conferir()
