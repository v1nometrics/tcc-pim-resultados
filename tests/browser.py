"""Verifica o painel servido localmente ou no GitHub Pages."""

import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect, sync_playwright

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome" if "--chrome" in sys.argv else None)
    for width in (1340, 390):
        page = browser.new_page(
            viewport={"width": width, "height": 920}, locale="pt-BR"
        )
        errors = []
        page.on("pageerror", lambda e, failures=errors: failures.append(str(e)))
        page.goto(sys.argv[1])
        expect(page.locator("#value")).to_have_text("173,47 bi")
        expect(page.locator(".row")).to_have_count(23)
        logo = page.locator("nav .logo")
        expect(logo).to_have_text("›v1_")
        expect(logo).to_have_attribute("href", "https://v1torres.dev/pt-BR")
        expect(logo).to_have_css("font-size", "18px" if width == 1340 else "17px")
        expect(logo.locator("i")).to_have_css("animation-name", "blink")
        expect(page.locator('link[rel="icon"]')).to_have_attribute("href", "icon.svg")
        page.emulate_media(reduced_motion="reduce")
        expect(logo.locator("i")).to_have_css("animation-name", "none")
        if "--capture" in sys.argv:
            page.evaluate("document.fonts.ready")
            page.evaluate("Promise.all(document.getAnimations().map(a=>a.finished))")
            page.screenshot(path=f"docs/painel-{width}.png")
        page.emulate_media(reduced_motion="no-preference")
        expect(page.locator(".line")).to_have_count(23)
        expect(page.locator("#score")).to_have_text("81,8%")
        expect(page.locator("#count")).to_have_text("6/23")
        page.locator(".line").filter(has_text="Eletroeletrônico").click()
        expect(page.locator("#sector")).to_have_value("Eletroeletrônico")
        expect(page.locator("#metric")).to_have_value("dea")
        page.select_option("#sector", "")
        expect(page.locator(".dot:enabled")).to_have_count(137)
        expect(page.locator("#metrics")).to_contain_text("0,138")
        expect(page.locator("#sample")).to_contain_text("sem 2020")
        page.locator("#pairGap").click()
        expect(page.locator("#metrics")).to_contain_text("0,341")
        page.select_option("#highlight", "Ótico")
        expect(page.locator(".dot.related:enabled")).to_have_count(6)
        expect(page.locator("#detail")).to_contain_text("TGR 0,383")
        dot = page.locator('.dot[tabindex="0"]')
        expect(dot).to_have_count(1)
        dot.focus()
        page.keyboard.press("Home")
        expect(page.locator("#detail")).to_contain_text("Ótico · 2018")
        page.keyboard.press("ArrowRight")
        expect(page.locator("#detail")).to_contain_text("Ótico · 2019")
        page.keyboard.press("End")
        expect(page.locator("#detail")).to_contain_text("Ótico · 2023")
        page.keyboard.press("Tab")
        expect(page.locator("#highlight")).to_be_focused()
        page.locator("#means").click()
        expect(dot).to_have_count(1)
        expect(page.locator(".dot.related:enabled")).to_have_count(1)
        page.locator('.legend button[data-g="0"]').click()
        expect(page.locator(".dot:enabled")).to_have_count(23)
        page.locator(".dot.g0:enabled").first.click()
        expect(page.locator("#detail")).to_contain_text("Brinquedos")
        page.locator("#annual").click()
        expect(page.locator(".dot:enabled")).to_have_count(137)
        page.locator("#artigo summary").click()
        page.locator(".scroll").focus()
        expect(page.locator(".scroll")).to_be_focused()
        expect(page.locator("#global tr")).to_have_count(9)
        expect(page.locator("#global tr").last).to_contain_text("1,016")
        expect(page.locator("#oldGrid .missing")).to_have_count(23)
        expect(page.locator("#newGrid i")).to_have_count(114)
        page.select_option("#period", "Capital intensivo")
        expect(page.locator("#reading")).to_contain_text("perda de 1,9%")
        page.select_option("#period", index=0)
        expect(page.locator("#parts .m")).to_contain_text("1,153")
        page.locator("#series button").first.click()
        expect(page.locator(".row")).to_have_count(22)
        page.select_option("#sector", "Couros e Similares")
        expect(page.locator("#value")).to_have_text("—")
        page.select_option("#metric", "malmquist")
        expect(page.locator(".row")).to_have_count(0)
        page.select_option("#year", "2023")
        page.select_option("#metric", "emprego")
        page.select_option("#sector", "")
        expect(page.locator("#value")).to_have_text("112.555")
        page.locator("#list summary").click()
        page.locator(".row").first.click()
        with page.expect_download() as dl:
            page.locator("#download").click()
        assert len(Path(dl.value.path()).read_text().splitlines()) == 7
        for metric in [
            "icms",
            "dea",
            "capex",
            "malmquist",
            "faturamento",
            "tgr",
            "interna",
            "escala",
            "crs",
            "malmquist_global",
        ]:
            page.select_option("#metric", metric)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        page.select_option("#sector", "")
        expect(page.locator("#value")).to_have_text("1,037")
        with page.expect_download() as dl:
            page.locator("#download").click()
        csv = Path(dl.value.path()).read_text(encoding="utf-8-sig").splitlines()
        assert len(csv) == 138 and "malmquist_global" in csv[0]
        page.select_option("#metric", "escala")
        page.select_option("#sector", "Eletroeletrônico")
        page.select_option("#year", "2020")
        page.context.grant_permissions(["clipboard-read", "clipboard-write"])
        page.locator("#copy").click()
        expect(page.locator("#feedback")).to_have_text("Copiado")
        url = page.evaluate("navigator.clipboard.readText()")
        assert parse_qs(urlparse(url).query) == {
            "ano": ["2020"],
            "indicador": ["escala"],
            "subsetor": ["Eletroeletrônico"],
        }
        page.goto(url)
        expect(page.locator("#value")).to_have_text("—")
        expect(page.locator(".row")).to_have_count(22)
        expect(page.locator("#ranking")).to_be_visible()
        page.locator("#fontes details").last.locator("summary").click()
        page.locator("#cite").click()
        expect(page.locator("#cite")).to_have_text("Copiado")
        assert "GOMES, Vinícius" in page.evaluate("navigator.clipboard.readText()")
        page.locator("nav .present").click()
        expect(page.locator("#profile i")).to_have_count(23)
        expect(page.locator("#prev")).to_be_disabled()
        page.locator("#next").click()
        expect(page.locator("#count")).to_have_text("02 / 08")
        page.keyboard.press("Home")
        for i in range(1, 9):
            expect(page.locator("section:visible")).to_have_count(1)
            expect(page.get_by_role("heading", level=1)).to_have_count(1)
            expect(page.locator("section.active")).to_have_id(str(i))
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            page.keyboard.press("ArrowRight")
        expect(page.locator("#next")).to_be_disabled()
        page.keyboard.press("ArrowLeft")
        expect(page.locator("section.active")).to_have_id("7")
        page.reload()
        expect(page.locator("section.active")).to_have_id("7")
        with page.expect_download() as dl:
            page.locator("nav a[download]").click()
        assert Path(dl.value.path()).read_bytes().startswith(b"%PDF-")
        page.locator("nav a").first.click()
        expect(page.locator("#value")).to_have_text("173,47 bi")
        assert not errors, errors
        page.route("**/painel.json", lambda route: route.fulfill(status=503))
        page.reload()
        expect(page.locator("#status")).to_contain_text("Não foi possível")
        page.unroute("**/painel.json")
        page.locator("#retry").click()
        expect(page.locator("#value")).to_have_text("173,47 bi")
        assert not errors, errors
        page.close()
        print(width, "OK")
    browser.close()
