"""Valida as chaves da pesquisa e prepara os dados públicos do painel."""

import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data/processed"
SITE = ROOT / "docs"


def index(path, year="ano"):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        result = {}
        for row in csv.DictReader(stream):
            key = row["subsetor"], int(row[year])
            if key in result:
                raise ValueError(f"{path.name}: chave repetida {key}")
            result[key] = row
        return result


def require(condition, label):
    if not condition:
        raise ValueError(label)


def build(folder=DATA):
    panel = index(folder / "painel_com_cluster.csv")
    scores = index(folder / "dea_scores.csv")
    changes = index(folder / "malmquist_results.csv", "t1")
    global_index = index(SITE / "malmquist-global.csv", "t1")
    require(global_index.keys() == changes.keys(), "Cobertura global")
    names = {name for name, _ in panel}
    expected = {(n, y) for n in names for y in range(2018, 2024)} - {
        ("Couros e Similares", 2018)
    }
    require(
        len(names) == 23 and panel.keys() == scores.keys() == expected,
        "Cobertura subsetor-ano",
    )
    require(
        changes.keys() == {(n, y) for n, y in panel if (n, y - 1) in panel},
        "Transições",
    )
    rows = []
    for key in sorted(panel):
        n, y = key
        p, s = panel[key], scores[key]
        m = changes.get(key)
        require(p["cluster"] == s["cluster"], f"Grupo de {key}")
        if m:
            require(
                int(m["t"]) == y - 1 and m["cluster"] == p["cluster"],
                f"Intervalo de {key}",
            )
        v = float(s["eff_vrs"])
        require(s["status"] == "ok" and 0 < v <= 1 + 1e-8, f"DEA de {key}")
        values = [
            float(p[k])
            for k in (
                "faturamento_real2023",
                "icms_restituido_real2023",
                "capex_real2023",
                "emprego",
            )
        ]
        require(all(math.isfinite(x) and x > 0 for x in values), f"Valores de {key}")
        change = float(m["M"]) if m and m["M"] else None
        if change is not None:
            require(
                change > 0
                and math.isclose(change, float(m["EC"]) * float(m["TC"]), rel_tol=1e-7),
                f"Malmquist de {key}",
            )
        g = global_index.get(key)
        if g:
            require(
                int(g["t"]) == y - 1 and int(g["grupo"]) == int(p["cluster"]) + 1,
                f"Grupo e período globais de {key}",
            )
            pec, sc, ec, bpc, productivity = (
                float(g[col]) for col in ("PEC", "SC", "EC", "BPC", "M")
            )
            require(
                all(
                    math.isfinite(x) and x > 0 for x in (pec, sc, ec, bpc, productivity)
                )
                and math.isclose(pec * sc, ec)
                and math.isclose(ec * bpc, productivity),
                f"Índices globais de {key}",
            )
        # Só a versão publicada da Tabela 7. A etapa 12 reestima as fronteiras em separado.
        crs = float(s["eff_crs"]) if s["eff_crs"] else None
        scale = float(s["scale_eff"]) if s["scale_eff"] else None
        local, tgr = float(s["eff_group"]), float(s["tgr"])
        require(
            (crs is None) == (scale is None) == (key == ("Eletroeletrônico", 2020)),
            f"CRS de {key}",
        )
        if crs is not None:
            require(
                0 < crs <= v + 1e-8 and math.isclose(crs / v, scale, abs_tol=1e-7),
                f"Escala de {key}",
            )
        require(
            0 < local <= 1 + 1e-8 and math.isclose(v / local, tgr, abs_tol=1e-7),
            f"TGR de {key}",
        )
        observed = float(p["incentivo_fiscal_real2023"])
        require(
            observed == values[1]
            or (key == ("Madeireiro", 2023) and observed == 0 and values[1] == 1),
            f"ICMS de {key}",
        )
        rows.append(
            {
                "subsetor": n,
                "ano": y,
                "grupo": int(p["cluster"]),
                "faturamento": values[0],
                "icms": observed,
                "icms_modelo": values[1],
                "capex": values[2],
                "emprego": int(values[3]),
                "dea": min(v, 1),
                "crs": crs,
                "escala": scale,
                "interna": min(local, 1),
                "tgr": min(tgr, 1),
                "malmquist": change,
                "malmquist_global": productivity if g else None,
            }
        )
    require(
        sum(r["malmquist"] is not None for r in rows) == 91, "Cobertura de Malmquist"
    )
    return rows


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    rows = build()
    text = json.dumps(rows, ensure_ascii=False, allow_nan=False, indent=2) + "\n"
    target = SITE / "painel.json"
    if args.check:
        require(
            target.read_text(encoding="utf-8") == text,
            "Execute python scripts/publicar.py",
        )
    else:
        target.write_text(text, encoding="utf-8")
    print(f"{len(rows)} observações conferidas")
