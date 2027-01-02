"""Browser acceptance for a local generated dashboard; always intercept network."""
from pathlib import Path
import argparse
import json
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--html", required=True, type=Path)
    parser.add_argument("--screenshots", type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    if not __debug__:
        raise RuntimeError("Python optimisation is disabled for this acceptance")
    html = args.html.resolve(strict=True)
    findings = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=["--disable-background-networking"])
        for width, height in ((1280, 900), (360, 800)):
            context = browser.new_context(viewport={"width": width, "height": height},
                                          offline=True, service_workers="block")
            attempts = []
            def block(route):
                attempts.append(route.request.url.split(":", 1)[0])
                route.abort()
            context.route("http://**/*", block)
            context.route("https://**/*", block)
            page = context.new_page()
            errors = []
            page.on("pageerror", lambda _: errors.append("page_error"))
            page.goto(html.as_uri())
            assert page.locator("article.dept").count() == 42
            assert "Área excluida" in page.locator("#D13").inner_text()
            assert "No hay telemetría" in page.locator("#actividad").inner_text()
            assert page.locator("script, iframe, form, img, link[rel=stylesheet]").count() == 0
            assert page.locator("table caption").count() == page.locator("table").count()
            diagnostics = page.evaluate("""() => ({
              viewport: innerWidth, documentWidth: document.documentElement.scrollWidth,
              outside: Array.from(document.querySelectorAll('body *')).flatMap(el => {
                const r = el.getBoundingClientRect();
                return r.right > innerWidth + 1 ? [{
                  tag: el.tagName, id: el.id, class: typeof el.className === 'string' ? el.className : '',
                  right: Math.round(r.right), width: Math.round(r.width),
                  scrollWidth: el.scrollWidth, clientWidth: el.clientWidth
                }] : [];
              }).slice(0, 25)
            })""")
            print(json.dumps(diagnostics, sort_keys=True), flush=True)
            if args.screenshots:
                page.screenshot(path=str(args.screenshots / f"dashboard-{width}.png"))
                page.locator("#evidencia").scroll_into_view_if_needed()
                page.screenshot(path=str(args.screenshots / f"evidence-{width}.png"))
                page.evaluate("window.scrollTo(0,0)")
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth"), diagnostics
            page.keyboard.press("Tab")
            assert page.locator(":focus").get_attribute("href") == "#contenido"
            page.keyboard.press("Enter")
            assert page.evaluate("location.hash") == "#contenido"
            page.locator('nav a[href="#departamentos"]').click()
            assert page.evaluate("location.hash") == "#departamentos"
            assert not errors and not attempts
            findings.append({"viewport_width": width, "42_department_cards": True,
                             "excluded_department": True, "keyboard_skip": True,
                             "internal_navigation": True, "tables_captioned": True,
                             "no_horizontal_page_overflow": True, "external_attempts": len(attempts),
                             "page_errors": len(errors)})
            context.close()
        browser.close()
    print(json.dumps(findings, sort_keys=True))


if __name__ == "__main__":
    main()
