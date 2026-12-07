"""Exercise the stand-alone brainstorming page without a server or external assets."""
import os
from pathlib import Path
import shutil
import sys

from playwright.sync_api import expect, sync_playwright

entry = Path(sys.argv[1]).resolve().as_uri()
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
designs = [
    ("mapa", "Mapa toku", "Odkiaľ hodnota putuje?"),
    ("diff", "Technický diff", "Zmenil sa jeden riadok"),
    ("pribeh", "Príbeh zmeny", "Do účtu ide krajina z požiadavky."),
]

with sync_playwright() as pw:
    executable = os.environ.get("CHROME_EXECUTABLE") or shutil.which("google-chrome")
    browser = pw.chromium.launch(**({"executable_path": executable} if executable else {}))
    for width, height in [(1440, 900), (390, 844)]:
        page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
        errors, network = [], []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.on("request", lambda r: network.append(r.url) if r.url.startswith(("http://", "https://")) else None)
        page.goto(entry)
        for key, name, heading in designs:
            control = page.get_by_role("link", name=name)
            control.press("Enter")
            view = page.locator("#concept-" + key)
            expect(control).to_have_attribute("aria-current", "page")
            expect(view.get_by_role("heading", name=heading, exact=True)).to_be_visible()
            expect(page.locator(".concept:visible")).to_have_count(1)
            expect(view.locator('[data-bind="output"]')).to_have_text("CZ")
            assert abs(page.evaluate("window.scrollY")) < 3, "Switching layouts lost the controls"
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
            page.screenshot(path=str(out / f"{width}-{key}.png"), full_page=True)
            page.get_by_text("Bez prepisu", exact=True).click()
            expect(view.locator('[data-bind="output"]')).to_have_text("SK")
            expect(page.get_by_text("Výstup pred: SK. Výstup po: SK.", exact=True)).to_have_count(1)
            page.get_by_text("Prepis na CZ", exact=True).click()
        page.get_by_text("Bez prepisu", exact=True).click()
        page.get_by_role("link", name="Mapa toku").click()
        expect(page.locator('#concept-mapa [data-bind="output"]')).to_have_text("SK")
        page.goto(entry + "#diff")
        expect(page.locator("#concept-diff")).to_be_visible()
        expect(page.get_by_role("link", name="Pôvodné demo")).to_have_attribute("href", "../")
        assert not errors, errors
        assert not network, network
        page.close()
    browser.close()
