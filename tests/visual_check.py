"""Verificação visual local; requer playwright instalado somente para desenvolvimento."""
from pathlib import Path
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "screenshots"
OUT.mkdir(exist_ok=True)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(executable_path=CHROME, headless=True, args=["--no-sandbox"])
    for label, viewport in (("desktop", {"width": 1440, "height": 900}), ("mobile", {"width": 390, "height": 844}), ("small-mobile", {"width": 320, "height": 700})):
        page = browser.new_page(viewport=viewport, device_scale_factor=1)
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto("http://127.0.0.1:8000/", wait_until="networkidle")
        page.wait_for_timeout(1100)
        assert page.locator('.login-story .eyebrow').evaluate('el => getComputedStyle(el).color') == 'rgb(231, 208, 167)'
        login_width = page.evaluate("document.documentElement.scrollWidth")
        assert login_width <= viewport["width"] + 1, f"Login overflow: {login_width}"
        page.screenshot(path=str(OUT / f"login-{label}.png"), full_page=True)
        page.get_by_role("button", name="Preencher acesso de Ana Beatriz").click()
        assert page.locator("#username").input_value() == "ana.beatriz"
        assert page.locator("#password").input_value() == "Carmel@2026"
        page.get_by_role("button", name="Entrar no meu painel").click()
        page.wait_for_url("**/painel")
        page.wait_for_timeout(1450)
        assert page.locator('.balance-card').evaluate('el => getComputedStyle(el).backgroundColor') == 'rgb(76, 52, 39)'
        sidebar_box = page.locator("#app-sidebar").bounding_box()
        if viewport["width"] > 850:
            assert 200 <= sidebar_box["width"] <= 230
            assert sidebar_box["x"] == 0
        page.screenshot(path=str(OUT / f"dashboard-{label}.png"), full_page=viewport["width"] <= 850)
        if viewport["width"] > 850:
            page.get_by_role("button", name="Recolher menu").click()
            assert page.locator("html").get_attribute("data-sidebar") == "collapsed"
            page.wait_for_timeout(350)
            assert 68 <= page.locator("#app-sidebar").bounding_box()["width"] <= 76
            page.screenshot(path=str(OUT / f"dashboard-collapsed-{label}.png"))
            page.reload(wait_until="networkidle")
            assert page.locator("html").get_attribute("data-sidebar") == "collapsed"
            page.get_by_role("button", name="Expandir menu").click()
        else:
            page.get_by_role("button", name="Abrir menu").click()
            assert page.locator("html").get_attribute("data-mobile-nav") == "open"
            page.wait_for_timeout(350)
            assert page.locator("#app-sidebar").bounding_box()["x"] == 0
            page.screenshot(path=str(OUT / f"dashboard-menu-{label}.png"))
            page.get_by_role("link", name="Movimentações").click()
            assert page.locator("html").get_attribute("data-mobile-nav") == "closed"
        page.get_by_role("button", name="Ativar modo escuro").click()
        assert page.locator("html").get_attribute("data-theme") == "dark"
        assert page.locator('body').evaluate('el => getComputedStyle(el).backgroundColor') == 'rgb(29, 29, 27)'
        assert page.evaluate("getComputedStyle(document.querySelector('h1')).fontFamily").startswith("Roboto")
        page.wait_for_timeout(950)
        page.screenshot(path=str(OUT / f"dashboard-dark-{label}.png"), full_page=viewport["width"] <= 850)
        page.reload(wait_until="networkidle")
        assert page.locator("html").get_attribute("data-theme") == "dark"
        page.get_by_role("button", name="30 dias").click()
        page.wait_for_timeout(350)
        assert page.get_by_text("Últimos 30 dias").count() == 1
        page.get_by_role("button", name="Simular atualização").click()
        page.wait_for_timeout(350)
        assert page.get_by_text("Consulta demonstrativa atualizada com sucesso.").count() == 1
        dimensions = page.evaluate("({ viewport: window.innerWidth, document: document.documentElement.scrollWidth, chart: !!window.Chart, lucide: !!window.lucide, htmx: !!window.htmx })")
        print(label, dimensions, "errors:", errors)
        assert dimensions["document"] <= dimensions["viewport"] + 1
        assert all(dimensions[name] for name in ("chart", "lucide", "htmx"))
        assert not errors
        page.get_by_role("button", name="Trocar perfil").click()
        page.wait_for_url("http://127.0.0.1:8000/")
        assert page.locator("html").get_attribute("data-theme") == "dark"
        page.screenshot(path=str(OUT / f"login-dark-{label}.png"), full_page=True)
        page.get_by_role("button", name="Ativar modo claro").click()
        assert page.locator("html").get_attribute("data-theme") == "light"
        page.close()
    reduced = browser.new_page(viewport={"width": 390, "height": 844}, reduced_motion="reduce")
    reduced.goto("http://127.0.0.1:8000/", wait_until="networkidle")
    assert reduced.locator('.story-copy h1').evaluate('el => getComputedStyle(el).animationName') == 'none'
    reduced.get_by_role("button", name="Preencher acesso de Ana Beatriz").click()
    reduced.get_by_role("button", name="Entrar no meu painel").click()
    reduced.wait_for_url("**/painel")
    reduced.wait_for_function("() => !!Chart.getChart(document.querySelector('#hours-chart'))")
    assert reduced.evaluate("Chart.getChart(document.querySelector('#hours-chart')).options.animation.duration") == 0
    reduced.close()
    browser.close()
