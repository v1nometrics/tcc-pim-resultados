"""Ocupação e massa salarial no PIM. Reproduzir os dados adicionais com --pdfs PASTA."""

import argparse
import csv
import io
import re
from contextlib import closing
from fractions import Fraction as Q
from pathlib import Path

from pos_artigo.cadernos import SETORES, anos, edicoes, painel, validar_pdf

BASE = Path(__file__).resolve().parent
SETORES_TODOS = (*SETORES, "Material de limpeza e velas")
EDICOES = tuple(d for d in edicoes() if set(range(2021, 2026)) <= set(anos(d)))
ANO = tuple(range(2021, 2026))
NUMERO = r"(?:[1-9]\d{0,2}(?:\.\d{3})*|0)"
LINHA = re.compile(rf"^(.+?) ({NUMERO},\d) ({NUMERO}) ({NUMERO},\d\d)$")


def checar_painel(l, e):
    if type(e) is not int or type(l) is not int or not 0 < e <= l:
        raise ValueError(f"Pessoal restrito {e} incompatível com a ocupação ampla {l}.")
    return l - e


def tabela(texto, ano, nomes=SETORES_TODOS):
    for campo in (
        "Média Mensal (*)",
        f"SALÁRIOS X MÃO-DE-OBRA OCUPADA - {ano}",
        "R$ 1.000,00",
        "Exceto mão-de-obra terceirizada e temporária",
    ):
        if campo not in texto:
            raise ValueError(f"Cabeçalho ou unidade ausente: {campo}.")
    equivalencias = {n.casefold(): n for n in (*nomes, "Totais")}
    t = {}
    for linha in texto.splitlines():
        linha = " ".join(linha.replace(" (**)", "").strip().split())
        m = LINHA.fullmatch(linha)
        if not m:
            if re.search(r"\d,\d \S+ \S+$", linha):
                raise ValueError(f"Formato inesperado: {linha}.")
            continue
        bruto, s, e, r = m.groups()
        nome = equivalencias.get(bruto.removesuffix(" descartáveis").casefold())
        if not nome or nome in t:
            raise ValueError(f"Linha repetida ou não identificada: {bruto}.")
        # A coluna A está em milhares de reais com uma casa decimal, a C em centavos.
        s, e, r = (int(v.replace(".", "").replace(",", "")) for v in (s, e, r))
        s *= 100
        if min(s, e, r) <= 0 or abs(Q(s * 100, e) - r) > Q(1, 2):
            raise ValueError(f"Razão salarial inconciliável em {nome}/{ano}: {s}, {e}, {r}.")
        t[nome] = (s, e, r)
    if set(t) != set(equivalencias.values()):
        raise ValueError(f"Linhas ausentes: {set(equivalencias.values()) - set(t)}.")
    residuo = [sum(t[n][j] for n in nomes) - t["Totais"][j] for j in (0, 1)]
    # Com arredondamento independente, o desvio máximo é metade da última
    # unidade exibida por parcela e pelo total. Guardar também os desvios pequenos.
    if any(2 * abs(v) > (len(nomes) + 1) * u for v, u in zip(residuo, (100, 1))):
        raise ValueError(f"Totais de {ano}: resíduos {residuo}.")
    return t


def produzir(pasta):
    import pypdfium2 as pdf

    registros = []
    controles = []
    for d in EDICOES:
        bruto = (pasta / f"{d}.pdf").read_bytes()
        validar_pdf(d, bruto)
        with closing(pdf.PdfDocument(bruto)) as doc:
            for a in ANO:
                pg = 81 + a - (int(d[:4]) - 5)
                with closing(doc[pg - 1]) as page, closing(page.get_textpage()) as txt:
                    texto = txt.get_text_bounded().replace("\r", "")
                tab = tabela(texto, a)
                for n in SETORES:
                    s, e, r = tab[n]
                    l = painel(d, a)[n][3]
                    diferenca = checar_painel(l, e)
                    registros.append(
                        {
                            "edicao": d,
                            "ano": a,
                            "pagina": pg,
                            "subsetor": n,
                            "ampla": l,
                            "restrita": e,
                            "diferenca": diferenca,
                            "massa_mensal_brl": s,
                            "salario_medio_centavos": r,
                        }
                    )
                lim = tab[SETORES_TODOS[-1]]
                total = tab["Totais"]
                controles.append(
                    {
                        "edicao": d,
                        "ano": a,
                        "pagina": pg,
                        "total_massa_brl": total[0],
                        "total_restrita": total[1],
                        "limpeza_massa_brl": lim[0],
                        "limpeza_restrita": lim[1],
                        "residuo_massa_brl": sum(tab[n][0] for n in SETORES_TODOS) - total[0],
                        "residuo_restrita": sum(tab[n][1] for n in SETORES_TODOS) - total[1],
                    }
                )
    return {"ocupacao.csv": registros, "conferencia.csv": controles}


def comparar(tabelas, gravar=False):
    for f, registros in tabelas.items():
        dest = BASE / f
        stream = io.StringIO()
        out = csv.DictWriter(stream, fieldnames=registros[0], lineterminator="\n")
        out.writeheader()
        out.writerows(registros)
        conteudo = stream.getvalue().encode("utf-8")
        if gravar:
            dest.write_bytes(conteudo)
        elif dest.read_bytes() != conteudo:
            raise ValueError(f"{dest.name} difere do arquivo calculado.")
        print(f"{len(registros)} linhas em {f}.", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pdfs", type=Path, required=True)
    parser.add_argument("--gravar", action="store_true")
    args = parser.parse_args()
    comparar(produzir(args.pdfs), args.gravar)
