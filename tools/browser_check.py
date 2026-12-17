"""Run from the project root with Playwright and Microsoft Edge installed."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import tempfile
import threading

from app import create_app
from playwright.sync_api import sync_playwright
from werkzeug.serving import WSGIRequestHandler, make_server


class Quiet(WSGIRequestHandler):
    def log(self, *args):
        pass


with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
    server = make_server(
        "127.0.0.1",
        0,
        create_app(Path(temp) / "demo.db", rehearsal=True),
        request_handler=Quiet,
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    browser = pw.chromium.launch(channel="msedge", headless=True)
    p = browser.new_page(viewport={"width": 1366, "height": 900})
    p.set_default_timeout(4000)
    errors = []
    p.on("pageerror", lambda exc: errors.append(str(exc)))
    p.on("dialog", lambda d: d.accept())
    base = f"http://127.0.0.1:{server.server_port}"
    p.goto(base)
    Path(".qa").mkdir(exist_ok=True)
    p.screenshot(path=".qa/home.png")

    def click(s):
        p.get_by_text(s, exact=True).first.click()

    click("Staff sign in")
    p.fill("[name=pin]", "4180")
    click("Sign in")
    p.locator(".practice summary").click()
    click("Check out Clean Code to M6")
    assert p.locator("input[name=copy]").first.input_value() == "C4"
    assert p.locator("input[name=member]").first.input_value() == "M6"
    click("Members")
    p.locator(".person button").first.click()
    with p.expect_download() as member_png:
        p.locator("dialog[open] [data-qr]").click()
    member_png.value.save_as(".qa/member.png")
    p.pdf(path=".qa/card.pdf")
    p.keyboard.press("Escape")
    click("Catalog")
    click("Copy labels")
    p.wait_for_selector("#print-labels:enabled")
    p.pdf(path=".qa/labels.pdf", prefer_css_page_size=True)
    p.fill("#label-filter", "Clean Code")
    assert p.locator(".label:visible").count() == 2
    p.fill("#label-filter", "C1")
    assert p.locator(".label:visible").count() == 1
    p.pdf(path=".qa/filtered.pdf", prefer_css_page_size=True)
    with p.expect_download() as copy_png:
        p.locator(".label:visible button").click()
    copy_png.value.save_as(".qa/copy.png")
    click("Back to catalog")
    click("Circulation")
    assert not p.locator("input[name=copy]").first.input_value()
    for name, code in [("member", "M6"), ("copy", "C1")]:
        p.set_input_files("#upload", f".qa/{name}.png")
        p.wait_for_function(
            "code => document.querySelector('#status').textContent.includes(code)",
            arg=code,
        )
        assert p.locator(f"input[name={name}]").first.input_value() == code
    assert p.inner_text("#reader") == "Noor Ali"
    assert p.inner_text("#edition").startswith("The Design")
    click("Check out")
    assert "C1 · The Design" in p.inner_text("body")
    click("Members")
    p.locator(".person button").first.click()
    assert "C1 · The Design" in p.inner_text("dialog[open]")
    click("Issue to this member")
    assert p.locator("input[name=member]").first.input_value() == "M6"
    print("PNG labels and membership QR round trip passed")
    p.locator("form[action='/action/return']").filter(
        has=p.locator('input[name=copy][value="1"]')
    ).locator("button").click()
    assert "EGP 0" in p.inner_text(".toast")
    p.select_option("#loan-status", "late")
    assert p.locator(".loan:visible").count() == 1
    assert "Dune" in p.inner_text(".loan:visible")
    p.fill("#loan-search", "Clean")
    assert p.is_visible("#no-loans")
    p.fill("#loan-search", "Omar")
    assert p.locator(".loan:visible").count() == 1
    click("Catalog")
    p.locator(".tile").filter(has_text="Dune").click()
    p.fill("dialog[open] input[name=member]", "M1")
    p.locator("dialog[open] form[action='/action/reserve'] button").click()
    click("Circulation")
    p.locator(".loan[data-status=late] button").click()
    p.locator(".toast").click()
    p.screenshot(path=".qa/pickup.png")
    p.locator(".pickup").click()
    assert p.locator("input[name=member]").first.input_value() == "M1"
    assert p.locator("input[name=copy]").first.input_value() == "C3"
    click("Check out")
    assert not p.locator(".pickup").count()
    assert "M1 · Maya" in p.locator(".loan").filter(has_text="Dune").inner_text()
    print("Rehearsal, filters and queue pickup passed")
    click("Reports")
    p.select_option("#loan-status", "closed")
    p.fill("#loan-search", "Dune")
    assert p.locator(".loan:visible").count() == 1
    assert "10 EGP" in p.inner_text(".loan:visible")
    p.screenshot(path=".qa/reports.png")
    p.locator(".practice summary").click()
    click("Live checkout")
    for step, free in [(1, 1), (2, 0), (3, 1)]:
        p.wait_for_selector(".checkout-demo .inspect.rendered", timeout=12000)
        assert p.inner_text(".stock strong") == f"{free} / 2"
        assert p.inner_text("[aria-current=step] span") == f"0{step}"
        assert p.inner_text(".pair span:last-child").endswith("On loan")
        p.evaluate("document.fonts.ready")
        p.wait_for_timeout(700)
        p.screenshot(path=f".qa/live-{step}.png")
        if step < 3:
            p.click(".checkout-demo .read")
    p.click(".reel .trail")
    assert p.input_value("#loan-search") == "C4"
    assert p.locator(".loan:visible").count() == 1
    assert "M6" in p.inner_text(".loan:visible")
    assert p.is_visible(".loan[data-status=closed][data-copy=C4]")
    print("Live checkout, available copies and C4 history passed")
    p.get_by_label("Theme").click()
    assert p.locator("body").get_attribute("class") == "light"
    p.set_viewport_size({"width": 390, "height": 844})
    for lang in ["en", "ar"]:
        if lang == "ar":
            p.locator(".language").click()
        for route in [
            "catalog",
            "desk",
            "members",
            "reports",
            "admin",
            "labels",
            "demo",
        ]:
            p.goto(base + "/" + route)
            assert p.locator("html").get_attribute("lang") == lang
            width = p.evaluate("document.documentElement.scrollWidth")
            print(lang, route, width)
            assert width <= 390
            if route == "catalog":
                p.screenshot(path=".qa/mobile-" + lang + ".png")
            if route == "demo":
                p.wait_for_selector(".inspect.rendered", timeout=12000)
                p.wait_for_timeout(720)
                p.screenshot(path=".qa/live-" + lang + ".png")
        p.goto(base + "/catalog")
    assert not errors, errors
    print("Edge browser checks passed")
    browser.close()
    server.shutdown()
