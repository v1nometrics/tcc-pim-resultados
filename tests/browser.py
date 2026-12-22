"""Verifica o painel servido localmente ou no GitHub Pages."""

import sys
from pathlib import Path
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect, sync_playwright

with sync_playwright() as pw:
    browser = (
        pw.webkit.launch()
        if "--webkit" in sys.argv
        else pw.chromium.launch(channel="chrome" if "--chrome" in sys.argv else None)
    )
    for width in (1340, 390):
        page = browser.new_page(
            viewport={"width": width, "height": 920}, locale="pt-BR"
        )
        errors = []
        page.on("pageerror", lambda e, failures=errors: failures.append(str(e)))
        # WebKit não concede clipboard-read via Playwright. Confira o texto
        # passado à API e mantenha o teste de leitura real no Chromium.
        if "--webkit" in sys.argv:
            page.add_init_script("""
                const write = navigator.clipboard.writeText.bind(navigator.clipboard);
                navigator.clipboard.writeText = async text => {
                    await write(text);
                    window.textoCopiado = text;
                };
            """)
            copiado = "window.textoCopiado"
        else:
            page.context.grant_permissions(["clipboard-read", "clipboard-write"])
            copiado = "navigator.clipboard.readText()"
        page.goto(sys.argv[1])
        expect(page.locator("#value")).to_have_text("173,47 bi")
        expect(page.locator(".row")).to_have_count(23)
        expect(page.locator("#files")).to_be_hidden()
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
        if width == 390:
            assert page.locator(".line").evaluate_all(
                "els => els.every(el => el.offsetHeight >= 36)"
            )
        expect(page.locator("#score")).to_have_text("81,7%")
        expect(page.locator("#count")).to_have_text("5/23")
        expect(page.locator("#base")).to_have_value("verificada")
        expect(page.locator("header a[href*='revisoes.html']").first).to_be_visible()
        page.locator(".line").filter(has_text="Eletroeletrônico").click()
        expect(page.locator("#sector")).to_have_value("Eletroeletrônico")
        expect(page.locator("#metric")).to_have_value("dea")
        page.select_option("#sector", "")
        # O painel consulta os dados; a narrativa fica no estudo do portfólio.
        study = "https://v1torres.dev/pt-BR/lab/tcc-pim"
        for removed in ("#comparar", "#clusters", "#artigo", "#leitura"):
            expect(page.locator(removed)).to_have_count(0)
        expect(page.locator(".index a")).to_have_count(3)
        expect(page.locator(".index a").last).to_have_attribute("href", study)
        expect(page.locator("header .intro p a")).to_have_attribute("href", study)
        for value, target in [
            ("dea", "eficiencia"),
            ("tgr", "perfis"),
            ("malmquist_global", "produtividade"),
            ("faturamento", "dados"),
        ]:
            page.select_option("#metric", value)
            expect(page.locator("#explain")).to_have_attribute("href", study + "#" + target)
        page.select_option("#metric", "dea")
        page.locator("#series button").first.click()
        expect(page.locator(".row")).to_have_count(22)
        expect(page.locator("#note")).to_contain_text("22 de 22 subsetores")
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
        expect(page.locator("#value")).to_have_text("1,038")
        with page.expect_download() as dl:
            page.locator("#download").click()
        csv = Path(dl.value.path()).read_text(encoding="utf-8-sig").splitlines()
        assert len(csv) == 138 and "malmquist_global" in csv[0]
        expect(page.locator("#versions")).to_be_visible()
        original = page.locator('[data-index="malmquist"]')
        expect(original.locator("small")).to_have_text("19 pares")
        global_index = page.locator('[data-index="malmquist_global"]')
        expect(global_index.locator("small")).to_have_text("23 pares")
        original.click()
        expect(page.locator("#metric")).to_have_value("malmquist")
        expect(page.locator("#note")).to_contain_text("91 dos 114")
        page.select_option("#year", "2018")
        expect(page.locator("#versions")).to_be_hidden()
        expect(page.locator("#note")).to_contain_text("primeiro intervalo")
        page.select_option("#year", "2019")
        page.select_option("#metric", "malmquist_global")
        expect(page.locator("#note")).to_contain_text("22 de 22 pares")
        page.select_option("#metric", "crs")
        page.select_option("#year", "2020")
        expect(page.locator("#note")).to_contain_text("23 de 23 subsetores")
        page.select_option("#year", "2023")
        page.select_option("#metric", "icms")
        page.select_option("#sector", "Madeireiro")
        expect(page.locator("#value")).to_have_text("0")
        expect(page.locator("#note")).to_contain_text("Zero observado")
        page.select_option("#metric", "escala")
        page.select_option("#sector", "Eletroeletrônico")
        page.select_option("#year", "2020")
        page.locator("#copy").click()
        expect(page.locator("#feedback")).to_have_text("Copiado")
        url = page.evaluate(copiado)
        assert parse_qs(urlparse(url).query) == {
            "ano": ["2020"],
            "indicador": ["escala"],
            "subsetor": ["Eletroeletrônico"],
        }
        page.goto(url)
        expect(page.locator("#value")).to_have_text("0,176")
        expect(page.locator(".row")).to_have_count(23)
        expect(page.locator("#ranking")).to_be_visible()
        page.locator("#fontes details").last.locator("summary").click()
        page.locator("#cite").click()
        expect(page.locator("#cite")).to_have_text("Copiado")
        assert "GOMES, Vinícius" in page.evaluate(copiado)
        page.locator("nav .present").click()
        expect(page.locator("#profile i")).to_have_count(23)
        expect(page.locator("#profile-note")).to_have_text(
            "Uma barra por subsetor · média de 81,7%"
        )
        expect(page.locator("#jump option")).to_have_count(8)
        if width == 1340 and page.evaluate("document.fullscreenEnabled"):
            page.locator("#full").click()
            page.wait_for_function("() => !!document.fullscreenElement")
            page.mouse.move(540, 430)
            expect(page.locator("nav")).to_have_css("opacity", "0")
            box = page.locator("section.active").bounding_box()
            assert abs(box["width"] / box["height"] - 16 / 9) < 0.01
            page.mouse.move(540, 20)
            page.locator("#full").click()
            page.wait_for_function("() => !document.fullscreenElement")
        page.select_option("#jump", "7")
        expect(page.locator("section.active")).to_have_id("8")
        page.select_option("#jump", "0")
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
        expect(page.locator("#sector")).to_have_value("Eletroeletrônico")
        expect(page.locator("#year")).to_have_value("2020")
        expect(page.locator("#metric")).to_have_value("escala")
        expect(page.locator("#value")).to_have_text("0,176")
        expect(page.locator("#note")).to_contain_text("14,5%")
        page.select_option("#base","arquivo")
        expect(page.locator("#value")).to_have_text("—")
        expect(page.locator("#note")).to_contain_text("13,8%")
        expect(page.locator(".row")).to_have_count(22)
        for lang, prefix in [("es", "/es"), ("en", ""), ("fr", "/pt-BR")]:
            page.goto(sys.argv[1] + "?lang=" + lang + "&indicador=tgr&ano=2021#dados")
            target = "https://v1torres.dev" + prefix + "/lab/tcc-pim#perfis"
            expect(page.locator("#explain")).to_have_attribute("href", target)
            page.locator("nav .present").click()
            expect(page.locator('a[href$="#perfis"]')).to_have_attribute("href", target)
            page.locator("#back").click()
            expect(page.locator("#explain")).to_have_attribute("href", target)
            expect(page.locator("#year")).to_have_value("2021")
        page.goto(sys.argv[1])
        expect(page.locator("#value")).to_have_text("173,47 bi")
        assert not errors, errors
        page.route("**/painel-verificado.json", lambda route: route.fulfill(status=503))
        page.reload()
        expect(page.locator("#status")).to_contain_text("Não foi possível")
        expect(page.locator("#files")).to_be_visible()
        expect(page.locator(".tools")).to_be_hidden()
        page.unroute("**/painel-verificado.json")
        page.locator("#retry").click()
        expect(page.locator("#value")).to_have_text("173,47 bi")
        expect(page.locator("#files")).to_be_hidden()
        page.route("**/painel-verificado.json", lambda route: route.fulfill(json=[]))
        page.locator("nav .present").click()
        expect(page.locator("#profile")).to_contain_text("Gráfico indisponível")
        expect(page.locator("#profile-note")).to_have_text(
            "Média dos 23 subsetores · 81,7%"
        )
        page.locator("#back").click()
        expect(page.locator("#retry")).to_be_visible()
        expect(page.locator("#files")).to_be_visible()
        assert not errors, errors
        page.close()

        # A consulta tem alternativas diretas mesmo em leitores sem JavaScript.
        reader = browser.new_page(
            viewport={"width": width, "height": 920}, java_script_enabled=False
        )

        def voltar_em_tres_idiomas():
            for idioma, pasta in (("pt-BR", "/pt-BR"), ("en", ""), ("es", "/es")):
                link = reader.locator(f'a[hreflang="{idioma}"]')
                expect(link).to_be_visible()
                expect(link).to_have_attribute("href", f"https://v1torres.dev{pasta}/lab/tcc-pim")

        reader.goto(sys.argv[1]+"?lang=es&base=arquivo#dados")
        voltar_em_tres_idiomas()
        expect(reader.locator("#base")).to_be_hidden()
        expect(reader.locator("#files")).to_contain_text("reestimação")
        expect(reader.locator('#files a[href="painel-verificado.json"]')).to_be_visible()
        assert reader.evaluate("document.documentElement.scrollWidth <= innerWidth")
        for selector in (".tools", "#status", "figcaption"):
            expect(reader.locator(selector)).to_be_hidden()
        for href in ("painel.json", "malmquist-global.csv", "pesquisa-pim.pdf"):
            expect(reader.locator(f'#files a[href="{href}"]')).to_be_visible()
        reader.locator("nav .present").click()
        voltar_em_tres_idiomas()
        expect(reader.locator("section:visible")).to_have_count(8)
        expect(reader.locator("nav button:visible, .picker:visible")).to_have_count(0)
        expect(reader.locator("section").last).to_contain_text("Política industrial")
        assert reader.evaluate("document.documentElement.scrollWidth <= innerWidth")
        reader.close()
        print(width, "OK")
    browser.close()
