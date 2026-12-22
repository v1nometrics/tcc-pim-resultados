"""Materialize a entrega 2026.3 a partir do checkout da tag v2026.3.

A 2026.3 mantém os dados, o painel de 2021 a 2025, as perguntas e os PDFs
da 2026.2. Acrescenta a comparação entre os grupos e duas das três razões
do k-means por subsetor (pos_artigo/perguntas.md, seção sobre os grupos).
"""

import argparse
import hashlib
from pathlib import Path

from edicao_2026_1 import CSV, DOCS, ROOT, panel
from edicao_2026_2 import PERGUNTAS, perguntas

PERFIS = DOCS / "perfis-grupos-2018-2025.csv"
FILES = (
    ROOT / "CITATION.cff",
    DOCS / "edicao-2026-3.html",
    CSV,
    PERGUNTAS,
    PERFIS,
    DOCS / "pesquisa-pim.pdf",
    DOCS / "revisoes.pdf",
    DOCS / "reproducao-pim.zip",
)


def perfis():
    conteudo = (ROOT / "pos_artigo/resultados/perguntas_perfis.csv").read_bytes()
    linhas = conteudo.decode().splitlines()
    if len(linhas) != 24 or not linhas[0].startswith("subsetor,grupo,investimento_trabalhador_2018_2023"):
        raise ValueError("A tabela de perfis deve ter 23 subsetores e as colunas esperadas.")
    return conteudo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    def save(path: Path, content: bytes):
        if args.check:
            if path.read_bytes() != content:
                raise ValueError(f"Arquivo diferente da edição 2026.3: {path.name}")
        else:
            path.write_bytes(content)

    save(CSV, panel())
    save(PERGUNTAS, perguntas())
    save(PERFIS, perfis())
    checks = "".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.name}\n" for p in FILES)
    save(DOCS / "SHA256SUMS", checks.encode())
    print("Edição 2026.3 · 115 observações no painel · 335 nas perguntas · 23 perfis · 8 arquivos")


if __name__ == "__main__":
    main()
