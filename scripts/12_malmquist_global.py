"""Reestima a Tabela 4 do artigo a partir de painel_com_cluster.csv.

Uso: python scripts/12_malmquist_global.py .repro/global
Para usar a saída das etapas 06–10, forneça --dados .repro/rapida/data/processed.

O LP segue a orientação a produtos da etapa 09. O índice de Pastor e Lovell
(2005) usa uma única fronteira CRS para as 137 observações. As duas fronteiras
anuais (CRS e VRS) servem à decomposição. Nenhum escore arquivado entra no LP.
Além da especificação do artigo, a execução mede a sensibilidade ao limite
redundante φ ≥ 1 da etapa 09 e à expressão dos valores em milhares de reais.
O CSV original e o Malmquist do TCC ficam intactos.
"""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.optimize import linprog

DATA = Path(__file__).resolve().parents[1] / "data" / "processed"
VARIABLES = [
    "icms_restituido_real2023",
    "capex_real2023",
    "faturamento_real2023",
    "emprego",
]
SCORES = ["theta_vrs", "theta_crs", "theta_global"]
INDICES = ["PEC", "SC", "EC", "BPC", "M"]
KEYS = ["subsetor", "ano"]


def load_panel(folder):
    panel = pd.read_csv(
        folder / "painel_com_cluster.csv", usecols=KEYS + ["cluster"] + VARIABLES
    )
    if panel.duplicated(KEYS).any() or panel.isna().any().any():
        raise ValueError("Chave repetida ou dado ausente no painel.")
    numeric = panel[VARIABLES].to_numpy(dtype=float)
    if not np.isfinite(numeric).all() or (numeric <= 0).any():
        raise ValueError(
            "Os insumos e produtos do painel precisam ser positivos e finitos."
        )
    # A numeração do artigo começa em 1. O CSV do TCC começa em 0.
    if (
        set(panel.cluster) != {0, 1, 2}
        or panel.groupby("subsetor").cluster.nunique().max() != 1
    ):
        raise ValueError("Verifique os identificadores de cluster do painel original.")
    expected = {(n, y) for n in panel.subsetor.unique() for y in range(2018, 2024)}
    expected.discard(("Couros e Similares", 2018))
    if (
        len(expected) != 137
        or set(panel[KEYS].itertuples(index=False, name=None)) != expected
    ):
        raise ValueError(
            "Cobertura diferente do painel 2018–2023. Confira o período e os subsetores."
        )
    panel["grupo"] = panel.cluster + 1
    return panel


def solve(reference, unit, vrs, lower_bound):
    """Maximiza φ, sujeito a Xλ ≤ x, Yλ ≥ φy, λ ≥ 0 e, em VRS, Σλ = 1."""
    n = len(reference)
    # Vetor de decisões: [φ, λ_1, ..., λ_n]. Os quatro valores da unidade
    # observada aparecem na mesma ordem de VARIABLES.
    limits = np.zeros((4, n + 1))
    limits[:2, 1:] = reference[:, :2].T
    limits[2:, 1:] = -reference[:, 2:].T
    limits[2:, 0] = unit[2:]
    return linprog(
        c=np.r_[-1.0, np.zeros(n)],
        A_ub=limits,
        b_ub=np.r_[unit[:2], 0, 0],
        A_eq=np.r_[0, np.ones(n)][None, :] if vrs else None,
        b_eq=[1.0] if vrs else None,
        # A unidade pertence ao conjunto de referência. Sua própria combinação
        # é viável, portanto o ótimo já satisfaz φ ≥ 1 sem a restrição de 09.
        bounds=[(lower_bound, None)] + [(0, None)] * n,
        method="highs",
    )


def estimate(panel, scale=1, lower_bound=0):
    """Estima os três escores para cada unidade, registrando novas tentativas."""
    values = panel[VARIABLES].to_numpy(dtype=float) / [scale, scale, scale, 1]
    result = panel[KEYS + ["grupo"]].copy()
    scores, retries = [], []
    for (name, year), unit in zip(
        panel[KEYS].itertuples(index=False, name=None), values
    ):
        annual = values[panel.ano == year]
        row = []
        for field, peers in zip(SCORES, [annual, annual, values]):
            vrs = field == "theta_vrs"
            lp = solve(peers, unit, vrs, lower_bound)
            # Como a unidade integra a própria referência e os dados são
            # positivos, uma falha de solução exige diagnóstico numérico.
            if not lp.success and scale == 1:
                retries.append((name, year, field, lp.message))
                divisor = np.array([1000, 1000, 1000, 1])
                lp = solve(peers / divisor, unit / divisor, vrs, lower_bound)
            if not lp.success or not np.isfinite(lp.fun) or lp.fun > -1 + 1e-7:
                raise RuntimeError(f"{name}, {year}, {field}: {lp.message}")
            row.append(-1 / lp.fun)
        scores.append(row)
    result[SCORES] = scores
    if (result.theta_global > result.theta_crs + 1e-7).any() or (
        result.theta_crs > result.theta_vrs + 1e-7
    ).any():
        raise ValueError("Violação de θ global ≤ θ CRS anual ≤ θ VRS anual.")
    return result, pd.DataFrame(retries, columns=KEYS + ["escore", "mensagem_inicial"])


def decompose(scores):
    ordered = scores.sort_values(KEYS).copy()
    ordered["escala"] = ordered.theta_crs / ordered.theta_vrs
    ordered["melhor_pratica"] = ordered.theta_global / ordered.theta_crs
    prior = ordered.groupby("subsetor").shift()
    pairs = ordered[["subsetor", "grupo"]].copy()
    pairs["t"] = prior.ano
    pairs["t1"] = ordered.ano
    # Calcular cada razão diretamente permite verificar as duas identidades.
    for field, score in zip(
        INDICES, ["theta_vrs", "escala", "theta_crs", "melhor_pratica", "theta_global"]
    ):
        pairs[field] = ordered[score] / prior[score]
    pairs = pairs.loc[pairs.t1 - pairs.t == 1].copy()
    pairs["t"] = pairs.t.astype(int)
    if not np.isfinite(pairs[INDICES]).all().all() or (pairs[INDICES] <= 0).any().any():
        raise ValueError("Índice inválido na decomposição.")
    np.testing.assert_allclose(pairs.EC, pairs.PEC * pairs.SC, rtol=1e-12)
    np.testing.assert_allclose(pairs.M, pairs.EC * pairs.BPC, rtol=1e-12)
    return pairs.reset_index(drop=True)


def summarize(pairs):
    """Dá o mesmo peso a cada subsetor no agregado, inclusive Couros (4 pares)."""
    logs = np.log(pairs[INDICES])
    by_period = logs.groupby([pairs.t, pairs.t1]).mean()
    by_period.index = [f"{t}–{t1}" for t, t1 in by_period.index]
    by_sector = logs.groupby([pairs.grupo, pairs.subsetor]).mean()
    by_group = by_sector.groupby(level="grupo").mean()
    by_group.index = [f"Grupo {g}" for g in by_group.index]
    table = pd.concat([by_period, by_group])
    table.loc["Total"] = by_sector.mean()
    table.index.name = "periodo_ou_grupo"
    return np.exp(by_sector), np.exp(table)


def reproduce(folder, destination):
    if destination.exists():
        raise FileExistsError(f"Escolha uma pasta nova. Já existe: {destination}")
    panel = load_panel(folder)
    scores, retries = estimate(panel)
    transitions = decompose(scores)
    by_sector, table = summarize(transitions)
    scaled, _ = estimate(panel, scale=1000)
    _, scaled_table = summarize(decompose(scaled))
    legacy, legacy_retries = estimate(panel, lower_bound=1)
    _, legacy_table = summarize(decompose(legacy))
    # Mantém lado a lado os escores nas duas unidades de conta e seleciona
    # alterações acima da tolerância. Nenhum resultado substitui o original.
    changes = (scores[SCORES] - scaled[SCORES]).abs().max(axis=1) > 1e-7
    changes |= (scores[SCORES] - legacy[SCORES]).abs().max(axis=1) > 1e-7
    comparison = (
        scores.join(scaled[SCORES].add_suffix("_mil"))
        .join(legacy[SCORES].add_suffix("_phi1"))
        .loc[changes]
    )
    retries = pd.concat(
        [retries.assign(limite_phi=0), legacy_retries.assign(limite_phi=1)],
        ignore_index=True,
    )

    destination.mkdir(parents=True, exist_ok=False)
    for filename, frame in [
        ("escores_globais", scores),
        ("malmquist_global", transitions),
        ("malmquist_global_subsetor", by_sector.reset_index()),
        ("tabela_4", table.reset_index()),
        ("tabela_4_milhares", scaled_table.reset_index()),
        ("tabela_4_phi1", legacy_table.reset_index()),
        ("sensibilidade", comparison),
        ("reescalas", retries),
    ]:
        frame.to_csv(destination / f"{filename}.csv", index=False)
    print(f"{len(scores)} observações, {len(transitions)} transições.")
    print(table.to_string(float_format=lambda x: f"{x:.3f}"))
    print(f"Novas tentativas em R$ mil após falha do LP em R$: {len(retries)}.")
    print(
        f"Observações com algum escore alterado em mais de 1e-7 nas duas verificações: {len(comparison)}."
    )
    print(f"Índice total na reescala integral: {scaled_table.loc['Total', 'M']:.6f}.")
    print(f"Índice total com limite φ ≥ 1: {legacy_table.loc['Total', 'M']:.6f}.")
    print(f"Resultados em {destination}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path, help="Diretório novo para a reprodução.")
    parser.add_argument(
        "--dados", type=Path, default=DATA, help="Pasta com painel_com_cluster.csv."
    )
    args = parser.parse_args()
    reproduce(args.dados, args.destino)
