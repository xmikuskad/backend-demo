"""Smoke-test all 20 illustrative changes and the three views."""
import json
import shutil
import sys
from pathlib import Path
from playwright.sync_api import expect, sync_playwright

root = Path(sys.argv[1]).resolve()
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)
entry = (root / "brainstorm/20/index.html").as_uri()
with sync_playwright() as pw:
    chrome = shutil.which("google-chrome")
    browser = pw.chromium.launch(**({"executable_path": chrome} if chrome else {}))
    for width,height in [(1440,900),(1920,1080),(390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height})
        errors=[]
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto(entry)
        rows=json.loads(page.locator("#data").text_content())
        assert len(rows)==len(set(row[2] for row in rows))==20
        assert all(row[5]!=row[6] for row in rows)
        expect(page.get_by_role("button", name="Suma v centoch")).to_have_attribute("aria-pressed","true")
        expect(page.locator(".picker button")).to_have_count(20)
        page.get_by_role("button", name="Verzia správy").click()
        expect(page.locator(".map-detail")).to_contain_text("supportsV2 ? v2 : v1")
        expect(page.locator(".output")).to_contain_text("v2")
        page.get_by_role("button", name="Kanonická mena").click()
        page.evaluate("window.scrollTo(0,0)")
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(out / f"{width}-mapa.png"))
        page.get_by_role("link", name="Technický diff").click()
        expect(page.locator(".diff details")).to_have_count(20)
        page.locator("#group").select_option("Kontroly")
        expect(page.locator(".diff details")).to_have_count(5)
        page.get_by_role("searchbox").fill("riskBand")
        expect(page.locator(".diff details").first).to_be_visible()
        page.get_by_text("Riziková trieda",exact=True).click()
        expect(page.get_by_text("score >= 70 ? HIGH : STANDARD",exact=True)).to_be_visible()
        page.get_by_role("searchbox").fill("nonexistent")
        expect(page.get_by_text("Nenašli sa žiadne polia.",exact=True)).to_be_visible()
        page.get_by_role("searchbox").fill("")
        page.locator("#group").select_option("")
        expect(page.locator(".diff details")).to_have_count(20)
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(out / f"{width}-diff.png"))
        page.get_by_role("link", name="Príbeh zmeny").click()
        expect(page.locator(".story details")).to_have_count(4)
        expect(page.locator(".story li")).to_have_count(20)
        expect(page.locator(".story details[open]")).to_have_count(0)
        page.locator(".story summary").filter(has_text="Kontroly").click()
        expect(page.get_by_text("Režim overenia",exact=True)).to_be_visible()
        assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        page.screenshot(path=str(out / f"{width}-pribeh.png"))
        page.goto(entry+"#diff")
        expect(page.locator(".diff details")).to_have_count(20)
        assert not errors, errors
        page.close()
    browser.close()
