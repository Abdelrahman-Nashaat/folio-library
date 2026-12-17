"""Open the standalone guide offline and reconcile its links with the submitted documents."""

import json
from pathlib import Path
from urllib.parse import urlsplit
import pymupdf
from playwright.sync_api import sync_playwright, expect

root = Path(__file__).resolve().parents[1]
records = json.loads((root / "docs/acceptance.json").read_text(encoding="utf8"))["runs"]
report = pymupdf.open(root / "docs/report/Folio.pdf")
atlas = pymupdf.open(root / "docs/uml/Folio.pdf")
checks = pymupdf.open(root / "docs/Acceptance.pdf")
out = root / ".qa"
out.mkdir(exist_ok=True)

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge", headless=True)
    ctx = browser.new_context(offline=True, viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.set_default_timeout(5500)
    errors = []
    ctx.on(
        "request", lambda r: errors.append(r.url) if r.url.startswith("http") else None
    )
    page.on("pageerror", lambda err: errors.append(str(err)))
    page.goto((root / "Folio.html").as_uri())
    page.evaluate("document.fonts.ready")
    page.screenshot(path=out / "guide-home.png")
    for url in page.locator("a[href]").evaluate_all(
        "els=>els.map(e=>e.getAttribute('href'))"
    ):
        path = urlsplit(url).path
        if path:
            assert (root / path).is_file(), url

    def visit(key):
        page.locator("#" + key).click()
        expect(page.locator("#" + key)).to_have_attribute("aria-current", "true")
        links = page.locator("#references a").evaluate_all(
            "els=>els.map(a=>a.getAttribute('href'))"
        )
        for url in links:
            path = urlsplit(url)
            assert (root / path.path).is_file(), url
            if path.fragment:
                document = {
                    "docs/report/Folio.pdf": report,
                    "docs/uml/Folio.pdf": atlas,
                    "docs/Acceptance.pdf": checks,
                }[path.path]
                assert 1 <= int(path.fragment.removeprefix("page=")) <= len(document)
        return links

    def preview(selector, n):
        frame = page.frame_locator(selector)
        expect(frame.locator("#pages option:checked")).to_have_count(1)
        expect(frame.locator("#pages")).to_have_js_property("selectedIndex", n - 1)
        assert frame.locator("#canvas text").count() > 2

    seen = set()
    assert page.locator(".entries a").count() == 19
    expected = [
        (2, [1, 2]),
        (4, [3]),
        (7, [4, 5, 6]),
        (8, [7]),
        (9, [8, 9]),
        (18, [17, 19]),
    ]
    for i, (p, diagrams) in enumerate(expected, 1):
        links = visit("phase" + str(i))
        assert (
            links[0] == f"docs/report/Folio.pdf#page={p}" and report[p - 1].get_text()
        )
        for n in diagrams:
            if len(diagrams) > 1:
                page.select_option("#models", str(n))
            preview("#viewer iframe", n)
            assert page.get_attribute("#edit", "href") == f"docs/uml/Edit.html?page={n}"
            seen.add(n)
    for case in records:
        code = case["id"]
        uc = "UC" + code[-2:] if case["iteration"] else code
        links = visit(uc)
        assert page.inner_text("#selection") == case["title"]
        assert links[0] == f"docs/report/Folio.pdf#page={case['report']}"
        assert code in report[case["report"] - 1].get_text()
        result = int(links[2].split("=")[1])
        assert code in checks[result - 1].get_text()
        if case["iteration"]:
            assert uc in checks[int(links[3].split("=")[1]) - 1].get_text()
            for n in (case["design"], case["analysis"]):
                page.select_option("#models", str(n))
                preview("#viewer iframe", n)
                assert uc in atlas[n - 1].get_text()
                assert (
                    page.get_attribute("#page", "href")
                    == f"docs/uml/Folio.pdf#page={n}"
                )
                assert (
                    page.get_attribute("#edit", "href")
                    == f"docs/uml/Edit.html?page={n}"
                )
                seen.add(n)
    assert seen == set(range(1, 26))
    visit("UC04")
    with page.expect_popup() as popup:
        page.click("#edit")
    editor = popup.value
    expect(editor.locator("#pages")).to_have_js_property("selectedIndex", 16)
    expect(editor.locator("#save")).to_be_visible()
    editor.close()
    for selector, fragment in [
        ("#references a:first-child", "report/Folio.pdf#page=13"),
        ("#references a:nth-child(3)", "Acceptance.pdf#page=1"),
    ]:
        with page.expect_popup() as popup:
            page.click(selector)
        target = popup.value
        assert target.url.endswith(fragment), target.url
        target.close()
    for w, h in [(1366, 658), (810, 860), (390, 844), (320, 640)]:
        page.set_viewport_size(dict(width=w, height=h))
        page.click('nav a[href="#cases"]')
        expect(page.locator("#UC04")).to_have_attribute("aria-current", "true")
        preview("#viewer iframe", 17)
        assert page.evaluate("document.documentElement.scrollWidth") <= w
        assert page.evaluate(
            "document.querySelector('#viewer').scrollWidth<=document.querySelector('#viewer').clientWidth"
        )
        page.screenshot(path=out / f"guide-checkout{w}.png")
        page.click(".enlarge")
        preview("dialog iframe", 17)
        page.keyboard.press("Escape")
        page.click('nav a[href="#phases"]')
        expect(page.locator("#phase1")).to_have_attribute("aria-current", "true")
    for film, seconds in (("Tour", 24), ("Worlds", 14)):
        page.click(f'[data-film="{film}"]')
        page.wait_for_function("()=>document.querySelector('video').currentTime>0.2")
        assert page.locator("video").evaluate("el=>el.duration") >= seconds
        page.click(".close")
        page.wait_for_function("()=>document.querySelector('video').paused")
    assert not errors, errors
    browser.close()
    print(
        "Offline guide passed in Edge from file URLs. Six phases, 13 test references, 25 UML previews, four responsive layouts and both videos verified."
    )
