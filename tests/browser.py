"""Verifica o painel servido localmente ou no GitHub Pages."""

import sys
from pathlib import Path
from playwright.sync_api import sync_playwright, expect

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="chrome" if "--chrome" in sys.argv else None)
    for width in (1340, 390):
        page = browser.new_page(
            viewport={"width": width, "height": 920}, locale="pt-BR"
        )
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(sys.argv[1])
        expect(page.locator("#value")).to_have_text("173,47 bi")
        expect(page.locator(".row")).to_have_count(23)
        if "--capture" in sys.argv:
            page.evaluate("document.fonts.ready")
            page.evaluate("Promise.all(document.getAnimations().map(a=>a.finished))")
            page.screenshot(path=f"docs/painel-{width}.png")
        expect(page.locator(".line")).to_have_count(23)
        expect(page.locator("#score")).to_have_text("81,8%")
        expect(page.locator("#count")).to_have_text("6/23")
        page.locator(".line").filter(has_text="Eletroeletrônico").click()
        expect(page.locator("#sector")).to_have_value("Eletroeletrônico")
        expect(page.locator("#metric")).to_have_value("dea")
        page.select_option("#sector", "")
        expect(page.locator(".dot:enabled")).to_have_count(137)
        page.locator("#means").click()
        expect(page.locator(".dot:enabled")).to_have_count(23)
        page.locator(".dot.g0:enabled").first.click()
        expect(page.locator("#detail")).to_contain_text("Brinquedos")
        page.locator("#annual").click()
        expect(page.locator(".dot:enabled")).to_have_count(137)
        expect(page.locator("#global tr")).to_have_count(6)
        expect(page.locator("#global tr").last).to_contain_text("1,016")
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
        page.locator(".row").first.click()
        with page.expect_download() as dl:
            page.locator("#download").click()
        assert len(Path(dl.value.path()).read_text().splitlines()) == 7
        for metric in ["icms", "dea", "capex", "malmquist", "faturamento"]:
            page.select_option("#metric", metric)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
        assert not errors, errors
        page.route("**/painel.json", lambda route: route.fulfill(status=503))
        page.reload()
        expect(page.locator("#status")).to_contain_text("Não foi possível")
        page.close()
        print(width, "OK")
    browser.close()
