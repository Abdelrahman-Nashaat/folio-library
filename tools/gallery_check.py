"""Exercise the catalog at presentation and mobile widths with no external requests."""

import sys, threading, tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app import create_app
from playwright.sync_api import sync_playwright
from werkzeug.serving import make_server, WSGIRequestHandler


class Quiet(WSGIRequestHandler):
    def log(self, *args):
        pass


with tempfile.TemporaryDirectory() as folder, sync_playwright() as pw:
    server = make_server(
        "127.0.0.1",
        0,
        create_app(Path(folder) / "test.db"),
        request_handler=Quiet,
        threaded=True,
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    br = pw.chromium.launch(channel="msedge", headless=True)
    p = br.new_page(viewport={"width": 1440, "height": 1040}, reduced_motion="reduce")
    p.set_default_timeout(4500)
    url = f"http://127.0.0.1:{server.server_port}"
    errors = []
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.on(
        "request",
        lambda req: errors.append(req.url) if not req.url.startswith(url) else None,
    )
    p.on("response", lambda r: errors.append(r.url) if r.status >= 400 else None)
    Path(".qa").mkdir(exist_ok=True)

    def snap(name, full=False):
        p.evaluate("document.fonts.ready")
        p.screenshot(path=f".qa/{name}.png", full_page=full)

    p.goto(url + "/catalog")
    snap("catalog")
    snap("all", True)
    assert p.locator(".tile").count() == 24
    for i, name in enumerate(["observatory", "airship", "valley"]):
        p.click("[data-step='1']")
        assert name in p.locator(".shown").get_attribute("src")
        if i < 2:
            snap(name)
    p.click("#surprise")
    p.wait_for_selector("dialog.book-info[open]")
    p.keyboard.press("Escape")
    p.click(".volume [data-save='2']")
    p.wait_for_selector(".volume [data-save='2'][aria-pressed=true]")
    p.click('nav a[href*="shelf"]')
    assert p.locator(".volume").count() == 1
    p.click(".tile")
    snap("book")
    p.click("dialog[open] .mark")
    p.wait_for_selector(".empty", state="visible")
    p.keyboard.press("Escape")
    p.click("nav a[href='/catalog']")
    p.click("[data-layout=list]")
    assert p.is_visible(".shelf.list")
    p.keyboard.press("/")
    p.keyboard.type("Dune")
    p.keyboard.press("Enter")
    p.wait_for_selector(".compact")
    assert p.locator(".tile").count() == 1
    p.click("[data-layout=grid]")
    p.goto(url + "/catalog")
    p.locator("header .primary").click()
    snap("login")
    p.keyboard.press("Escape")
    for width in [1920, 1280, 1024, 850, 768, 540, 430, 390, 360, 320]:
        p.set_viewport_size({"width": width, "height": 844})
        assert p.evaluate("document.documentElement.scrollWidth") <= width, width
        if width in (390, 768, 1280):
            snap("w" + str(width))
    p.set_viewport_size({"width": 390, "height": 844})
    p.click(".tile")
    snap("phone-book")
    p.keyboard.press("Escape")
    p.click(".language")
    snap("arabic")
    p.set_viewport_size({"width": 1366, "height": 890})
    snap("rtl")
    p.click(".language")
    p.click("[aria-label=Theme]")
    snap("paper")
    p.click("[aria-label=Theme]")
    p.locator("header .primary").click()
    p.fill("[name=pin]", "4180")
    p.click("dialog[open] .primary")
    snap("signed")
    for route in ["desk", "members", "reports", "admin", "labels"]:
        p.goto(url + "/" + route)
        snap("view-" + route)
    assert not errors, errors
    br.close()
    server.shutdown()
    print(
        "Edge gallery passed: 24 covers, 3 scenes, shelf, search, list, dialog, 10 widths, roles and local assets."
    )
