"""Painéis nominais, separados pela edição da SUFRAMA e pelo ano de referência."""

import csv
import hashlib
from fractions import Fraction as Q
from functools import cache
from pathlib import Path
from statistics import mean

from .certificado import Painel

BASE = Path(__file__).resolve().parent
DADOS = BASE / "dados"
CADERNOS = DADOS / "cadernos.csv"
ORIGINAL = BASE.parent / "data/processed/painel_com_cluster.csv"
CAMPOS = ("icms_brl", "investimento_usd", "faturamento_brl", "emprego")
SETORES = (
    "Eletroeletrônico",
    "Relojoeiro",
    "Duas Rodas",
    "Termoplástico",
    "Bebidas",
    "Metalúrgico",
    "Mecânico",
    "Madeireiro",
    "Papel e Papelão",
    "Couros e Similares",
    "Químico",
    "Vestuário e Calçados",
    "Produtos Alimentícios",
    "Editorial e Gráfico",
    "Têxtil",
    "Mineral Não Metálico",
    "Mobiliário",
    "Beneficiamento de Borracha",
    "Ótico",
    "Brinquedos",
    "Isqueiros, Canetas e Barbeadores",
    "Naval",
    "Diversos",
)
HISTORICO = "2023-12"
RECENTE = "2026-10"
AMPLAS = (HISTORICO, "2024-12", "2025-12", "2026-08", RECENTE)


def fontes():
    with (DADOS / "fontes.csv").open(encoding="utf-8") as f:
        itens = list(csv.DictReader(f))
    mapa = {r["arquivo"]: r for r in itens}
    chaves = {
        f"{a}-{m:02}"
        for a in range(2023, 2027)
        for m in range(1, 13)
        if HISTORICO <= f"{a}-{m:02}" <= RECENTE
    }
    if set(mapa) != chaves or len(mapa) != len(itens):
        raise ValueError("Endereços ausentes ou repetidos no manifesto.")
    for r in itens:
        if mapa[r["edicao"]]["sha256"] != r["sha256"]:
            raise ValueError("A edição declarada não coincide com o arquivo.")
    return mapa


def edicoes():
    return sorted({r["edicao"] for r in fontes().values()})


def anos(edicao):
    ano = int(edicao[:4])
    # A última coluna do caderno só cobre todos os meses em dezembro.
    return range(ano - 5, ano + int(edicao.endswith("-12")))


def validar_pdf(arquivo: str, conteudo: bytes) -> None:
    if hashlib.sha256(conteudo).hexdigest() != fontes()[arquivo]["sha256"]:
        raise ValueError(f"{arquivo}: PDF diferente do consultado em 22/12/2026.")


def ler(caminho=CADERNOS):
    recortes = {}
    with caminho.open(encoding="utf-8") as f:
        rd = csv.DictReader(f)
        if rd.fieldnames != ["edicao", "ano", "subsetor", *CAMPOS]:
            raise ValueError("Colunas da base nominal incompatíveis.")
        for r in rd:
            k = r["edicao"], int(r["ano"])
            setor = r["subsetor"]
            tab = recortes.setdefault(k, {})
            if setor in tab or None in r or None in r.values():
                raise ValueError(f"Linha duplicada ou inválida em {k}: {setor}.")
            v = tuple(int(r[c]) for c in CAMPOS)
            if v[0] < 0 or min(v[1:]) <= 0:
                raise ValueError(f"Variável fora do domínio em {k}: {setor}.")
            tab[setor] = v
    if set(recortes) != {(e, y) for e in edicoes() for y in anos(e)}:
        raise ValueError("Edição/ano ausente ou fora do recorte.")
    for k, tab in recortes.items():
        ausentes = {"Couros e Similares"} if k[1] == 2018 else set()
        if set(tab) != set(SETORES) - ausentes:
            raise ValueError(f"Cobertura incompleta em {k}.")
    return recortes


@cache
def _base():
    return ler()


def painel(edicao: str, ano: int) -> Painel:
    if (edicao, ano) not in _base():
        raise ValueError(f"Sem painel anual para {ano} na edição {edicao}.")
    return _base()[edicao, ano].copy()


def validar_original() -> int:
    """Confronta campo por campo antes da conversão, deflação e troca do zero."""
    with ORIGINAL.open(encoding="utf-8") as f:
        linhas = list(csv.DictReader(f))
    alvo = {(a, n): linha for a in anos(HISTORICO) for n, linha in painel(HISTORICO, a).items()}
    campos = ("icms_restituido", "capex_usd", "faturamento_brl", "emprego")
    for r in linhas:
        k = int(r["ano"]), r["subsetor"]
        if alvo.pop(k, None) != tuple(Q(r[c]) for c in campos):
            raise ValueError(f"Divergência com o painel do TCC em {k}.")
    if alvo or len(linhas) != 137:
        raise ValueError("O painel original não possui as 137 chaves esperadas.")
    return len(linhas) * len(campos)


@cache
def precos():
    """IPCA médio de 2023 / média do ano. PTAX média diária, compra e venda."""
    indices, dolar = {}, {}
    for serie, destino in (("ipca", indices), ("ptax", dolar)):
        with (DADOS / (serie + ".csv")).open(encoding="utf-8") as f:
            for dia, *valores in list(csv.reader(f))[1:]:
                tab = destino.setdefault(int(dia[:4]), {})
                if dia in tab or len(valores) != (1 if serie == "ipca" else 2):
                    raise ValueError(f"Linha inválida em {serie}, {dia}.")
                tab[dia] = mean(Q(v) for v in valores)
    anos_base = range(2018, 2026)
    for a, qtd in zip(anos_base, (250, 253, 251, 251, 251, 249, 253, 252)):
        if len(dolar[a]) != qtd or set(indices[a]) != {f"{a}{m:02}" for m in range(1, 13)}:
            raise ValueError(f"Período incompleto em {a}.")
    return {
        a: (
            mean(indices[2023].values()) / mean(indices[a].values()),
            round(mean(dolar[a].values()), 4),
        )
        for a in anos_base
    }
