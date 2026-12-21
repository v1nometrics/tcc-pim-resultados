"""Confronta o segundo estágio com o acervo, sem substituir estimativas."""

from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["Coeficiente", "Coef. BC", "SE (boot)", "IC 2.5%", "IC 97.5%"]


def compare(out):
    def read(base):
        return pd.read_csv(
            base / "outputs/tables/tab_simar_wilson.csv", index_col="Variável"
        ).fillna({"Significativo": ""})

    old, new = read(ROOT), read(out)
    if not old.index.equals(new.index) or new[FIELDS].isna().any().any():
        raise ValueError("Regressores desalinhados ou estimativas ausentes")
    report = pd.DataFrame(index=old.index)
    for k in FIELDS:
        report[k + " original"] = old[k]
        report[k + " recalculado"] = new[k]
        report[k + " diferença"] = new[k] - old[k]
    report["mesmo sinal"] = (old["Coeficiente"] > 0) == (new["Coeficiente"] > 0)
    report["mesma significância"] = old["Significativo"] == new["Significativo"]
    report.to_csv(out / "comparacao_regressao.csv")
    if any(
        (new[k] - old[k]).abs().gt(1e-7 + 1e-6 * old[k].abs()).any() for k in FIELDS
    ):
        print(
            "ATENÇÃO: estimativas diferentes das arquivadas. Veja",
            out / "comparacao_regressao.csv",
        )
        return False
    print("Segundo estágio conferido.")
    return True


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destino", type=Path)
    if not compare(parser.parse_args().destino):
        raise SystemExit(1)
