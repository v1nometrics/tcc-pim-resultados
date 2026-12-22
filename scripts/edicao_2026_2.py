"""Materialize a entrega 2026.2 a partir do checkout da tag v2026.2.

A 2026.2 mantém os dados, o painel de 2021 a 2025 e os PDFs da 2026.1.
Acrescenta as perguntas do TCC com 2024 e 2025 (pos_artigo/perguntas.md).
"""

import argparse
import hashlib
from pathlib import Path

from edicao_2026_1 import CSV, DOCS, ROOT, panel

PERGUNTAS = DOCS / "perguntas-2021-2025.csv"
FILES = (
    ROOT / "CITATION.cff",
    DOCS / "edicao-2026-2.html",
    CSV,
    PERGUNTAS,
    DOCS / "pesquisa-pim.pdf",
    DOCS / "revisoes.pdf",
    DOCS / "reproducao-pim.zip",
)


def perguntas():
    conteudo = (ROOT / "pos_artigo/resultados/perguntas.csv").read_bytes()
    linhas = conteudo.decode().splitlines()
    if len(linhas) != 336 or not linhas[0].startswith("edicao,ano,zero,referencia,subsetor,grupo"):
        raise ValueError("A tabela das perguntas deve ter 335 observações e as colunas esperadas.")
    return conteudo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    def save(path: Path, content: bytes):
        if args.check:
            if path.read_bytes() != content:
                raise ValueError(f"Arquivo diferente da edição 2026.2: {path.name}")
        else:
            path.write_bytes(content)

    save(CSV, panel())
    save(PERGUNTAS, perguntas())
    checks = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in FILES)
    save(DOCS / "SHA256SUMS", checks.encode())
    print("Edição 2026.2 · 115 observações no painel · 335 nas perguntas · 7 arquivos")


if __name__ == "__main__":
    main()
