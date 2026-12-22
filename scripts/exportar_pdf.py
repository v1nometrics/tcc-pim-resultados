"""Gera a capa de compartilhamento e as oito telas em PDF com o Chromium do Playwright."""

import argparse
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--chrome", action="store_true", help="Usar o Google Chrome instalado."
    )
    parser.add_argument("--url", default="http://127.0.0.1:8000/apresentacao.html")
    args = parser.parse_args()
    target = Path(__file__).resolve().parents[1] / "docs/pesquisa-pim.pdf"
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome" if args.chrome else None)
        page = browser.new_page(viewport={"width": 1280, "height": 720}, locale="pt-BR")
        page.goto(args.url)
        expect(page.locator("#profile i")).to_have_count(23)
        page.emulate_media(media="print")
        page.evaluate("document.fonts.ready")
        expect(page.locator("section:visible")).to_have_count(8)
        overflow = page.locator("section").evaluate_all(
            "els=>els.filter(e=>e.scrollWidth>1280 || e.scrollHeight>720).map(e=>e.id)"
        )
        if overflow:
            raise ValueError(f"Telas maiores que a página: {overflow}")
        page.locator("section").first.screenshot(path=target.with_name("apresentacao.png"))
        page.pdf(
            path=target,
            print_background=True,
            prefer_css_page_size=True,
            tagged=True,
            outline=True,
        )
        browser.close()
        print(target)
