"""Mesmo montante adicional, quatro regras de divisão no modelo VRS anual.

O painel da pesquisa é mantido. A verba é hipotética. Os pesos da tabela
descritiva são auditados em separado e não entram em nenhuma estimação.
"""

import csv
from collections import defaultdict
from fractions import Fraction as Q
from statistics import mean

from .analise import reais
from .cadernos import BASE, HISTORICO, SETORES, anos, painel
from .certificado import Painel, resolver

COTAS = (0, 1, 5, 10, 25, 50, 100, 150, 200)  # % do ICMS modelado em cada ano
ANTIGO = BASE.parent / "data/interim/rateio_federal_descritivo.csv"
COLUNAS = {"I": 0, "K": 1, "F": 2, "igual": None}
MARGEM = Q(1, 10**10)  # Apenas na comparação com os pesos decimais do arquivo.


def distribuir(p: Painel, total, pesos: dict) -> Painel:
    """Acrescenta B ao insumo I segundo uma mistura convexa de quatro chaves."""
    if (
        not p
        or not pesos.keys() <= COLUNAS.keys()
        or any(type(v) not in (int, Q) or v < 0 for v in (total, *pesos.values()))
        or sum(pesos.values()) != 1
        or any(type(v) not in (int, Q) or v < 0 for r in p.values() for v in r)
    ):
        raise ValueError("O total deve ser não negativo e as frações exatas devem somar 1.")
    adicional = {n: Q(0) for n in p}
    for chave, peso in pesos.items():
        if not peso:
            continue
        j = COLUNAS[chave]
        base = {n: (r[j] if j is not None else 1) for n, r in p.items()}
        denominador = sum(base.values())
        if denominador <= 0:
            raise ValueError(f"Denominador nulo em {chave}.")
        for n, v in base.items():
            adicional[n] += peso * total * Q(v, denominador)
    if sum(adicional.values()) != total:
        raise ArithmeticError("A soma das parcelas difere do orçamento.")
    return {n: (i + adicional[n], k, f, l) for n, (i, k, f, l) in p.items()}


def validar_pesos(linhas):
    """Exige 23 chaves por ano na tabela antiga, inclusive a linha zerada."""
    tabela = {}
    for r in linhas:
        chave = int(r["ano"]), r["subsetor"]
        v = Q(r["fat_share"])
        if chave in tabela or not 0 <= v <= 1:
            raise ValueError("Peso inválido ou duplicado no arquivo descritivo.")
        tabela[chave] = v
    esperado = {(a, n) for a in anos(HISTORICO) for n in SETORES}
    if set(tabela) != esperado or tabela[2018, "Couros e Similares"] != 0:
        raise ValueError("Chaves ou preenchimento de 2018 incompatíveis com o arquivo.")
    for a in anos(HISTORICO):
        if abs(sum(tabela[a, n] for n in SETORES) - 1) > MARGEM:
            raise ValueError(f"Participações arquivadas não fecham em {a}.")
    return tabela


def ler_pesos(caminho):
    with caminho.open(encoding="utf-8") as f:
        return validar_pesos(csv.DictReader(f))


def conferir_reexecucao(reexecucao):
    linhas = auditar_pesos()
    for r in linhas:
        chave = r["ano"], r["subsetor"]
        if chave not in reexecucao or abs(reexecucao[chave] - r["peso_painel"]) > MARGEM:
            raise ValueError(f"O peso da reexecução diverge do painel em {chave}.")
    return len(linhas)


def auditar_pesos():
    tabela = ler_pesos(ANTIGO)
    saida = []
    for a in anos(HISTORICO):
        # A etapa 04 calcula as participações sobre o faturamento nominal.
        dados = painel(HISTORICO, a)
        soma = sum(r[2] for r in dados.values())
        for n, (_, _, fat, _) in dados.items():
            antigo, novo = tabela[a, n], Q(fat, soma)
            saida.append(
                {
                    "ano": a,
                    "subsetor": n,
                    "peso_arquivo": antigo,
                    "peso_painel": novo,
                    "diverge": int(abs(novo - antigo) > MARGEM),
                }
            )
    return saida


def estimar():
    """Reestima cada unidade e exige as identidades antes do arredondamento."""
    tab = []
    for ano in anos(HISTORICO):
        dados = reais(HISTORICO, ano, zero=1)
        icms = sum(r[0] for r in dados.values())
        anterior = {}
        for pct in COTAS:
            total = icms * Q(pct, 100)
            cenarios = {c: distribuir(dados, total, {c: 1}) for c in COLUNAS}
            for n in dados:
                if pct:
                    v = {c: resolver(p, n, True).theta for c, p in cenarios.items()}
                    a = anterior[n]
                    if not (v["K"] <= a["K"] <= a["I"] == v["I"] == v["igual"] <= a["F"] <= v["F"]):
                        raise ArithmeticError(f"Falhou a ordem de rateio em {n}/{ano}.")
                else:
                    v = dict.fromkeys(COLUNAS, resolver(dados, n, True).theta)
                i = dados[n][0]
                parcela = cenarios["F"][n][0] - i
                if parcela and v["F"] < parcela / (parcela + i):
                    raise ArithmeticError("Violação do piso imposto pela própria receita.")
                anterior[n] = v
                tab.append(dict(ano=ano, subsetor=n, pct_icms=pct, total_brl2023=total, **v))
    return tab


def agregar(tab):
    grupos = defaultdict(list)
    chaves = set()
    for r in tab:
        n, a, q = r["subsetor"], r["ano"], r["pct_icms"]
        if (n, a, q) in chaves:
            raise ValueError("Cenário repetido.")
        chaves.add((n, a, q))
        grupos[n, q].append(r)
        grupos["Todos", q].append(r)
    if chaves != {(n, a, q) for a in anos(HISTORICO) for n in painel(HISTORICO, a) for q in COTAS}:
        raise ValueError("A amostra precisa ser a mesma para todos os cenários.")
    # A média do painel dá um voto a cada observação, como no teste de sensibilidade.
    resumo = []
    grafico = {}
    for n in ("Todos", *SETORES):
        grafico[n] = []
        for q in COTAS:
            serie = grupos[n, q]
            medias = {c: mean(r[c] for r in serie) for c in COLUNAS}
            contagens = {c: sum(r[c] == 1 for r in serie) for c in COLUNAS}
            grafico[n].append(
                [q, len(serie), *(medias[c] for c in "KIF"), *(contagens[c] for c in "KIF")]
            )
            if n == "Todos":
                resumo.append(
                    dict(
                        pct_icms=q,
                        linhas=len(serie),
                        **{"media_" + c: x for c, x in medias.items()},
                        **{"fronteira_" + c: x for c, x in contagens.items()},
                        caem_K=sum(r["K"] < r["I"] for r in serie),
                        sobem_F=sum(r["F"] > r["I"] for r in serie),
                    )
                )
    return resumo, grafico


if __name__ == "__main__":
    from argparse import ArgumentParser
    from pathlib import Path

    parser = ArgumentParser(description="Confira os pesos da etapa 04 reexecutada em cópia.")
    parser.add_argument("reexecucao", type=Path)
    pesos = ler_pesos(parser.parse_args().reexecucao)
    print(f"{conferir_reexecucao(pesos)} pesos da etapa 04 conferem com o painel.")
