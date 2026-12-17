"""Check gallery interactions and staff dashboards in Edge with a disposable library."""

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
    p = br.new_page(viewport={"width": 1440, "height": 850}, reduced_motion="reduce")
    p.set_default_timeout(8500)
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

    def width_check(width):
        p.evaluate("document.fonts.ready")
        assert p.evaluate("document.documentElement.scrollWidth") <= width, (
            p.url,
            width,
        )

    p.goto(url + "/catalog")
    query = "input[type=search]"
    p.fill(query, "doesnotmatchanything")
    p.wait_for_selector("#matches p")
    p.keyboard.press("Escape")
    assert not p.is_visible("#matches")
    p.fill(query, "coding")
    p.wait_for_selector("#matches .suggestion")
    p.keyboard.press("ArrowDown")
    snap("quick-search")
    p.keyboard.press("Enter")
    p.wait_for_selector(".book-info[open] .related a")
    next_id = (
        p.locator(".book-info[open] .related a")
        .first.get_attribute("href")
        .split("-")[-1]
    )
    p.locator(".book-info[open] .related a").first.click()
    assert p.is_visible("#b" + next_id)
    p.keyboard.press("Escape")
    p.fill(query, "Dune")
    p.click("#matches #match-2")
    p.wait_for_selector("#b2 .related a")
    snap("edition")
    p.keyboard.press("Escape")
    for book in (2, 4, 5):
        p.click(f'.volume [data-save="{book}"]')
        p.wait_for_selector(f'.volume [data-save="{book}"][aria-pressed=true]')
    p.click('nav a[href*="shelf"]')
    assert p.locator(".saved-stack button").count() == 3
    snap("shelf-preview")
    p.fill(query, "coding")
    p.wait_for_selector("#matches p")
    p.keyboard.press("Escape")
    p.fill(query, "")
    for count in (2, 1, 0):
        p.locator(".saved-stack button").first.click()
        p.click(".book-info[open] .mark")
        p.wait_for_function(
            "n=>document.querySelectorAll('.saved-stack button').length===n", arg=count
        )
        p.keyboard.press("Escape")
    assert p.is_visible(".empty")
    p.goto(url + "/catalog?q=Dune")
    p.click(".tile")
    p.locator(".book-info[open] .related a").first.click()
    p.wait_for_selector(".book-info[open]")
    assert p.inner_text(".book-info[open] h2") != "Dune"
    p.goto(url + "/catalog")
    p.click("header .primary")
    snap("staff-signin")
    p.click(".roles input[value=librarian]")
    p.fill("#pin", "4180")
    p.click("#reveal")
    assert p.get_attribute("#pin", "type") == "text"
    p.click("#login .primary")
    p.wait_for_selector("#pin-error")
    assert p.is_checked(".roles input[value=librarian]") and not p.input_value("#pin")
    p.fill("#pin", "4181")
    p.click("#login .primary")
    p.wait_for_selector("header.staff")
    assert not p.locator("nav a[href='/admin']").count()
    p.locator(".tile").filter(has_text="Clean Code").click()
    p.wait_for_selector(".book-info[open] .unit img")
    assert p.locator(".book-info[open] .unit").count() == 2
    assert "On loan" in p.inner_text(".book-info[open]")
    p.evaluate(
        "Promise.all([...document.querySelectorAll('.book-info[open] img')].map(img=>img.decode()))"
    )
    snap("edition-staff")
    p.keyboard.press("Escape")
    p.click("form[action='/action/logout'] button")
    p.goto(url + "/catalog")
    p.click(".language")
    p.click("[aria-label=Theme]")
    for width in (1366, 390, 320):
        p.set_viewport_size(dict(width=width, height=748))
        p.click("header .primary")
        snap("signin-rtl" + str(width))
        assert p.locator("#login").evaluate("d=>d.scrollWidth<=d.clientWidth")
        p.keyboard.press("Escape")
        p.locator(".tile").filter(has_text="Designing Data").click()
        p.wait_for_selector(".book-info[open] .related a")
        assert p.locator(".book-info[open]").evaluate("d=>d.scrollWidth<=d.clientWidth")
        snap("long-title-rtl" + str(width))
        p.keyboard.press("Escape")
    p.click("[aria-label=Theme]")
    p.click(".language")
    p.set_viewport_size(dict(width=1440, height=850))
    p.goto(url + "/catalog")
    print(
        "Quick search, recommendations, shelf, sign-in retry, staff copies and RTL title details passed"
    )
    p.click("nav [data-exhibit]")
    snap("gallery")
    titles = p.locator(".volume .byline strong").all_text_contents()
    assert len(titles) == 24
    for title in titles:
        assert p.inner_text("#exhibit h2") == title
        assert (
            p.locator(".binding[aria-current=true]").get_attribute("aria-label")
            == title
        )
        p.keyboard.press("ArrowRight")
    p.keyboard.press("End")
    assert p.inner_text("#index") == "24"
    p.keyboard.press("Home")
    p.mouse.move(720, 300)
    p.mouse.down()
    p.mouse.move(560, 300, steps=6)
    p.mouse.up()
    assert p.inner_text("#index") == "02"
    p.click("#open-title")
    assert titles[1] in p.inner_text(".book-info[open]")
    p.keyboard.press("Escape")
    p.click("#exhibit .mark")
    p.wait_for_selector("#exhibit .mark[aria-pressed=true]")
    p.click("#leave")
    p.click('nav a[href*="shelf"]')
    p.click("nav [data-exhibit]")
    assert p.is_disabled("#next-title")
    assert p.inner_text("#exhibit h2") == titles[1]
    p.click("#exhibit .mark")
    p.wait_for_selector(".empty")
    assert not p.is_visible("#exhibit")
    p.goto(url + "/catalog?q=Dune")
    p.click("nav [data-exhibit]")
    assert p.inner_text("#extent") == "01"
    p.click("#leave")
    print("Gallery passed for 24 jackets, drag, keyboard, details, shelf and search")

    for w, h in [(320, 568), (390, 844), (740, 380), (768, 844), (1366, 650)]:
        p.set_viewport_size(dict(width=w, height=h))
        p.goto(url + "/catalog")
        width_check(w)
        p.click("nav [data-exhibit]")
        p.click("#mix")
        assert p.inner_text("#index") != "01"
        for selector in ("#open-title", "#next-title", "#leave"):
            bounds = p.locator(selector).bounding_box()
            assert (
                bounds["y"] + bounds["height"] <= h
                and bounds["x"] + bounds["width"] <= w
            ), (selector, w, bounds)
        p.click("#leave")
        if w == 390:
            p.click(".language")
            p.click("nav [data-exhibit]")
            snap("gallery-phone")
            p.click("#leave")
            p.click(".language")

    p.locator("header .primary").click()
    p.fill("[name=pin]", "4180")
    p.click("dialog[open] .primary")
    p.click(".switch [data-exhibit]")
    assert p.inner_text("#extent") == "24"
    p.click("#leave")
    p.set_viewport_size(dict(width=1440, height=970))
    p.goto(url + "/members")
    snap("profiles")
    p.click('[data-group="late"]')
    assert p.locator(".person:visible").count() == 1
    assert "Omar" in p.inner_text(".person:visible")
    p.fill("#filter", "M6")
    assert p.is_visible("#no-people")
    p.click('[data-group="all"]')
    assert "Noor" in p.inner_text(".person:visible")
    p.fill("#filter", "")
    p.click('[data-group="borrowing"]')
    assert p.locator(".person:visible").count() == 5

    def inventory(expected):
        p.goto(url + "/reports")
        counts = [int(n) for n in p.locator(".key b").all_text_contents()]
        assert counts == expected and sum(counts) == int(
            p.inner_text(".ring strong")
        ), counts
        return [
            sum(
                map(
                    int,
                    p.locator(".week").evaluate_all(
                        "(els,key)=>els.map(el=>el.dataset[key])", key
                    ),
                )
            )
            for key in ("issued", "returned")
        ]

    assert inventory([35, 5, 0, 0]) == [8, 3]
    snap("insights")
    p.locator(".week").last.hover()
    assert p.locator("[role=tooltip]").last.is_visible()
    p.click(".monthly summary")
    assert (
        sum(
            int(n)
            for n in p.locator(".monthly meter").evaluate_all(
                "els=>els.map(el=>el.value)"
            )
        )
        == 8
    )
    p.goto(url + "/desk")
    p.fill(".issue [name=member]", "M6")
    p.fill(".issue [name=copy]", "C3")
    assert p.inner_text("#notice") == "On loan"
    p.fill(".issue [name=copy]", "C4")
    assert (
        p.inner_text("#edition") == "Clean Code"
        and p.inner_text("#reader") == "Noor Ali"
    )
    assert p.is_visible("#jacket .cover")
    snap("slip")
    p.click(".issue button.primary")
    assert inventory([34, 6, 0, 0]) == [9, 3]
    p.goto(url + "/desk")
    p.fill(".reading [name=copy]", "C2")
    p.click(".reading button")
    assert inventory([33, 6, 0, 1]) == [9, 3]
    p.goto(url + "/catalog?q=Dune")
    p.click(".tile")
    p.fill("dialog[open] input[name=member]", "M1")
    p.click("dialog[open] form[action='/action/reserve'] button")
    p.goto(url + "/desk")
    p.on("dialog", lambda d: d.accept())
    p.click('.loan[data-copy="C3"] button')
    assert inventory([33, 5, 1, 1]) == [9, 4]
    print("Member filters, checkout preview, reading, pickup and totals passed")
    p.click("[aria-label=Theme]")
    p.click(".language")
    for w in [1440, 768, 390, 320]:
        p.set_viewport_size(dict(width=w, height=900))
        for route in ["desk", "members", "reports", "admin"]:
            p.goto(url + "/" + route)
            width_check(w)
            if w in (390, 1440):
                snap("paper-" + route + str(w))
    assert not errors, errors
    br.close()
    server.shutdown()
    print(
        "Light theme and Arabic staff layouts passed at four widths with local assets"
    )
