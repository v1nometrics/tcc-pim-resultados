"""Audita as distâncias do TCC e compara índices em amostras emparelhadas.

python scripts/auditar_transicoes.py --check
python scripts/auditar_transicoes.py .repro/auditoria

Não executa a etapa 10, que grava sobre o acervo. Reconstitui seus seis LPs
com o solucionador da etapa 12 e compara a cobertura e os φ com o CSV original.
"""

import argparse
from importlib import import_module
from pathlib import Path

import numpy as np
import pandas as pd

global_model = import_module(
    f"{__package__ + '.' if __package__ else ''}12_malmquist_global"
)
KEYS = ["subsetor", "t", "t1"]
PHIS = ["phi_tt", "phi_t1t1", "phi_t_t1", "phi_t1_t", "phi_tt_vrs", "phi_t1t1_vrs"]


def mean_index(series):
    """Mesmo peso a cada subsetor com ao menos uma transição válida."""
    values = series.dropna()
    if values.empty or not np.isfinite(values).all() or (values <= 0).any():
        raise ValueError("Série sem índices válidos ou com índice não positivo.")
    return np.exp(np.log(values).groupby(level="subsetor").mean().mean())


def adjacent_indices(a, b, c, d):
    """A e B são expansões próprias, C e D são cruzadas. Distância = 1/φ."""
    ec = a / b
    historical = ec * np.sqrt((b / c) * (a / d))
    oriented = ec * np.sqrt((b / c) * (d / a))
    # Média geométrica das razões de distâncias, uma por tecnologia.
    np.testing.assert_allclose(oriented, np.sqrt((a / c) * (d / b)), rtol=1e-12)
    return historical, oriented


def solve_pairs(panel, keys, scale, cross_floor):
    """Muda somente a unidade monetária e o piso dos dois LPs cruzados."""
    values = panel[global_model.VARIABLES].to_numpy(dtype=float) / [
        scale,
        scale,
        scale,
        1,
    ]
    units = dict(zip(zip(panel.subsetor, panel.ano), values))
    peers = {year: values[panel.ano == year] for year in panel.ano.unique()}
    records = []
    for name, t, u in keys:
        plans = [(t, t), (u, u), (t, u), (u, t), (t, t), (u, u)]
        row = {}
        failures = []
        for i, (ref, obs) in enumerate(plans):
            lp = global_model.solve(
                peers[ref],
                units[name, obs],
                vrs=i >= 4,
                lower_bound=cross_floor if ref != obs else 1,
            )
            if lp.success and np.isfinite(lp.fun) and lp.fun < 0:
                row[PHIS[i]] = -lp.fun
            else:
                failures.append(f"{PHIS[i]}={lp.status}")
                row[PHIS[i]] = np.nan
        row["falhas"] = " ".join(failures)
        records.append(row)
    result = pd.DataFrame(records, index=keys)
    # O TCC exige os seis LPs válidos, inclusive os dois VRS da decomposição.
    valid = result[PHIS].notna().all(axis=1)
    result.loc[valid, "M_etapa10"], result.loc[valid, "M_orientado"] = adjacent_indices(
        *(result.loc[valid, field] for field in PHIS[:4])
    )
    return result


def global_pairs(panel, scale):
    scores, retries = global_model.estimate(panel, scale=scale)
    if not retries.empty:
        print("Novas tentativas da etapa 12 em R$ mil:")
        print(retries.to_string(index=False))
    return (
        global_model.decompose(scores)
        .set_index(KEYS, verify_integrity=True)
        .sort_index()
        .M
    )


def check_coverage(output, original):
    """Verifica conjuntos de chaves, além das contagens totais."""
    raw, money, floor, both = (
        output[k].M_orientado.notna() for k in ("rs_1", "mi_1", "rs_0", "mi_0")
    )
    if not raw.equals(original.M.notna()):
        raise ValueError("A cobertura em reais com piso 1 diverge do arquivo do TCC.")
    own = money & ~raw
    crossed = floor & ~raw
    if not (raw <= money).all() or not (raw <= floor).all() or not both.all():
        raise ValueError("Há perda de chaves no teste de cobertura cruzada.")
    if (own & crossed).any() or not (own | crossed | raw).all():
        raise ValueError("Os dois ajustes não particionaram as ausências do TCC.")
    if (raw.sum(), own.sum(), crossed.sum()) != (91, 2, 21):
        raise ValueError("Cobertura diferente da relatada na auditoria.")
    if set(original.index[own]) != {
        ("Eletroeletrônico", 2019, 2020),
        ("Eletroeletrônico", 2020, 2021),
    }:
        raise ValueError(
            "Pares sensíveis à unidade monetária diferentes dos documentados."
        )
    below_one = output["mi_0"][PHIS[2:4]].min(axis=1) < 1
    if not below_one.equals(crossed):
        raise ValueError("Verifique quais expansões cruzadas ficaram abaixo de 1.")
    if not output["rs_1"].loc[crossed, PHIS[2:4]].isna().any(axis=1).all():
        raise ValueError("Nem todos os 21 pares têm falhas em programas cruzados.")
    if output["rs_1"].loc[own, "falhas"].tolist() != ["phi_t1t1=3", "phi_tt=3"]:
        raise ValueError("Mudou o diagnóstico da solução CRS anual de 2020.")
    np.testing.assert_allclose(
        output["rs_1"].loc[raw, PHIS], original.loc[raw, PHIS], rtol=1e-6, atol=1e-7
    )


def audit(folder, destination=None, check=False):
    if destination is not None and destination.exists():
        raise FileExistsError(f"Escolha uma pasta nova. Já existe: {destination}")
    panel = global_model.load_panel(folder)
    original = (
        pd.read_csv(folder / "malmquist_results.csv")
        .set_index(KEYS, verify_integrity=True)
        .sort_index()
    )
    common = original.M.notna()
    # Invariância a observações idênticas com tecnologias diferentes.
    np.testing.assert_allclose(adjacent_indices(1, 2, 1, 2), [0.5, 1.0])
    hist, corrected = adjacent_indices(
        *(original.loc[common, field] for field in PHIS[:4])
    )
    np.testing.assert_allclose(hist, original.loc[common, "M"], rtol=1e-10)
    global_rs, global_mi = (global_pairs(panel, s) for s in (1, 1_000_000))
    if not original.index.equals(global_rs.index) or not original.index.equals(
        global_mi.index
    ):
        raise ValueError(
            "As chaves do painel reestimado divergem das transições do TCC."
        )

    output = {}
    counts = []
    for unit, scale in [("rs", 1), ("mi", 1_000_000)]:
        for floor in (1, 0):
            label = f"{unit}_{floor}"
            frame = solve_pairs(panel, original.index, scale, floor)
            valid = frame.M_orientado.notna()
            output[label] = frame
            counts.append(
                {
                    "cenário": label,
                    "válidas": valid.sum(),
                    "recuperadas": (valid & ~common).sum(),
                    "perdidas": (~valid & common).sum(),
                }
            )
    coverage = pd.DataFrame(counts).set_index("cenário")
    pairs = pd.DataFrame(
        {
            "TCC": original.M,
            "adjacente_mesmos_phi": corrected,
            "global_RS": global_rs,
            "adjacente_milhoes": output["mi_0"].M_orientado,
            "global_milhoes": global_mi,
        },
        index=original.index,
    )
    aggregates = pd.DataFrame(
        {
            "pares_originais": pairs.loc[common].apply(mean_index),
            "todos_os_pares": pairs.apply(
                lambda col: mean_index(col) if col.notna().all() else np.nan
            ),
        }
    )
    # Apenas a média muda. As tecnologias mantêm todas as observações.
    leverage = ("Madeireiro", 2022, 2023)
    estimates = pairs[["adjacente_milhoes", "global_milhoes"]]
    aggregates["sem_par_madeireiro_2022_23"] = estimates.drop(index=leverage).apply(
        mean_index
    )
    print(coverage.to_string())
    print(aggregates.to_string(float_format=lambda n: f"{n:.6f}", na_rep="—"))
    if check:
        check_coverage(output, original)
        np.testing.assert_allclose(
            aggregates.pares_originais,
            [0.834065, 1.007131, 0.977532, 1.004887, 0.977560],
            rtol=0,
            atol=1e-6,
        )
        np.testing.assert_allclose(
            aggregates.todos_os_pares.dropna(),
            [1.016209, 1.122383, 1.016234],
            rtol=0,
            atol=1e-6,
        )
        np.testing.assert_allclose(
            aggregates.sem_par_madeireiro_2022_23.dropna(),
            [1.076541, 1.015707],
            rtol=0,
            atol=1e-6,
        )
        print("Cobertura, distâncias e índices conferidos.")
    if destination is not None:
        destination.mkdir(parents=True, exist_ok=False)
        for label, frame in output.items():
            frame.to_csv(destination / f"distancias_{label}.csv")
        pairs.to_csv(destination / "indices.csv")
        aggregates.to_csv(destination / "agregados.csv")
        coverage.to_csv(destination / "cobertura.csv")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "destino", nargs="?", type=Path, help="Pasta nova opcional para CSVs."
    )
    parser.add_argument("--dados", type=Path, default=global_model.DATA)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exige resultados compatíveis com o ambiente documentado.",
    )
    args = parser.parse_args()
    audit(args.dados, args.destino, args.check)
