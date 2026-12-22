"""Gera o PDF A4 e a imagem social com as figuras do próprio experimento."""

import argparse
import json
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
    for i, (ed, (x, y)) in enumerate(zip(sorted(dados["valores"]), pontos, strict=True)):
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
        capa.evaluate("e=>Math.max(...Array.from(e.children,c=>c.getBoundingClientRect().bottom))")
        > 610
    ):
        raise ValueError("A capa ultrapassa a área segura da imagem.")
    imagem = page.screenshot()
    return (
        imagem,
        page.locator("#caminho").evaluate("e => e.outerHTML"),
        page.locator(".plane svg").evaluate("e => e.outerHTML"),
    )


def imprimir(page, serie, plano):
    page.goto(TEXTO.as_uri())
    page.emulate_media(media="print")
    page.locator("#serie").evaluate("(e,s)=>e.innerHTML=s", serie)
    page.locator("#geometria").evaluate("(e,s)=>e.innerHTML=s", plano)
    page.evaluate("document.fonts.ready")
    if not page.evaluate('document.fonts.check("16px Geist") && document.fonts.check("12px Mono")'):
        raise ValueError("Fontes ausentes.")
    expect(page.locator("section")).to_have_count(10)
    medidas = page.locator("section").evaluate_all("""els=>els.map(e=>{
      const a=e.querySelector('article').getBoundingClientRect()
      const f=e.querySelector('footer').getBoundingClientRect()
      const borda=e.getBoundingClientRect().bottom
      return [Math.floor(Math.min(f.top-a.bottom,borda-f.height-a.bottom-40)),e.scrollWidth-e.clientWidth]
    })""")
    print("Espaço antes dos rodapés, px:", [x for x, _ in medidas])
    if any(x < 12 or y > 0 for x, y in medidas):
        raise ValueError(f"Conteúdo fora da área reservada: {medidas}")
    if not page.locator("a").evaluate_all('els=>els.every(e=>e.href.startsWith("https://"))'):
        raise ValueError("Há links locais no documento.")
    return page.pdf(print_background=True, prefer_css_page_size=True, tagged=True, outline=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8000/revisoes.html")
    parser.add_argument("--chrome", action="store_true", help="Usar o Google Chrome instalado.")
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome" if args.chrome else None)
        page = browser.new_page(
            viewport={"width": 1200, "height": 630}, locale="pt-BR", reduced_motion="reduce"
        )
        capa, serie, plano = figuras(page, args.url)
        pdf = imprimir(page, serie, plano)
        browser.close()
        (DOCS / "revisoes.png").write_bytes(capa)
        (DOCS / "revisoes.pdf").write_bytes(pdf)
        print(DOCS / "revisoes.pdf")
