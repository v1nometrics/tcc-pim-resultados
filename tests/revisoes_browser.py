"""Interação, recuperação, URL e alternativa sem JS da nota de pesquisa."""

import argparse
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect, sync_playwright


def ajustar(page):
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), page.url


def verificar(browser, raiz, largura):
    url = raiz + "revisoes.html"
    page = browser.new_page(
        viewport={"width": largura, "height": 820},
        locale="pt-BR",
        reduced_motion="reduce",
    )
    erros = []
    page.on("pageerror", lambda e: erros.append(str(e)))
    response = page.goto(url + "?lang=es")
    assert response.ok, f"Nota indisponível: {response.status}"
    expect(page.locator("h1")).to_contain_text("Couros")
    expect(page.locator("#setor option")).to_have_count(23)
    expect(page.locator("#de option")).to_have_count(33)
    expect(page.locator("#ate option")).to_have_count(33)
    expect(page.locator("#v-de")).to_have_text("22,95%")
    expect(page.locator("#v-ate")).to_have_text("100,00%")
    expect(page.locator("#mudanca")).to_contain_text("+77,05")
    expect(page.locator("#linha")).to_contain_text("4 de 4")
    expect(page.locator("#voltar")).to_have_attribute(
        "href", "https://v1torres.dev/es/lab/tcc-pim#revisoes"
    )
    expect(page.locator("#originais a")).to_have_count(8)
    ajustar(page)
    expect(page.locator("#serie i")).to_have_count(33)
    expect(page.locator("#percorrer")).to_have_attribute("aria-valuetext", "nov. 2024")
    page.locator("#percorrer").press("ArrowLeft")
    expect(page.locator("#ate")).to_have_value("2024-10")
    expect(page.locator("#v-ate")).to_have_text("22,95%")
    expect(page.locator("#mudanca")).to_contain_text("0,00")
    assert parse_qs(urlparse(page.url).query)["ate"] == ["2024-10"]
    page.locator("#percorrer").press("End")
    expect(page.locator("#ate")).to_have_value("2026-10")
    expect(page.locator("#v-ate")).to_have_text("100,00%")
    page.locator("#percorrer").press("Home")
    expect(page.locator("#ate")).to_have_value("2023-12")
    expect(page.locator("#v-ate")).to_have_text("22,38%")
    page.locator('[data-exemplo="couros"]').click()
    page.select_option("#setor", "Diversos")
    expect(page.locator("#linha")).to_contain_text("0 de 4")
    page.select_option("#de", "2026-05")
    page.select_option("#ate", "2026-06")
    expect(page.locator("#mudanca")).to_contain_text("+11,79")
    expect(page.locator("#linha")).to_contain_text("4 de 4")
    page.select_option("#modelo", "crs")
    expect(page.locator("#v-ate")).to_have_text("39,19%")
    page.locator("#link-edicoes").click()
    dados = parse_qs(urlparse(page.url).query)
    assert (
        dados["lang"] == ["es"]
        and dados["modelo"] == ["crs"]
        and dados["subsetor"] == ["Diversos"]
    )
    page.reload()
    expect(page.locator("#v-de")).to_have_text("35,18%")
    expect(page.locator("#setor")).to_have_value("Diversos")
    page.locator('[data-exemplo="couros"]').click()
    expect(page.locator("#v-de")).to_have_text("22,95%")
    expect(page.locator("#v-ate")).to_have_text("100,00%")
    page.locator("#antes-limiar").click()
    expect(page.locator("#v-sim")).to_have_text("26,56%")
    expect(page.locator("#folga")).to_contain_text("R$ 0,05")
    expect(page.locator("#folga")).to_contain_text("abaixo")
    page.locator("#deslocamento").press("ArrowRight")
    expect(page.locator("#v-sim")).to_have_text("100,00%")
    expect(page.locator("#delta")).to_contain_text("2.110.666")
    expect(page.locator("#folga")).to_contain_text("R$ 0,40")
    expect(page.locator("#folga")).to_contain_text("acima")
    page.locator("#deslocamento").press("End")
    expect(page.locator("#folga")).to_contain_text("4.712.226,29")
    ajustar(page)
    page.locator("#deslocamento").press("Home")
    expect(page.locator("#v-sim")).to_have_text("22,95%")
    page.locator("#depois-limiar").click()
    expect(page.locator("#v-sim")).to_have_text("100,00%")
    expect(page.locator("#grupo-rateio option")).to_have_count(24)
    expect(page.locator("#cota")).to_have_attribute("aria-valuetext", "100% do ICMS")
    expect(page.locator("#media-F")).to_have_text("91,31%")
    expect(page.locator("#media-I")).to_have_text("81,98%")
    expect(page.locator("#media-K")).to_have_text("75,79%")
    expect(page.locator("#fronteira-F")).to_contain_text("82 de 137")
    page.locator("#cota").press("Home")
    for chave in "FIK":
        expect(page.locator("#media-" + chave)).to_have_text("81,98%")
    page.locator("#cota").press("End")
    expect(page.locator("#media-F")).to_have_text("93,61%")
    page.select_option("#grupo-rateio", "Couros e Similares")
    page.locator("#cota").press("ArrowLeft")
    page.locator("#cota").press("ArrowLeft")
    expect(page.locator("#media-I")).to_have_text("45,41%")
    expect(page.locator("#media-K")).to_have_text("38,72%")
    expect(page.locator("#fronteira-F")).to_contain_text("5 de 5")
    assert parse_qs(urlparse(page.url).query)["rateio"] == ["Couros e Similares"]
    page.reload()
    expect(page.locator("#grupo-rateio")).to_have_value("Couros e Similares")
    expect(page.locator("#media-F")).to_have_text("100,00%")
    page.select_option("#grupo-rateio", "Isqueiros, Canetas e Barbeadores")
    ajustar(page)
    for experimento, capitulo in (
        ("grupos", "perfis"),
        ("rateio", "dados"),
        ("triagem", "conclusoes"),
        ("extensao", "produtividade"),
        ("produtividade", "produtividade"),
        ("prova-brinquedos", "metodo"),
    ):
        expect(page.locator(f"#{experimento} a.retornar")).to_have_attribute(
            "href", f"https://v1torres.dev/es/lab/tcc-pim#{capitulo}"
        )
    expect(page.locator("#excluir-a option")).to_have_count(23)
    expect(page.locator("#excluir-b option")).to_have_count(23)
    expect(page.locator("#excluir-a")).to_have_value("Brinquedos")
    expect(page.locator("#excluir-b")).to_have_value("Couros e Similares")
    expect(page.locator("#fixa-1")).to_have_text("+5,73%")
    expect(page.locator("#nova-2")).to_have_text("+1,38%")
    page.select_option("#excluir-b", "")
    expect(page.locator("#nova-2")).to_have_text("+4,92%")
    expect(page.locator("#contagem-pares")).to_contain_text("44")
    assert parse_qs(urlparse(page.url).query)["sem"] == ["Brinquedos"]
    page.reload()
    expect(page.locator("#excluir-b")).to_have_value("")
    expect(page.locator("#fixa-2")).to_have_text("+7,02%")
    page.select_option("#excluir-b", "Mecânico")
    expect(page.locator("#nova-1")).to_have_text("+7,30%")
    expect(page.locator("#nova-2")).to_have_text("+4,08%")
    expect(page.locator("#contagem-pares")).to_contain_text("42")
    page.select_option("#excluir-a", "Mecânico")
    expect(page.locator("#excluir-b")).to_have_value("")
    page.select_option("#excluir-b", "Brinquedos")
    expect(page.locator("#nova-2")).to_have_text("+4,08%")
    page.reload()
    expect(page.locator("#excluir-a")).to_have_value("Mecânico")
    expect(page.locator("#excluir-b")).to_have_value("Brinquedos")
    page.locator("#voltar-dupla").click()
    expect(page.locator("#excluir-a")).to_have_value("Brinquedos")
    expect(page.locator("#excluir-b")).to_have_value("Couros e Similares")
    ajustar(page)
    expect(page.locator("#dispensa")).to_have_text("2.979")
    expect(page.locator("#abertas")).to_have_text("214")
    expect(page.locator("#superam")).to_have_text("34")
    page.select_option("#escopo", "revistas")
    expect(page.locator("#dispensa")).to_have_text("1.898")
    page.select_option("#escopo", "2023")
    expect(page.locator("#abertas")).to_have_text("52")
    expect(page.locator("#superam")).to_have_text("6")
    page.select_option("#escopo", "todas")
    page.select_option("#corte", "0")
    expect(page.locator("#dispensa")).to_have_text("2.720")
    expect(page.locator("#superam")).to_have_text("335")
    page.reload()
    expect(page.locator("#corte")).to_have_value("0")
    expect(page.locator("#abertas")).to_have_text("473")
    page.locator('[data-cenario="000000"]').click()
    expect(page.locator("#indice")).to_have_text("0,990654")
    page.locator('[data-cenario="000011"]').click()
    expect(page.locator("#indice")).to_have_text("1,020132")
    expect(page.locator("#tipo-dados")).to_contain_text("Simulação")
    expect(page.locator("#trocas input:checked")).to_have_count(2)
    page.locator('[data-cenario="111111"]').click()
    expect(page.locator("#tipo-dados")).to_contain_text("Edição")
    expect(page.locator("#indice")).to_have_text("1,019448")
    page.locator("#trocas input").last.press("Space")
    expect(page.locator("#indice")).to_have_text("0,989818")
    page.reload()
    expect(page.locator("#indice")).to_have_text("0,989818")
    page.locator("#prova-brinquedos summary").click()
    expect(page.locator("#prova-brinquedos")).to_contain_text("382.162.367")
    ajustar(page)
    page.goto(url + "?lang=en&subsetor=Inválido&de=x&ate=y&modelo=xxx&cenario=999999")
    expect(page.locator("#v-de")).to_have_text("22,95%")
    expect(page.locator("#voltar")).to_have_attribute(
        "href", "https://v1torres.dev/lab/tcc-pim#revisoes"
    )
    page.locator("#painel").click()
    expect(page.locator("#value")).to_be_visible()
    assert parse_qs(urlparse(page.url).query)["lang"] == ["en"]
    page.goto(
        raiz + "?lang=en&base=arquivo&subsetor=Brinquedos&ano=2023&indicador=dea#dados"
    )
    expect(page.locator("#value")).to_have_text("1,000")
    expect(page.locator("#count")).to_have_text("6/23")
    page.locator("#base").select_option("verificada")
    expect(page.locator("#value")).to_have_text("0,863")
    expect(page.locator("#count")).to_have_text("5/23")
    page.locator("#base").select_option("arquivo")
    expect(page.locator("#value")).to_have_text("1,000")
    page.locator("nav .present").click()
    page.locator("#back").click()
    expect(page.locator("#base")).to_have_value("arquivo")
    expect(page.locator("#value")).to_have_text("1,000")
    expect(page.locator("#sector")).to_have_value("Brinquedos")
    ajustar(page)
    assert not erros, erros
    page.close()


def ida_e_volta_sem_aplicativo(browser, raiz):
    """Os dois links devem estar prontos mesmo se o aplicativo não carregar."""
    page = browser.new_page(viewport={"width": 390, "height": 780})
    for arquivo in ("apresentacao.js", "app.js"):
        page.route("**/" + arquivo + "*", lambda route: route.abort())
    filtros = "lang=en&indicador=dea&ano=2023&subsetor=Brinquedos&base=arquivo"
    page.goto(raiz + "apresentacao.html?" + filtros + "&extra=descartar#5")
    page.locator("#back").click()
    atual = urlparse(page.url)
    assert atual.fragment == "dados" and parse_qs(atual.query) == parse_qs(filtros), page.url
    page.locator("nav .present").click()
    assert parse_qs(urlparse(page.url).query) == parse_qs(filtros), page.url
    page.goto(raiz + "apresentacao.html?lang=fr&base=arquivo")
    page.locator("#back").click()
    assert parse_qs(urlparse(page.url).query) == {"base": ["arquivo"]}, page.url
    page.close()


def selecao(browser, raiz):
    url = raiz + "revisoes.html?lang=en#grupos"
    page = browser.new_page(viewport={"width": 320, "height": 780}, locale="pt-BR")
    baixas = []
    page.on(
        "request", lambda r: baixas.append(r.url) if "grupos.csv" in r.url else None
    )
    page.goto(url)
    expect(page.locator("#pares-seis select")).to_have_count(6)
    expect(page.locator("#ler-faixa")).to_have_attribute(
        "aria-valuetext", "0,26 a menos de 0,28 · 417 divisões"
    )
    page.locator("#ler-faixa").press("Home")
    expect(page.locator("#faixa-grupo")).to_have_text(
        "−0,16 a menos de −0,14 · 5 divisões"
    )
    page.locator("#ler-faixa").press("End")
    expect(page.locator("#faixa-grupo")).to_contain_text("4 divisões")
    page.locator("#ler-faixa").press("ArrowLeft")
    expect(page.locator("#faixa-grupo")).to_contain_text("2 divisões")
    expect(page.locator("#histograma i")).to_have_count(30)
    expect(page.locator("#diferenca-grupo")).to_have_text("0,2704")
    expect(page.locator("#total-grupo")).to_contain_text("786 de 54.264")
    expect(page.locator("#pares-seis select").first).to_have_value("03")
    for nome, valor in [
        ("maior", "0,4342"),
        ("menor", "−0,1456"),
        ("mediana", "0,0660"),
        ("estudo", "0,2704"),
    ]:
        page.locator(f'[data-grupo="{nome}"]').click()
        expect(page.locator("#diferenca-grupo")).to_have_text(valor)
        ajustar(page)
    assert not baixas
    page.locator("#pares-seis select").first.select_option("01")
    expect(page.locator("#diferenca-grupo")).to_have_text("0,2900", timeout=20000)
    expect(page.locator("#total-grupo")).to_contain_text("435 de 54.264")
    assert len(baixas) == 1
    assert parse_qs(urlparse(page.url).query)["seis"] == ["01-04-11-16-19-21"]
    assert parse_qs(urlparse(page.url).query)["lang"] == ["en"]
    page.reload()
    expect(page.locator("#diferenca-grupo")).to_have_text("0,2900", timeout=20000)
    expect(page.locator("#pares-seis select").first).to_have_value("01")
    expect(page.locator("#pares-seis select").last.locator("option")).to_have_count(16)
    page.locator("[data-grupo=estudo]").click()
    assert "seis" not in parse_qs(urlparse(page.url).query)
    page.route(
        "**/grupos.csv", lambda route: route.fulfill(body="seis,observado\n01,0")
    )
    page.goto(raiz + "revisoes.html?seis=01-04-11-16-19-21#grupos")
    expect(page.locator("#erro-grupo")).to_contain_text("não foi carregada")
    expect(page.locator("#diferenca-grupo")).to_have_text("0,2704")
    expect(page.locator("#v-de")).to_have_text("22,95%")
    page.unroute("**/grupos.csv")
    page.locator("#pares-seis select").first.select_option("01")
    expect(page.locator("#diferenca-grupo")).to_have_text("0,2900", timeout=20000)
    page.goto(raiz + "revisoes.html?seis=10-04-11-16-19-21#grupos")
    expect(page.locator("#diferenca-grupo")).to_have_text("0,2704")
    page.close()


def definicao_de_emprego(browser, raiz):
    page = browser.new_page(viewport={"width": 320, "height": 720}, locale="pt-BR")
    url = raiz + "revisoes.html?lang=es"
    page.goto(url + "&ocupacao=RRRRR#emprego")
    expect(page.locator("#escolha-emprego")).to_be_visible()
    anos = page.locator("#anos-emprego button")
    expect(anos).to_have_count(5)
    expect(page.locator("#ganho-inicial")).to_have_text("+4,44%")
    expect(page.locator("#ganho-final")).to_have_text("+10,75%")
    anos.nth(2).press("Space")
    expect(anos.nth(2)).to_have_attribute("aria-pressed", "true")
    expect(page.locator("#ganho-inicial")).to_have_text("+9,10%")
    expect(page.locator("#ganho-final")).to_have_text("+6,02%")
    expect(page.locator("#veredito-emprego")).to_contain_text("desacelera")
    params = parse_qs(urlparse(page.url).query)
    assert params["ocupacao"] == ["RRARR"] and params["lang"] == ["es"]
    page.reload()
    expect(page.locator("#ganho-inicial")).to_have_text("+9,10%")
    expect(page.locator("#m2022")).to_have_text("+10,19%")
    expect(page.locator("#m2023")).to_have_text("+8,02%")
    anos.nth(1).press("Enter")
    expect(page.locator("#ganho-inicial")).to_have_text("+9,10%")
    expect(page.locator("#m2022")).to_have_text("+20,79%")
    expect(page.locator("#m2023")).to_have_text("−1,47%")
    anos.nth(3).press("Enter")
    expect(page.locator("#ganho-final")).to_have_text("+6,02%")
    expect(page.locator("#m2024")).to_have_text("+19,02%")
    expect(page.locator("#m2025")).to_have_text("−5,56%")
    page.locator('[data-emprego="AAAAA"]').click()
    expect(page.locator("#ganho-final")).to_have_text("+10,45%")
    expect(page.locator("#veredito-emprego")).to_contain_text("acelera")
    ajustar(page)
    page.goto(url + "&ocupacao=XXXXX#emprego")
    expect(page.locator("#ganho-inicial")).to_have_text("+9,10%")
    page.close()


def falha(browser, raiz):
    url = raiz + "revisoes.html"
    for js in (True, False):
        page = browser.new_page(
            viewport={"width": 320, "height": 720}, java_script_enabled=js
        )
        if js:
            page.route("**/revisoes.json*", lambda route: route.fulfill(status=503))
        page.goto(url)
        expect(page.locator("#indisponivel")).to_be_visible()
        expect(page.locator("#escolha-emprego")).to_be_hidden()
        page.locator("#emprego summary").click()
        expect(page.locator("#emprego table")).to_contain_text("9,10%")
        ajustar(page)
        expect(page.locator("#comparador")).to_be_hidden()
        expect(page.locator("#indisponivel a[download]").first).to_be_visible()
        expect(page.locator("#indisponivel")).to_contain_text("22,95%")
        expect(page.locator("#indisponivel")).to_contain_text("100%")
        expect(page.locator("#resultado-chave")).to_contain_text("22,95%")
        expect(page.locator("#metodo")).to_contain_text("137")
        expect(page.locator("#grupos")).to_contain_text("54.264")
        expect(page.locator("#rateio")).to_contain_text("91,31%")
        expect(page.locator("#conta-rateio")).to_be_hidden()
        expect(page.locator("#extensao")).to_contain_text("253")
        expect(page.locator("#ritmo")).to_contain_text("+10,45%")
        expect(page.locator("#fixa-2")).to_have_text("+2,94%")
        expect(page.locator("#exclusoes")).to_be_hidden()
        ajustar(page)
        if js:
            page.unroute("**/revisoes.json*")
            page.locator("#recarregar").click()
            expect(page.locator("#v-de")).to_have_text("22,95%")
        page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("raiz")
    parser.add_argument("--chrome", action="store_true")
    parser.add_argument("--webkit", action="store_true")
    args = parser.parse_args()
    with sync_playwright() as pw:
        motor = pw.webkit if args.webkit else pw.chromium
        browser = motor.launch(channel="chrome" if args.chrome else None)
        definicao_de_emprego(browser, args.raiz)
        ida_e_volta_sem_aplicativo(browser, args.raiz)
        selecao(browser, args.raiz)
        for largura in [1340, 390, 320]:
            verificar(browser, args.raiz, largura)
            print(motor.name, largura, "OK")
        falha(browser, args.raiz)
        browser.close()
        print("Sem JS e erro de dados OK")
