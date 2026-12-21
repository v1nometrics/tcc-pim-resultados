"""Cria um índice estável de pares PDF/TXT para leitura e consulta com IA."""

import argparse
import unicodedata
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
FOLDER = ROOT / "REFERENCIAS (PDF)"


def render():
    pairs = {}
    for file in FOLDER.iterdir():
        if file.suffix.lower() in {".pdf", ".txt"}:
            name = unicodedata.normalize("NFC", file.stem)
            pairs.setdefault(name, {})[file.suffix.lower()] = file
    lines = [
        "# Índice do acervo",
        "",
        "Os títulos abaixo reproduzem os nomes dos arquivos. Para citar uma obra, confira os metadados e a página no PDF. As extrações de texto podem conter erros de OCR.",
        "",
        "| Arquivo | Original | Texto pesquisável |",
        "| --- | --- | --- |",
    ]
    for name, files in sorted(pairs.items(), key=lambda item: item[0].casefold()):
        links = []
        for ext in (".pdf", ".txt"):
            if ext in files:
                path = unicodedata.normalize(
                    "NFC", files[ext].relative_to(ROOT).as_posix()
                )
                links.append(f"[{ext[1:].upper()}]({quote(path)})")
            else:
                links.append("—")
        lines.append("| " + " | ".join([name.replace("|", "&#124;"), *links]) + " |")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    path = ROOT / "ACERVO.md"
    if parser.parse_args().check:
        if path.read_text(encoding="utf-8") != render():
            raise SystemExit("Execute python scripts/acervo.py")
    else:
        path.write_text(render(), encoding="utf-8")
