"""Empacote a reprodução offline a partir da raiz do repositório."""

import argparse
from io import BytesIO
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

from .cadernos import BASE
from .exportar import SITE

DESTINO = SITE / "reproducao-pim.zip"


def fontes_pacote():
    raiz = BASE.parent
    nomes = {
        "requirements.txt",
        "pos_artigo/README.md",
        "pos_artigo/protocolo.md",
        "pos_artigo/protocolo_grupos.md",
        "pos_artigo/grupos.md",
        "docs/grupos.csv",
        "pos_artigo/rateio.md",
        "pos_artigo/ritmo.md",
        "pos_artigo/protocolo_perguntas.md",
        "pos_artigo/perguntas.md",
        "data/processed/painel_com_cluster.csv",
        "data/processed/dea_scores.csv",
        "data/interim/rateio_federal_descritivo.csv",
        "docs/painel.json",
        "docs/malmquist-global.csv",
        "docs/painel-verificado.json",
        "docs/revisoes.json",
        "docs/revisoes-2023.csv",
    }
    for teste in (
        "blocos",
        "cadernos",
        "certificado",
        "colegas",
        "confronto",
        "triagem",
        "validacao",
        "rateio",
        "ritmo",
        "perguntas",
        "ocupacao",
        "ocupacao_controle",
        "ocupacao_estabilidade",
        "ocupacao_limites",
        "ocupacao_trocas",
        "ocupacao_painel",
        "ponte",
        "pos_artigo",
        "publicar_nota",
        "relatorio",
        "pacote",
    ):
        nomes.add(f"tests/test_{teste}.py")
    for padrao in (
        "*.py",
        "dados/*.csv",
        "ocupacao/*.py",
        "ocupacao/*.md",
        "ocupacao/*.csv",
        "resultados/*.json",
        "resultados/*.jsonl",
        "resultados/*.csv",
    ):
        nomes.update(
            str(p.relative_to(raiz).as_posix()) for p in BASE.glob(padrao) if not p.is_symlink()
        )
    return {f: (raiz / f).read_bytes() for f in nomes}


def arquivar(itens):
    arq = BytesIO()
    with ZipFile(arq, "w") as z:
        for caminho, conteudo in sorted(itens.items()):
            info = ZipInfo(caminho, date_time=(2026, 12, 22, 0, 0, 0))
            info.external_attr = 0o100644 << 16
            z.writestr(info, conteudo, compress_type=ZIP_DEFLATED, compresslevel=9)
    return arq.getvalue()


def conferir(dados, itens):
    with ZipFile(BytesIO(dados)) as z:
        if sorted(z.namelist()) != sorted(itens) or any(z.read(f) != v for f, v in itens.items()):
            raise ValueError("O pacote de reprodução difere do código, dos testes ou dos dados.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    escolha = parser.add_mutually_exclusive_group(required=True)
    escolha.add_argument("--gravar", action="store_true")
    escolha.add_argument("--check", action="store_true")
    args = parser.parse_args()
    itens = fontes_pacote()
    if args.gravar:
        DESTINO.write_bytes(arquivar(itens))
    conferir(DESTINO.read_bytes(), itens)
    print(f"{len(itens)} arquivos conferidos em {DESTINO.name}.")


if __name__ == "__main__":
    main()
