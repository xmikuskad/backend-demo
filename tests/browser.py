"""Browser acceptance for the real, file:// offline entry point. No backend requests."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("DEMO_SCREENSHOTS", ROOT / "artifacts")).resolve()
OUT.mkdir(parents=True, exist_ok=True)

def capture(page, dims, state):
    page.screenshot(path=str(OUT / f"{dims}-{state}.png"), animations="disabled")

def open_feature(page, title):
    page.locator("#feature").click()
    page.get_by_role("button", name=title, exact=True).click()

def choose_scenario(page, title):
    page.locator("#scenario").click()
    box = page.get_by_role("searchbox", name="Find scenario")
    box.fill(title)
    page.locator("#overlay .pick").click()

def next_step(page, count=1):
    for _ in range(count):
        page.locator("#next").click()

def detail(page, index=0):
    page.locator(".current .step-main").nth(index).get_by_role("button", name="Step details").click()
    return page.locator("#overlay")

def dismiss(page):
    page.keyboard.press("Escape")
    expect(page.locator("#overlay")).not_to_be_visible()

with tempfile.TemporaryDirectory() as temp:
    local = Path(temp)
    subprocess.run(["node", str(ROOT / "tests" / "fixtures.cjs"), temp], check=True)
    subprocess.run(["node", str(ROOT / "tests" / "fixtures.cjs"), "--pages", str(local / "site")], check=True)
    with sync_playwright() as pw:
        exe = os.environ.get("CHROME_EXECUTABLE") or shutil.which("google-chrome")
        browser = pw.chromium.launch(**({"executable_path": exe} if exe else {}))
        for width, height in [(1440, 900), (1920, 1080)]:
            dims = f"{width}x{height}"
            page = browser.new_page(viewport={"width": width, "height": height}, reduced_motion="reduce")
            failures, requests = [], []
            page.on("pageerror", lambda error: failures.append(str(error)))
            page.on("request", lambda request: requests.append(request.url) if request.url.startswith(("http://", "https://")) else None)
            page.on("dialog", lambda dialog: (failures.append(dialog.message), dialog.dismiss()))
            page.goto((local / "demo.html").as_uri())
            expect(page.locator("#progress")).to_have_text("0 / 15")
            expect(page.locator("[data-step]")).to_have_count(0)
            expect(page.get_by_text("After final outcome", exact=True)).to_have_count(0)
            # At 16:9 this is a player, not a dashboard; page never acquires horizontal overflow.
            assert page.locator("#screen").bounding_box()["height"] >= height * .85
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
            for title in page.locator(".actor-header > strong").all():
                bounds = title.bounding_box()
                assert bounds and bounds["x"] < width and bounds["x"] + bounds["width"] <= width
            capture(page, dims, "01-start")
            page.locator("#scenario").click()
            expect(page.locator("#overlay .pick")).to_have_count(15)
            expect(page.get_by_role("heading", name="Standard flow · 4")).to_be_visible()
            capture(page, dims, "02-picker")
            page.get_by_role("button", name="Modified · 4").click()
            expect(page.locator("#overlay .pick")).to_have_count(4)
            page.get_by_role("searchbox", name="Find scenario").fill("Scenario 13")
            expect(page.locator("#overlay .pick")).to_have_count(1)
            page.locator("#overlay .pick").click()
            expect(page.locator("#scenario")).to_be_focused()
            expect(page.locator("#progress")).to_have_text("0 / 15")
            next_step(page)
            expect(page.locator("[data-step]")).to_have_count(2)
            expect(page.get_by_text("After final outcome", exact=True)).to_have_count(0)
            expect(page.get_by_text("Step-seven changed payload", exact=False)).to_have_count(0)
            capture(page, dims, "03-playback")
            fields = detail(page)
            expect(fields.get_by_role("button", name="Added · 24")).to_be_visible()
            expect(fields.get_by_role("button", name="Modified · 5")).to_be_visible()
            expect(fields.get_by_role("button", name="Removed · 3")).to_be_visible()
            capture(page, dims, "04-fields")
            fields.get_by_role("searchbox", name="Find field or path").fill("field[31]")
            expect(fields.get_by_text("request.nested.field[31]", exact=True).first).to_be_visible()
            expect(fields.get_by_text("Absent", exact=True).first).to_be_visible()
            fields.get_by_role("button", name="Collapse groups").click()
            assert not fields.locator("details").first.evaluate("(d) => d.open")
            fields.get_by_role("button", name="Expand groups").click()
            assert fields.locator("details").first.evaluate("(d) => d.open")
            dismiss(page)
            expect(page.locator(".current").first.get_by_role("button", name="Step details")).to_be_focused()
            expect(page.locator("#progress")).to_have_text("1 / 15")
            next_step(page, 4)
            mapping = detail(page)
            expect(mapping.get_by_text("request.override ?? customer.country", exact=True)).to_be_visible()
            expect(mapping.get_by_text("CZ", exact=True).first).to_be_visible()
            capture(page, dims, "06-mapping")
            dismiss(page)
            next_step(page)
            expect(page.locator(".current .choice.selected")).to_have_count(2)
            for choice in page.locator(".current .branch-choices").all():
                expect(choice.locator(".choice").first).to_have_class("choice selected")
            capture(page, dims, "05-nested-decision")
            expect(page.get_by_text("Leaf 12 only", exact=True)).to_have_count(0)
            page.locator(".current").first.get_by_role("button", name="Show branches").click()
            expect(page.locator(".graph-node").get_by_text("shared-merge", exact=True)).to_have_count(1)
            expect(page.locator(".graph-node").get_by_text("Leaf 12 only", exact=True)).to_have_count(1)
            capture(page, dims, "05-branch-overview")
            dismiss(page)
            expect(page.locator("#progress")).to_have_text("6 / 15")
            capture(page, dims, "08-complex-closed")
            page.locator("#end").click()
            expect(page.get_by_text("After final outcome", exact=True)).to_be_visible()
            page.locator("#reset").click()
            expect(page.locator("[data-step]")).to_have_count(0)
            assert page.locator("#viewport").evaluate("(el) => el.scrollTop") == 0
            page.locator("#play").click()
            page.wait_for_function("document.querySelector('#scrub').valueAsNumber >= 1")
            page.locator("#play").click()
            count = page.locator("#scrub").input_value()
            page.wait_for_timeout(975)
            assert page.locator("#scrub").input_value() == count
            page.locator("#play").click()
            page.wait_for_function("(old) => document.querySelector('#scrub').valueAsNumber > old", arg=int(count))
            choose_scenario(page, "Scenario 02")
            expect(page.locator("#progress")).to_have_text("0 / 15")
            expect(page.locator("#play")).to_have_accessible_name("Play")
            for _ in range(4):
                page.locator("#scrub").press("ArrowRight")
            expect(page.locator("[data-step]")).to_have_count(8)
            page.locator("#after").click()
            expect(page.locator("#progress")).to_have_text("0 / 15")
            page.locator("#zoom-in").click()
            assert float(page.locator("#diagram").evaluate("(el) => getComputedStyle(el).zoom")) > 1
            page.locator("#fit").click()
            assert float(page.locator("#diagram").evaluate("(el) => getComputedStyle(el).zoom")) >= .87
            if page.locator("#full").is_enabled():
                page.locator("#full").click()
                page.wait_for_function("Boolean(document.fullscreenElement)")
                page.locator("#full").click()
                page.wait_for_function("!document.fullscreenElement")
            open_feature(page, "Reordered and removed operations")
            next_step(page)
            expect(page.get_by_text("Removed integration", exact=True)).to_have_count(0)
            page.locator("#end").click()
            assert page.locator("[data-revision=before]").evaluate_all("(els) => els.map(el => el.dataset.step)") == ["a", "Removed integration", "b", "c"]
            assert page.locator("[data-revision=after]").evaluate_all("(els) => els.map(el => el.dataset.step)") == ["b", "a", "New downstream", "c"]
            expect(page.get_by_text("↕ c", exact=True)).to_have_count(0)
            capture(page, dims, "07-compare")
            open_feature(page, "New API")
            expect(page.locator("#after")).to_have_attribute("aria-pressed","true")
            page.locator("#before").click()
            expect(page.get_by_text("Not applicable · Illustrative outcome", exact=True)).to_be_visible()
            expect(page.locator("[data-step]")).to_have_count(0)
            page.locator("#after").click()
            next_step(page)
            expect(page.locator("[data-step]")).to_have_count(1)
            open_feature(page, "One field")
            next_step(page)
            expect(detail(page).get_by_text("request.single.name", exact=True).first).to_be_visible()
            dismiss(page)
            open_feature(page, "Mapping only")
            next_step(page)
            expect(detail(page).get_by_text("request.override ?? customer.country", exact=True)).to_be_visible()
            dismiss(page)
            open_feature(page, "Logic only")
            next_step(page)
            expect(page.get_by_text("Before check", exact=True)).to_be_visible()
            expect(page.get_by_text("After check", exact=True)).to_be_visible()
            expect(page.get_by_text("After decision outcome", exact=True)).to_be_visible()
            open_feature(page, "Unknown run")
            expect(page.get_by_text("Unknown · Illustrative outcome", exact=True)).to_have_count(2)
            open_feature(page, "Stress feature")
            page.locator("#scenario").click()
            expect(page.locator("#overlay .pick")).to_have_count(50)
            page.get_by_role("searchbox", name="Find scenario").fill("Scenario 50")
            page.locator("#overlay .pick").click()
            expect(page.locator("#progress")).to_have_text("0 / 100")
            expect(page.locator(".actor")).to_have_count(24)
            next_step(page)
            expanded=detail(page)
            expanded.get_by_role("searchbox", name="Find field or path").fill("field[99]")
            expect(expanded.get_by_text("request.nested.field[99]", exact=True).first).to_be_visible()
            expect(expanded.get_by_text("Unknown", exact=True).first).to_be_visible()
            dismiss(page)
            page.locator("#end").click()
            expect(page.locator("[data-step]")).to_have_count(200)
            expect(page.get_by_text("Compute fee", exact=True)).to_have_count(2)
            assert page.evaluate("document.documentElement.scrollWidth === innerWidth")
            assert page.locator("#viewport").evaluate("(el) => el.scrollWidth > el.clientWidth")
            page.goto((local / "hostile.html").as_uri())
            next_step(page)
            expect(page.get_by_text("</script><img src=x onerror=alert(1)>", exact=True)).to_be_visible()
            expect(page.locator("img")).to_have_count(0)
            for name in ("unsafe", "invalid", "badref"):
                page.goto((local / f"{name}.html").as_uri())
                label = "Neplatné dáta:" if name == "invalid" else "Invalid data:"
                expect(page.locator("#diagram .empty")).to_contain_text(label)
            page.goto((local / "site" / "index.html").as_uri())
            expect(page.locator("#progress")).to_have_text("0 / 15")
            assert not requests, requests
            assert not failures, failures
            page.close()
        # A smaller desktop viewport in dark mode catches density and keyboard regressions.
        page = browser.new_page(viewport={"width": 1280, "height": 720}, color_scheme="dark", reduced_motion="reduce")
        page.goto((local / "demo.html").as_uri())
        expect(page.get_by_text("Select Play or go to the next step.")).to_be_visible()
        expect(page.locator("#scenario")).to_have_accessible_name("Select scenario: Scenario 01")
        expect(page.locator("#play")).to_contain_text("Play")
        for title in page.locator(".actor-header > strong").all():
            bounds = title.bounding_box()
            assert bounds and bounds["x"] < 1280 and bounds["x"] + bounds["width"] <= 1280
        capture(page, "1280x720-dark", "01-start")
        page.locator("#viewport").focus()
        page.keyboard.press("Space")
        page.wait_for_function("document.querySelector('#scrub').valueAsNumber >= 1")
        expect(page.locator("#play")).to_contain_text("Pause")
        page.locator("#play").click()
        page.locator("#end").click()
        expect(page.locator("#scrub")).to_have_attribute("aria-valuetext", "Step 15 / 15")
        bottom = page.locator("#bottom").bounding_box()["y"]
        assert page.get_by_text("After final outcome", exact=True).bounding_box()["y"] < bottom
        capture(page, "1280x720-dark", "02-outcome")
        page.locator("#reset").click()
        open_feature(page, "Stress feature")
        expect(page.locator("#wide-hint")).to_be_visible()
        page.locator("#viewport").focus()
        page.keyboard.press("ArrowRight")
        page.wait_for_function("document.querySelector('#viewport').scrollLeft > 0")
        expect(page.locator("#progress")).to_have_text("0 / 100")
        choose_scenario(page, "Scenario 50")
        page.locator("#scenario").click()
        expect(page.get_by_role("searchbox", name="Find scenario")).to_be_focused()
        assert page.locator(".picker-items").evaluate("(el) => el.scrollTop > 0")
        box = page.get_by_role("searchbox", name="Find scenario").bounding_box()
        dialog_box = page.locator("#overlay").bounding_box()
        assert 0 <= box["y"] and box["y"] + box["height"] < 720
        assert dialog_box["y"] + dialog_box["height"] <= 720
        dismiss(page)
        expect(page.locator("#scenario")).to_be_focused()
        page.close()
        browser.close()
print(f"Passed functional offline browser tests and captured two viewport sizes: {OUT}")
