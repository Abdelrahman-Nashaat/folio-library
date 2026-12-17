"""Capture the running rehearsal and original project documents in Edge."""

import html
import sys
import tempfile
import threading
from pathlib import Path

from narrate import ROOT, FILM, chapters

sys.path.insert(0, str(ROOT / "vendor"))
sys.path.insert(0, str(ROOT))
import pymupdf
from playwright.sync_api import sync_playwright
from werkzeug.serving import WSGIRequestHandler, make_server
from app import create_app


class Quiet(WSGIRequestHandler):
    def log(self, *args):
        pass


def documents():
    for key, file, pages in [
        ("uml", "uml/Folio.pdf", range(1, 26)),
        ("report", "report/Folio.pdf", [2, 3, 4, 5, 6, 7, 8, 9, 13, 18, 19]),
        ("proof", "Acceptance.pdf", [4]),
    ]:
        with pymupdf.open(ROOT / "docs" / file) as pdf:
            for i in pages:
                name = key if key == "proof" else key + str(i)
                page = pdf[i - 1]
                zoom = (
                    860 / page.rect.height if key == "uml" else 1040 / page.rect.width
                )
                page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom)).save(
                    FILM / (name + ".png")
                )


def capture(p, url, sections):
    def go(path):
        p.goto(url + path)

    def shot(name, anchor=None):
        if anchor:
            p.locator(anchor).first.evaluate(
                "e=>e.scrollIntoView({block:'center',behavior:'instant'})"
            )
        p.mouse.move(0, 0)
        p.evaluate("document.fonts.ready")
        p.wait_for_timeout(360)
        p.screenshot(path=FILM / (name + ".png"), animations="disabled")
        print(name, flush=True)

    if "discovery" in sections:
        go("/")
        p.wait_for_selector(".inspect.rendered")
        shot("world")
        p.keyboard.press("ArrowRight")
        p.wait_for_timeout(800)
        shot("world-b")
        p.click("nav [data-exhibit]")
        shot("gallery")
        p.keyboard.press("ArrowRight")
        shot("gallery-b")
        go("/catalog")
        p.fill("input[type=search]", "coding")
        p.wait_for_selector("#match-3")
        shot("search")
        p.click("#match-3")
        p.wait_for_selector("dialog[open] .related a")
        shot("detail")
        shot("detail-b", "dialog[open] .related")
        for b in (2, 4, 5):
            p.request.post(url + "/shelf/" + str(b))
        go("/?shelf=1")
        shot("shelf")
        p.click(".language")
        p.wait_for_selector("html[dir=rtl]")
        shot("arabic")
        p.click("[aria-label=Theme]")
        p.wait_for_selector("body.light")
        shot("arabic-b")
        p.context.clear_cookies()
    if "extra" in sections:
        go("/catalog?q=coding&category=Computing&available=1")
        shot("filter")
        go("/catalog?q=nonexistent")
        shot("filter-b")
    go("/catalog")
    p.click("header .primary")
    p.fill("[name=pin]", "4180")
    shot("login")
    p.click("#login .primary")
    p.wait_for_selector("header.staff")
    if "extra" in sections:
        go("/members")
        p.click(".directory .primary")
        p.fill("#register [name=name]", "Layla Amin")
        p.fill("#register [name=email]", "layla@example.org")
        p.click("#register .primary")
        p.wait_for_selector("[data-id=M7]")
        shot("registered")
        p.click("[data-id=M7] button")
        p.click("#m7 summary")
        shot("memberedit", "#m7 [name=email]")
        go("/catalog")
        p.get_by_text("Add book", exact=True).first.click()
        for field, value in [
            ("title", "Glass Rivers"),
            ("author", "Nora West"),
            ("category", "Fiction"),
            ("tags", "travel adventure"),
        ]:
            p.fill("#new [name=" + field + "]", value)
        shot("stock")
        p.click("#new .primary")
        p.wait_for_selector("#b25", state="attached")
        go("/catalog?q=Glass")
        p.locator(".tile").filter(has_text="Glass Rivers").first.click()
        p.eval_on_selector(
            '#b25 form[action="/action/add"]',
            "e=>{if(e.closest('details')) e.closest('details').open=true}",
        )
        p.click('#b25 form[action="/action/add"] button')
        p.wait_for_function("document.querySelectorAll('#b25 .unit').length===2")
        go("/catalog?q=Glass")
        p.locator(".tile").filter(has_text="Glass Rivers").first.click()
        shot("stocktwo", "#b25 .unit")
        go("/lab")
        p.click("#run")
        p.wait_for_selector("#run:enabled", timeout=40000)
        for test, name in [
            ("Q01", "persistence"),
            ("Q02", "roles"),
            ("Q04", "languagecheck"),
            ("Q05", "recovery"),
            ("T06", "priority"),
            ("T04", "duplicate"),
            ("T08", "exportdeny"),
        ]:
            p.click('.entry[data-id="' + test + '"]')
            if name in ("duplicate", "exportdeny"):
                p.eval_on_selector("#extension", "e=>e.open=true")
                shot(name, "#integrity")
            else:
                shot(name, "#observations")
    if "desk" in sections:
        go("/members")
        p.click(".directory .primary")
        p.fill("#register [name=name]", "Layla Amin")
        p.fill("#register [name=email]", "layla@example.org")
        shot("new")
        p.keyboard.press("Escape")
        p.click('.person[data-id="M6"] button')
        shot("card")
        go("/catalog#book-3")
        p.wait_for_selector("dialog[open]")
        shot("copies")
        shot("copies-b", "dialog[open] .unit")
        go("/labels")
        shot("labels")
        go("/desk?copy=C4&member=M6")
        shot("borrow")
        go("/demo")
        for name in ("issued-a", "issued", "returned"):
            p.wait_for_selector(".checkout-demo .inspect.rendered")
            shot(name)
            if name != "returned":
                p.click(".checkout-demo .read")
        go("/members")
        p.click('.person[data-id="M6"] button')
        p.eval_on_selector("dialog[open]", "d=>d.scrollTop=d.scrollHeight")
        shot("picks")
    if "operations" in sections:
        go("/desk")
        p.fill(".reading [name=copy]", "C2")
        shot("room", ".reading")
        p.click(".reading button")
        p.wait_for_selector('form[action="/action/finish"]')
        shot("room-b", ".reading")
        p.click('form[action="/action/finish"] button')
        go("/catalog")
        p.locator(".tile").filter(has_text="Dune").click()
        p.fill("dialog[open] input[name=member]", "M1")
        shot("reserve")
        p.click('dialog[open] form[action="/action/reserve"] button')
        go("/desk")
        p.select_option("#loan-status", "late")
        shot("late", ".loan:visible")
        p.click(".loan[data-status=late] button")
        p.click(".toast")
        shot("pickup", ".pickup")
        p.click(".pickup")
        shot("prepared", "input[name=member]")
        p.get_by_text("Check out", exact=True).first.click()
        p.wait_for_selector(".loan[data-copy=C3]")
        shot("fulfilled", ".loan[data-copy=C3]")
        (FILM / "loans.csv").write_bytes(p.request.get(url + "/export.csv").body())
        go("/reports")
        shot("report")
        p.select_option("#loan-status", "closed")
        p.fill("#loan-search", "Dune")
        shot("history", ".loan:visible")
        go("/admin")
        shot("admin")
    if "planning" in sections:
        p.goto((ROOT / "Folio.html").as_uri())
        shot("guide")
        shot("guide-b", "#phases")
        go("/lab")
        p.click('nav a[href="#cost"]')
        shot("cost")
        p.locator("#seconds").evaluate(
            "e=>{e.value=30;e.dispatchEvent(new Event('input',{bubbles:true}))}"
        )
        shot("costlow", "#net")
    if "editing" in sections:
        go("/lab/file/editor?page=1")
        p.wait_for_selector("#add")
        shot("editor")
        p.click("#add")
        shot("insert")
        p.click('[aria-label="Insert action on connector 11"]')
        p.fill("#labelText", "Check shelf")
        shot("rename")
        p.click("#apply")
        shot("applied")
        p.click("#undo")
        p.click("#undo")
        shot("undo")
        p.click("#redo")
        p.click("#redo")
        shot("undo-b")
        with p.expect_download() as edited:
            p.click("#save")
        model = FILM / "edited.drawio"
        edited.value.save_as(model)
        shot("saved")
        go("/lab/file/editor?page=1")
        p.set_input_files("#openfile", model)
        p.wait_for_selector('[data-cell="action-11"]')
        shot("reopened")
    if "lab" in sections:
        go("/lab")
        shot("lab")
        p.click('.entry[data-id="T04"]')
        shot("t04-a")
        p.click("#one")
        p.wait_for_selector("#observations[data-state=passed]")
        shot("t04", "#observations")
        p.click("#run")
        p.wait_for_selector("#run:enabled", timeout=40000)
        assert p.inner_text("#counts") == "13 passed · 0 failed"
        shot("all", "#counts")
        p.click('.entry[data-id="T05"]')
        p.click("#extension summary")
        shot("exception", "#integrity")
        p.click('.entry[data-id="Q03"]')
        shot("race", "#observations")
        p.click('nav a[href="#policy"]')
        shot("policy")
        p.click("#apply")
        p.wait_for_selector("#policy-result[data-state=passed]")
        shot("policyresult", "#policy-result")
        p.goto("about:blank")
        cards = ""
        for file, symbol in [
            ("app.py", "def create_app"),
            ("library.py", "def run"),
            ("catalog.py", "def rank"),
        ]:
            source = (ROOT / file).read_text(encoding="utf8")
            lines = source[source.index(symbol) :].splitlines()[:5]
            cards += (
                "<section><b>"
                + file
                + "</b><pre>"
                + html.escape("\n".join(lines))
                + "</pre></section>"
            )
        p.set_content(
            """<style>body{background:#122327;color:#ffeece;font:26px Georgia;margin:45px 120px}section{padding:16px 0;border-top:1px solid #41555a}pre{font:20px Consolas;color:#c4dfd9;margin:12px 0}h2{font-weight:400}b{color:#ebbf84}</style><h2>github.com/Abdelrahman-Nashaat/folio-library</h2>"""
            + cards
        )
        shot("code")


if __name__ == "__main__":
    sections = sys.argv[1:] or [*chapters, "extra"]
    if "models" in sections:
        documents()
    with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
        server = make_server(
            "127.0.0.1",
            0,
            create_app(Path(temp) / "film.db", rehearsal=True),
            request_handler=Quiet,
            threaded=True,
        )
        threading.Thread(target=server.serve_forever, daemon=True).start()
        browser = pw.chromium.launch(channel="msedge", headless=True)
        page = browser.new_page(
            viewport={"width": 1440, "height": 860}, reduced_motion="reduce"
        )
        page.set_default_timeout(9000)
        page.on("dialog", lambda d: d.accept())
        capture(page, f"http://127.0.0.1:{server.server_port}", sections)
        browser.close()
        server.shutdown()
