"""Refaz as tabelas da pesquisa a partir dos cadernos e APIs. Ver README."""

import argparse
import csv
import json
import re
from contextlib import closing
from io import StringIO
from pathlib import Path
from urllib.request import urlopen

from .cadernos import CAMPOS, DADOS, SETORES, anos, edicoes, fontes, validar_pdf

LIMPEZA = "Material de limpeza e velas"
SEM = "Sem subsetor(Polo)"
INFO = "Bens de informática"
TOTAL = "TOTAIS"
MESES = [
    "janeiro",
    "fevereiro",
    "março",
    "abril",
    "maio",
    "junho",
    "julho",
    "agosto",
    "setembro",
    "outubro",
    "novembro",
    "dezembro",
]
IPCA = "https://apisidra.ibge.gov.br/values/t/1737/n1/all/v/2266/p/201801-202512/d/v2266%205"
PTAX = (
    "https://olinda.bcb.gov.br/olinda/servico/PTAX/versao/v1/odata/"
    "CotacaoDolarPeriodo(dataInicial=@dataInicial,dataFinalCotacao=@dataFinalCotacao)"
    "?@dataInicial='01-01-{a}'&@dataFinalCotacao='12-31-{a}'&$format=json"
)


def valores(texto, tipo, pos):
    """Coluna 'restituído' em I. Em F as colunas de percentuais são intercaladas."""
    campos = texto.split()
    if tipo == "F":
        if len(campos) != 12 or not all(re.fullmatch(r"\d+,\d\d", x) for x in campos[1::2]):
            raise ValueError(f"Percentuais de faturamento inválidos em {texto}.")
        campos = campos[::2]
    if len(campos) != (3 if tipo == "I" else 6):
        raise ValueError(f"Quantidade de colunas incorreta: {texto}.")
    if any(not re.fullmatch(r"\d{1,3}(?:\.\d{3})*|-", x) for x in campos):
        raise ValueError(f"Inteiro malformado em {texto}.")
    v = [int(x.replace(".", "")) if x != "-" else None for x in campos]
    if tipo == "I":
        if None in v or abs(v[0] + v[1] - v[2]) > 1:
            raise ValueError(f"ICMS devido não confere em {texto}.")
        return v[1]
    return v[pos]


def tabela(texto, tipo, ano, inicio):
    if tipo == "I":
        if (
            f"MANAUS - {ano}" not in texto
            or "ICMS Restituído" not in texto
            or "Nominais em R$" not in texto
        ):
            raise ValueError(f"Tabela incorreta de ICMS em {ano}.")
    elif not all(str(a) in texto[:500] for a in range(inicio, inicio + 6)):
        raise ValueError("Anos incompatíveis no cabeçalho.")
    # No PDF o rótulo de Isqueiros se divide em dois ou três trechos.
    texto = re.sub(r"\(\*+\)", "", texto)
    texto = re.sub(r"barbeadores\s+descartáveis\s+", "barbeadores ", texto)
    texto = texto.replace("Isqueiros, canetas e barbeadores ", "Isqueiros, canetas e ")
    nomes = {
        n.lower() if "," not in n else "isqueiros, canetas e": n
        for n in [*SETORES, LIMPEZA, INFO, SEM]
    }
    tab = {}
    for linha in texto.splitlines():
        nome, _, nums = re.sub(r" (?=[0-9-])", "|", linha, count=1).partition("|")
        if nome.lower() in nomes:
            chave = nomes[nome.lower()]
            if chave in tab:
                raise ValueError(f"Linha duplicada em {tipo}: {chave}.")
            tab[chave] = valores(nums, tipo, ano - inicio)
    # Os totais de F e I ficam após as notas em algumas extrações.
    rodape = texto.split(TOTAL)[-1].lstrip()
    total = next(l for l in rodape.splitlines() if re.match(r"^\d[\d.]* [\d.]", l))
    tab[TOTAL] = valores(total, tipo, ano - inicio)
    esperado = {*SETORES, TOTAL, INFO if tipo == "F" else LIMPEZA}
    if tipo == "I" and ano == 2018:
        esperado.remove("Couros e Similares")
    if set(tab) - {SEM} != esperado:
        raise ValueError(f"Cobertura em {ano}/{tipo}: {set(tab) ^ esperado}.")
    return tab


def transcrever(pdf, edicao, ano):
    if edicao == "2025-06":
        # A edição é imagem. Quatro colunas por ano, lidas visualmente.
        with (DADOS / "junho-2025.csv").open(encoding="utf-8") as f:
            linhas = [r for r in csv.DictReader(f) if int(r["ano"]) == ano]
        if len(linhas) != 27 or {r["linha"] for r in linhas} != {
            *SETORES,
            LIMPEZA,
            INFO,
            SEM,
            TOTAL,
        }:
            raise ValueError(f"Transcrição incompleta em {edicao}/{ano}.")
        return [{r["linha"]: int(r[c]) for r in linhas if r[c]} for c in CAMPOS]
    inicio = int(edicao[:4]) - 5
    mes = MESES[int(edicao[-2:]) - 1]
    colunas = []
    for tipo, num in zip("IKFL", (102 + ano - inicio, 13, 27, 98)):
        with closing(pdf[num - 1]) as pg, closing(pg.get_textpage()) as texto:
            t = texto.get_text_bounded().replace("\r", "")
        if tipo == "K" and (
            f"até {mes}" not in t.lower()
            or "média mensal" not in t
            or "INVESTIMENTO EM U$$" not in t
        ):
            raise ValueError(f"Edição ou unidade incorreta em {edicao}.")
        if tipo == "F" and "Nominais em R$" not in t:
            raise ValueError("Faturamento fora da tabela em reais.")
        if tipo == "L" and "terceirizada" not in t:
            raise ValueError("Tabela de emprego incompatível.")
        colunas.append(tabela(t, tipo, ano, inicio))
    return colunas


def resumir(edicao, ano, colunas):
    # Diferenças pequenas de soma se preservam, sem ratear resíduos.
    controle = [edicao, ano, 102 + ano - (int(edicao[:4]) - 5)]
    for col in colunas:
        soma = sum(x for n, x in col.items() if n != TOTAL and x is not None)
        residuo = col[TOTAL] - soma
        if abs(residuo) > 13:  # 25 parcelas e 1 total, arredondados à unidade.
            raise ValueError(f"{edicao}/{ano}: diferença de {residuo} na soma de {col}.")
        controle.extend([col[TOTAL], col.get(SEM), col.get(LIMPEZA), residuo])
    receita = colunas[2]
    controle.extend([receita[SETORES[0]], receita[INFO]])
    dados = []
    for nome in SETORES:
        if nome == "Couros e Similares" and ano == 2018:
            continue
        i, k, f, l = [col[nome] for col in colunas]
        if nome == SETORES[0]:
            f += receita[INFO]
        dados.append([edicao, ano, nome, i, k, f, l])
    return dados, controle


def baixar(pasta: Path):
    pasta.mkdir(exist_ok=True, parents=True)
    urls = {nome + ".pdf": r["url"] for nome, r in fontes().items()}
    urls.update({f"{a}.json": PTAX.format(a=a) for a in range(2018, 2026)})
    urls["ipca.json"] = IPCA
    for arquivo, url in urls.items():
        dest = pasta / arquivo
        if not dest.exists():
            with urlopen(url, timeout=90) as r:
                conteudo = r.read()
            if dest.suffix == ".pdf":
                validar_pdf(dest.stem, conteudo)
            dest.write_bytes(conteudo)


def diarias(registros):
    """Em 23/04/2025 o BCB devolve o mesmo par duas vezes com 27 ms de diferença."""
    dias = {}
    for r in registros:
        dia = r["dataHoraCotacao"][:10]
        par = (r["cotacaoCompra"], r["cotacaoVenda"])
        if dias.setdefault(dia, par) != par:
            raise ValueError(f"Cotações conflitantes em {dia}.")
    for dia, (compra, venda) in sorted(dias.items()):
        yield [dia, f"{compra:.4f}", f"{venda:.4f}"]


def construir(pasta: Path):
    import pypdfium2 as pdfium

    bases = [["edicao", "ano", "subsetor", *CAMPOS]]
    auditoria = [
        [
            "edicao",
            "ano",
            "pagina_icms",
            *(
                f"{nome}_{c}"
                for c in CAMPOS
                for nome in ("total", "sem_subsetor", "limpeza", "residuo")
            ),
            "eletroeletronico_brl",
            "informatica_brl",
        ]
    ]
    for arquivo in fontes():
        validar_pdf(arquivo, (pasta / (arquivo + ".pdf")).read_bytes())
    for ed in edicoes():
        with pdfium.PdfDocument(pasta / (ed + ".pdf")) as pdf:
            for ano in anos(ed):
                try:
                    fatia, controle = resumir(ed, ano, transcrever(pdf, ed, ano))
                except Exception as erro:
                    raise ValueError(f"{ed}/{ano}: {erro}") from erro
                bases.extend(fatia)
                auditoria.append(controle)

    ipca = [["periodo", "indice"]]
    for r in json.loads((pasta / "ipca.json").read_bytes())[1:]:
        if (r["D1C"], r["D2C"]) != ("1", "2266"):
            raise ValueError("Série IPCA incompatível.")
        ipca.append([r["D3C"], r["V"]])
    ptax = [["data", "compra", "venda"]]
    for ano in range(2018, 2026):
        ptax.extend(diarias(json.loads((pasta / f"{ano}.json").read_bytes())["value"]))
    return {"cadernos": bases, "conferencia": auditoria, "ipca": ipca, "ptax": ptax}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pasta", type=Path, help="Cache local dos PDFs e respostas JSON.")
    parser.add_argument("--baixar", action="store_true", help="Obtém arquivos ausentes.")
    parser.add_argument("--gravar", action="store_true", help="Regenera os quatro CSVs.")
    args = parser.parse_args()
    if args.baixar:
        baixar(args.pasta)
    for nome, matriz in construir(args.pasta).items():
        texto = StringIO()
        csv.writer(texto, lineterminator="\n").writerows(matriz)
        arq = DADOS / (nome + ".csv")
        if args.gravar:
            arq.write_text(texto.getvalue(), encoding="utf-8")
        elif arq.read_text(encoding="utf-8") != texto.getvalue():
            raise SystemExit(f"Divergência em {arq.name}.")
        print(f"{arq.name}: {len(matriz) - 1} linhas.")


if __name__ == "__main__":
    main()
