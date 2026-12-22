"""Materialize a entrega 2026.1 a partir do checkout da tag v2026.1."""

import argparse
import csv
import hashlib
import io
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
CSV = DOCS / "painel-2021-2025.csv"
FILES = (
    ROOT / "CITATION.cff",
    DOCS / "edicao-2026-1.html",
    CSV,
    DOCS / "pesquisa-pim.pdf",
    DOCS / "revisoes.pdf",
    DOCS / "reproducao-pim.zip",
)


def rows(name):
    with (ROOT / "pos_artigo" / name).open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def index(records):
    result = {}
    for row in records:
        key = row["subsetor"], row["ano"]
        if key in result:
            raise ValueError(f"Chave repetida: {key}")
        result[key] = row
    return result


def panel():
    data = index(r for r in rows("dados/cadernos.csv") if r["edicao"] == "2026-10")
    scores = index(rows("resultados/extensao.csv"))
    sectors = {name for name, _ in data}
    keys = {(name, str(year)) for name in sectors for year in range(2021, 2026)}
    if len(sectors) != 23 or set(scores) != keys or set(data) != keys:
        raise ValueError("A extensão exige os mesmos 23 subsetores nos cinco anos.")
    buf = io.StringIO()
    table = [data[k] | scores[k] for k in sorted(keys)]
    writer = csv.DictWriter(buf, fieldnames=table[0], lineterminator="\n")
    writer.writeheader()
    writer.writerows(table)
    return buf.getvalue().encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    def save(path, content):
        if args.check:
            if path.read_bytes() != content:
                raise ValueError(f"Arquivo diferente da edição 2026.1: {path.name}")
        else:
            path.write_bytes(content)

    save(CSV, panel())
    checks = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in FILES)
    save(DOCS / "SHA256SUMS", checks.encode())
    print("Edição 2026.1 · 115 observações · 6 arquivos")


if __name__ == "__main__":
    main()
