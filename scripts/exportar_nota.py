"""Gera o PDF A4 e a imagem social com as figuras do próprio experimento."""

import argparse
import csv
import json
from html import escape
from math import log
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

RAIZ = Path(__file__).resolve().parents[1]
DOCS = RAIZ / "docs"
TEXTO = RAIZ / "scripts/nota/relatorio.html"


def figuras(page, url):
    page.goto(url)
    expect(page.locator("#comparador")).to_be_visible()
    expect(page.locator("#v-de")).to_have_text("22,95%")
    expect(page.locator("#delta")).to_contain_text("2.110.665")
    expect(page.locator("#dispensa")).to_have_text("2.979")
    page.evaluate("document.fonts.ready")
    dados = json.loads((DOCS / "revisoes.json").read_text(encoding="utf-8"))
    linha = dados["setores"].index("Couros e Similares")
    pontos = page.locator("#marcas circle:not(.ring)").evaluate_all(
        "els=>els.map(e=>[e.cx.baseVal.value,e.cy.baseVal.value])"
    )
    for i, (ed, (x, y)) in enumerate(
        zip(sorted(dados["valores"]), pontos, strict=True)
    ):
        if (
            abs(x - 56 - 14.5 * i) > 0.01
            or abs(y - 208 + 176 * dados["valores"][ed][linha][4]) > 0.01
        ):
            raise ValueError(f"O ponto da edição {ed} diverge da estimativa.")
    page.add_style_tag(
        content="""
        .top nav, .subnav, main, footer {display:none}
        #capa {height:630px;padding-block:0;gap:4%}
        .byline {margin-top:24px}
        h1 {font-size:76px}
        #capa .hero-plot{padding:32px}
    """
    )
    capa = page.locator("#capa")
    if (
        capa.evaluate(
            "e=>Math.max(...Array.from(e.children,c=>c.getBoundingClientRect().bottom))"
        )
        > 610
    ):
        raise ValueError("A capa ultrapassa a área segura da imagem.")
    imagem = page.screenshot()
    return (
        imagem,
        page.locator("#caminho").evaluate("e => e.outerHTML"),
        page.locator(".plane svg").evaluate("e => e.outerHTML"),
    )


def figura_rateio():
    """Distância entre as duas regras extremas para cinco orçamentos simulados."""
    dados = json.loads((DOCS / "revisoes.json").read_text(encoding="utf-8"))
    medias = {r[0]: r[2:5] for r in dados["rateio"]["Todos"]}

    def pct(v):
        return f"{v:.2%}".replace(".", ",")

    k, i, f = medias[100]
    if [pct(v) for v in (k, i, f, f - k)] != ["75,79%", "81,98%", "91,31%", "15,52%"]:
        raise ValueError("O texto sobre as regras de rateio precisa de revisão.")

    def y(v):
        return 44 + 640 * (0.95 - v)

    svg = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 254" role="img" '
            'aria-label="O escore sobe quando o rateio acompanha a receita e cai pelo investimento." '
            'font-family="Mono" font-size="16" fill="currentColor">'
        ),
        '<text x="0" y="16" fill="#96d3ff">● Faturamento</text>',
        '<text x="720" text-anchor="end" y="16" fill="#ffc297">Investimento ■</text>',
        f'<path d="M5 {y(i)}H715" stroke="#adbfcd" stroke-dasharray="4 4"/>',
        '<path d="M5 222H715" stroke="#607787"/>',
    ]
    for b in (0, 50, 100, 150, 200):
        k, base, f = medias[b]
        x = 58 + 3 * b
        svg.append(f'<g transform="translate({x} 0)" text-anchor="middle">')
        if b:
            svg.extend(
                [
                    f'<path d="M0 {y(k)}V{y(f)}" stroke="#adbfcd" stroke-width="2"/>',
                    f'<circle cy="{y(f)}" r="5" fill="#96d3ff"/>',
                    f'<rect x="-5" y="{y(k) - 5}" width="10" height="10" fill="#ffc297"/>',
                    f'<text y="{y(f) - 12}" fill="#96d3ff">{pct(f)}</text>',
                    f'<text y="{y(k) + 24}" fill="#ffc297">{pct(k)}</text>',
                ]
            )
        else:
            svg.append(
                f'<circle cy="{y(base)}" r="5"/><text y="{y(base) - 14}">{pct(base)}</text>'
            )
        svg.append(f'<text y="247">{b}%</text></g>')
    return "".join(svg) + "</svg>"


def figura_grupos():
    """Mesmas 30 classes do simulador e destaque da divisão observada."""
    dados = json.loads((DOCS / "revisoes.json").read_text(encoding="utf-8"))["grupos"]
    real = dados["casos"]["estudo"]
    barras = dados["barras"]
    if (len(barras), sum(barras), real["acima"], round(real["diferenca"], 4)) != (
        30,
        54264,
        786,
        0.2704,
    ):
        raise ValueError("É necessário rever a distribuição dos TGR.")
    centro = 12 + (real["diferenca"] + 0.16) * 1160
    svg = [
        (
            '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 236" role="img" '
            'aria-label="A divisão do estudo fica à direita de mais de 98% das alternativas." '
            'font-family="Mono" font-size="16" fill="currentColor">'
        ),
        '<text x="12" y="16" fill="#96d3ff">Divisões por faixa de 0,02</text>',
        f'<text x="{centro}" y="16" text-anchor="middle" fill="#ffc297">Estudo · 0,2704</text>',
    ]
    for j, n in enumerate(barras):
        h = max(1, n * 142 / max(barras))
        x = 14 + j * 23.2
        svg.append(
            f'<rect x="{x}" y="{202 - h}" width="19.2" height="{h}" fill="#96d3ff"/>'
        )
        if n == max(barras):
            rotulo = f"{n:,}".replace(",", ".")
            svg.append(
                f'<text x="{x + 9.6}" y="50" text-anchor="middle">{rotulo}</text>'
            )
    svg += [
        '<path d="M12 202H708" stroke="#adbfcd"/>',
        '<path d="M197.6 32V202" stroke="#eeede6" stroke-dasharray="4 4"/>',
        f'<path d="M{centro} 28V202" stroke="#ffc297" stroke-width="3"/>',
        '<text x="12" y="227">−0,16</text>',
        '<text x="197.6" text-anchor="middle" y="227">0</text>',
        '<text x="429.6" text-anchor="middle" y="227">0,20</text>',
        '<text x="708" y="227" text-anchor="end">0,44</text>',
        "</svg>",
    ]
    return "".join(svg)


def figura_ritmo():
    """Tabela acessível. As barras têm escala comum de −2 a +5 pontos de log."""
    fonte = RAIZ / "pos_artigo/resultados/ritmo.csv"
    with fonte.open(encoding="utf-8") as arq:
        linhas = list(csv.DictReader(arq))
    real = json.loads((DOCS / "revisoes.json").read_text(encoding="utf-8"))
    if sorted(r["subsetor"] for r in linhas) != sorted(real["setores"]):
        raise ValueError("Subsetor ausente ou repetido na extensão.")

    def num(x, precisao=3):
        return f"{x:.{precisao}f}".replace(".", ",").replace("-", "−")

    markup = []
    soma = 0
    for r in sorted(linhas, key=lambda r: -float(r["contribuicao_log"])):
        x = float(r["contribuicao_log"])
        a, b = float(r["antes"]), float(r["depois"])
        if not -2 <= x <= 5 or abs(x - 100 * log(b / a) / len(linhas)) > 1e-10:
            raise ValueError(
                f"Contribuição fora de escala ou divergente em {r['subsetor']}."
            )
        soma += x
        esquerda = 100 * (2 + min(0, x)) / 7
        largura = 100 * abs(x) / 7
        classe = "ganho" if x > 0 else "recuo"
        parcela = ("+" if x > 0 else "") + num(x, 2)
        markup.extend(
            [
                f'<tr class="{classe}"><th scope="row">{escape(r["subsetor"])}</th>',
                f"<td>{num(a)}</td><td>{num(b)}</td>",
                '<td class="grafico" aria-hidden="true"><div>',
                f'<i style="left:{esquerda:.4f}%;width:{largura:.4f}%"></i></div></td>',
                f"<td>{parcela}</td></tr>",
            ]
        )
    inicio, fim = real["ritmo"]["todos"]
    if abs(soma - 100 * log(fim / inicio)) > 1e-10:
        raise ValueError("As contribuições não recompõem o total da extensão.")
    return "".join(markup)


def figura_emprego():
    """Reúne as quatro séries com o mesmo trio de definições. Eixo de −5 a +20 p.p."""
    regras = json.loads((DOCS / "revisoes.json").read_text(encoding="utf-8"))["emprego"]
    grupos = {}
    for codigo, (a, b, _, *taxas) in regras.items():
        if (
            len(taxas) != 4
            or abs(a**2 - taxas[0] * taxas[1]) > 1e-10
            or abs(b**2 - taxas[2] * taxas[3]) > 1e-10
        ):
            raise ValueError(f"Taxas incompatíveis em {codigo}.")
        grupos.setdefault(codigo[::2], []).append((a, b))
    if len(grupos) != 8 or any(
        len(m) != 4 or len(set(m)) != 1 for m in grupos.values()
    ):
        raise ValueError("As escolhas de 2022 ou 2024 mudaram as médias.")

    def numero(v):
        return f"{v:+.2f}".replace(".", ",").replace("-", "−")

    nomes = {"A": "Ampla", "R": "Restrita"}
    markup = []
    for trio in sorted(grupos, key=lambda g: grupos[g][0][0] - grupos[g][0][1]):
        a, b = grupos[trio][0]
        x = 100 * (b - a)
        if not -5 <= x <= 20 or (x < 0) != (trio == "RAR"):
            raise ValueError(f"Mudança de ordem ou escala em {trio}.")
        cor = "ganho" if x > 0 else "recuo"
        markup.extend(
            [
                f'<tr class="{cor}"><th scope="row">{nomes[trio[0]]}</th>',
                f"<td>{nomes[trio[1]]}</td><td>{nomes[trio[2]]}</td>",
                f"<td>{numero(100 * (a - 1))}%</td><td>{numero(100 * (b - 1))}%</td>",
                '<td class="grafico" aria-hidden="true"><div>',
                f'<i style="left:{20 + 4 * min(x, 0):.4f}%;width:{4 * abs(x):.4f}%"></i></div></td>',
                f"<td>{numero(x)}</td></tr>",
            ]
        )
    return "".join(markup)


def imprimir(page, serie, plano):
    page.goto(TEXTO.as_uri())
    page.emulate_media(media="print")
    page.locator("#ritmos").evaluate("(e,s)=>e.innerHTML=s", figura_ritmo())
    page.locator("#empregos").evaluate("(e,s)=>e.innerHTML=s", figura_emprego())
    page.locator("#divisoes").evaluate("(e,s)=>e.innerHTML=s", figura_grupos())
    page.locator("#reguas").evaluate("(e,s)=>e.innerHTML=s", figura_rateio())
    page.locator("#serie").evaluate("(e,s)=>e.innerHTML=s", serie)
    page.locator("#geometria").evaluate("(e,s)=>e.innerHTML=s", plano)
    page.evaluate("document.fonts.ready")
    if not page.evaluate(
        'document.fonts.check("16px Geist") && document.fonts.check("12px Mono")'
    ):
        raise ValueError("Fontes ausentes.")
    expect(page.locator("section")).to_have_count(14)
    numeros = page.locator("footer > span:last-child")
    expect(numeros).to_have_count(14)
    for i, rotulo in enumerate(numeros.all_text_contents(), 1):
        if rotulo != f"{i:02} / 14":
            raise ValueError(f"Numeração incorreta na página {i}.")
    medidas = page.locator("section").evaluate_all("""els=>els.map(e=>{
      const a=e.querySelector('article').getBoundingClientRect()
      const f=e.querySelector('footer').getBoundingClientRect()
      const borda=e.getBoundingClientRect().bottom
      return [Math.floor(Math.min(f.top-a.bottom,borda-f.height-a.bottom-40)),e.scrollWidth-e.clientWidth]
    })""")
    print("Espaço antes dos rodapés, px:", [x for x, _ in medidas])
    if any(x < 12 or y > 0 for x, y in medidas):
        raise ValueError(f"Conteúdo fora da área reservada: {medidas}")
    if not page.locator("a").evaluate_all(
        'els=>els.every(e=>e.href.startsWith("https://"))'
    ):
        raise ValueError("Há links locais no documento.")
    return page.pdf(
        print_background=True, prefer_css_page_size=True, tagged=True, outline=True
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000/revisoes.html")
    parser.add_argument(
        "--chrome", action="store_true", help="Usar o Google Chrome instalado."
    )
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome" if args.chrome else None)
        page = browser.new_page(
            viewport={"width": 1200, "height": 630},
            locale="pt-BR",
            reduced_motion="reduce",
        )
        capa, serie, plano = figuras(page, args.url)
        pdf = imprimir(page, serie, plano)
        browser.close()
        (DOCS / "revisoes.png").write_bytes(capa)
        (DOCS / "revisoes.pdf").write_bytes(pdf)
        print(DOCS / "revisoes.pdf")
