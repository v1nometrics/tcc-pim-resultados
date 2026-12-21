"""Reexecuta as etapas 06–11 em um diretório novo e compara com o acervo."""

import argparse
import os
import shutil
import subprocess
import sys
from pathlib import Path
import pandas as pd
from publicar import ROOT, DATA, build
from comparar_regressao import compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "destino", type=Path, help="Pasta nova para tabelas, figuras e logs"
    )
    parser.add_argument("--rapido", action="store_true", help="Encerra após Malmquist")
    args = parser.parse_args()
    out = args.destino.resolve()
    out.mkdir(parents=True, exist_ok=False)
    for name in ("scripts", "data/processed", "outputs/figures", "outputs/tables"):
        (out / name).mkdir(parents=True)
    for name in ("raw", "interim"):
        shutil.copytree(ROOT / "data" / name, out / "data" / name)
    env = dict(
        os.environ,
        PIM_OFFLINE="1",
        MPLBACKEND="Agg",
        OMP_NUM_THREADS="1",
        OPENBLAS_NUM_THREADS="1",
        PYTHONHASHSEED="0",
    )
    stages = [
        "06_build_panel",
        "07_descriptive_stats",
        "08_kmeans_cluster",
        "09_dea_vrs",
        "10_malmquist",
    ]
    if not args.rapido:
        stages.append("11_simar_wilson")
    for step in stages:
        file = step + ".py"
        shutil.copy2(ROOT / "scripts" / file, out / "scripts" / file)
        print(step, flush=True)
        log = out / (step + ".log")
        with log.open("w") as stream:
            result = subprocess.run(
                [sys.executable, "scripts/" + file],
                cwd=out,
                env=env,
                stdout=stream,
                stderr=subprocess.STDOUT,
            )
        if result.returncode:
            raise SystemExit(log.read_text()[-1800:])
    folder = out / "data/processed"
    build(folder)
    for file in sorted(DATA.glob("*.csv")):
        old = pd.read_csv(file)
        keys = ["subsetor"] + [k for k in ("ano", "t") if k in old]

        def ordered(frame):
            return frame.sort_values(keys).reset_index(drop=True)

        pd.testing.assert_frame_equal(
            ordered(old),
            ordered(pd.read_csv(folder / file.name)),
            check_dtype=False,
            rtol=1e-6,
            atol=1e-7,
        )
        print("Conferido", file.name)
    if not args.rapido:
        compare(out)


if __name__ == "__main__":
    main()
