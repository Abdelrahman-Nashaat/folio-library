"""Exercise the offline lab and the structural diagram editor in Microsoft Edge."""

import json
import sys
import tempfile
import threading
from pathlib import Path
from xml.etree import ElementTree

root = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(root), str(root / "vendor")]
from playwright.sync_api import sync_playwright
from werkzeug.serving import WSGIRequestHandler, make_server

from app import create_app


class Quiet(WSGIRequestHandler):
    def log(self, *args):
        pass


out = Path(".qa")
out.mkdir(exist_ok=True)
with tempfile.TemporaryDirectory() as temp, sync_playwright() as pw:
    server = make_server(
        "127.0.0.1",
        0,
        create_app(Path(temp) / "demo.db", rehearsal=True),
        request_handler=Quiet,
        threaded=True,
    )
    threading.Thread(target=server.serve_forever, daemon=True).start()
    url = f"http://127.0.0.1:{server.server_port}"
    browser = pw.chromium.launch(channel="msedge", headless=True)
    p = browser.new_page(
        viewport={"width": 1440, "height": 940}, reduced_motion="reduce"
    )
    p.set_default_timeout(8500)
    errors = []
    p.context.on(
        "page", lambda page: page.on("pageerror", lambda e: errors.append(str(e)))
    )
    p.on("pageerror", lambda e: errors.append(str(e)))
    p.context.on(
        "request",
        lambda r: (
            errors.append(r.url)
            if r.url.startswith("http") and not r.url.startswith(url + "/")
            else None
        ),
    )
    p.context.on(
        "response", lambda r: errors.append(r.url) if r.status >= 400 else None
    )

    def snap(name, full=False):
        p.evaluate("document.fonts.ready")
        p.screenshot(path=out / (name + ".png"), full_page=full)

    def tab(name):
        p.click(f'nav a[href="#{name}"]')
        p.wait_for_selector("#" + name + ":visible")

    def slider(name, value):
        p.locator("#" + name).evaluate(
            "(el,n)=>{el.value=n;el.dispatchEvent(new Event('input',{bubbles:true}))}",
            value,
        )

    p.context.request.post(url + "/action/login", form={"role": "admin", "pin": "4180"})
    p.goto(url + "/catalog")
    p.click(".practice summary")
    p.click('a[href="/lab"]')
    assert p.inner_text("#summary") == "0 of 13 tested"
    assert p.is_disabled("#export")
    p.click("#one")
    p.wait_for_selector("#observations[data-state=passed]")
    assert p.inner_text("#summary") == "1 of 13 tested"
    p.click("#run")
    p.wait_for_selector("#run:enabled", timeout=40000)
    assert p.inner_text("#counts") == "13 passed · 0 failed", p.inner_text("#counts")
    assert p.locator(".lamp[data-state=passed]").count() == 13
    with p.expect_download() as download:
        p.click("#export")
    result = out / "acceptance.json"
    download.value.save_as(result)
    runs = json.loads(result.read_text(encoding="utf8"))["runs"]
    assert len(runs) == 13 and all(r["passed"] for r in runs)
    count = sum(len(r["rows"]) for r in runs)
    assert count == 62
    print(
        f"13 isolated checks and {count} observations passed in Edge. JSON export verified."
    )
    p.click("#extension summary")
    p.wait_for_selector("#integrity[data-state=passed]")
    assert "Member suspended" in p.inner_text("#integrity")
    snap("lab-final", True)
    p.pdf(path=out / "Acceptance.pdf", prefer_css_page_size=True, print_background=True)
    for i in range(1, 9):
        p.click(f'.entry[data-id="T0{i}"]')
        p.wait_for_function(
            "key=>document.querySelector('#one span').textContent==='Run '+key",
            arg=f"T0{i}",
        )
        assert p.inner_text("#response") == runs[i - 1]["extension"]["response"]
        assert (
            p.locator("#integrity tr:last-child td:last-child").inner_text() == "None"
        )
        assert p.inner_text("#branch-state") == "Passed"
        for mode, number in [("design", 9 + 2 * i), ("analysis", 8 + 2 * i)]:
            p.click("#" + mode)
            p.wait_for_function(
                "n=>document.querySelector('#diagram').contentDocument?.querySelector('#pages')?.selectedIndex===n-1",
                arg=number,
            )
            assert p.get_attribute("#edit", "href").endswith("page=" + str(number))
    p.click('.entry[data-id="Q03"]')
    p.wait_for_selector("#model[hidden]", state="attached")
    assert p.is_hidden("#extension")
    assert "Simultaneous" in p.inner_text("#observations")
    tab("policy")
    p.click("#apply")
    p.wait_for_selector("#policy-result[data-state=passed]")
    assert "2026-12-22" in p.inner_text("#policy-result")
    snap("policy-final", True)
    slider("days", 1)
    assert not p.is_visible("#policy-result table")
    p.click("#apply")
    p.wait_for_selector("#policy-result[data-state=passed]")
    assert p.locator("#policy-result tr:last-child td:last-child").inner_text() == "32"
    tab("cost")
    assert p.inner_text("#net") == "EGP 25,000"
    assert p.inner_text("#minimum") == "9 per day"
    assert p.inner_text("#ratio") == "2.25"
    assert "40 seconds" in p.inner_text("#verdict")
    snap("cost-final", True)
    slider("seconds", 30)
    assert p.inner_text("#net") == "−EGP 5,000"
    slider("seconds", 0)
    assert (
        p.inner_text("#minimum") == "Unreachable"
        and p.inner_text("#payback") == "No payback"
    )
    p.click("#reset")
    assert p.inner_text("#payback") == "1.38 years"
    print("Loan policy, late fees and feasibility sensitivity passed.")
    tab("models")
    for n in range(1, 26):
        p.select_option("#model-list", str(n))
        p.wait_for_function(
            "n=>document.querySelector('#preview').contentDocument?.querySelector('#pages')?.selectedIndex===n-1",
            arg=n,
        )
        assert p.frame_locator("#preview").locator("#canvas text").count() > 2
    p.select_option("#model-list", "1")
    with p.expect_popup() as popup:
        p.click("#draw")
    editor = popup.value
    editor.wait_for_selector("#add")
    editor.click("#add")
    assert editor.locator(".insert").count() == 5
    editor.click('[aria-label="Insert action on connector 11"]')
    editor.fill("#labelText", "Check shelf")
    editor.click("#apply")
    added = '[data-cell="action-11"]'
    assert editor.text_content(added) == "Check shelf"
    editor.click("#undo")
    editor.click("#undo")
    assert editor.locator(added).count() == 0
    editor.click("#redo")
    editor.click("#redo")
    assert editor.text_content(added) == "Check shelf"
    editor.screenshot(path=out / "extension.png")
    with editor.expect_download() as edited:
        editor.click("#save")
    model = out / "edited.drawio"
    edited.value.save_as(model)
    diagrams = ElementTree.parse(model).getroot()
    assert len(diagrams) == 25
    assert diagrams[0].find('.//mxCell[@id="action-11"]').get("value") == "Check shelf"
    assert diagrams[0].find('.//mxCell[@id="out-11"]') is not None
    editor.close()
    p.goto(Path("docs/uml/Edit.html").resolve().as_uri())
    p.set_input_files("#openfile", model)
    p.wait_for_selector(added)
    assert p.text_content(added) == "Check shelf"
    print(
        "All 25 UML pages, 16 sequence links, offline edit, undo, redo, save and reopen passed."
    )
    p.goto(url + "/lab")
    for width in [1280, 768, 390, 320]:
        p.set_viewport_size({"width": width, "height": 850})
        for name in ["checks", "models", "policy", "cost"]:
            tab(name)
            assert p.evaluate("document.documentElement.scrollWidth") <= width, (
                width,
                name,
            )
    assert not errors, errors
    print("Lab widths 320–1440 passed with local assets.")
    browser.close()
    server.shutdown()
