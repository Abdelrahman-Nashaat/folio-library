"""Check the offline player, or pass the public origin to check streaming."""

import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
out = root / ".qa"
out.mkdir(exist_ok=True)
live = len(sys.argv) > 1
address = (
    sys.argv[1].rstrip("/") + "/videos.html"
    if live
    else (root / "videos.html").as_uri()
)

with sync_playwright() as pw:
    browser = pw.chromium.launch(channel="msedge", headless=True)
    page = browser.new_page(viewport={"width": 1440, "height": 960}, offline=not live)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(address, wait_until="domcontentloaded", timeout=60000)
    page.wait_for_function('document.querySelector("video").readyState >= 1')
    assert page.locator("#list a").count() == 13
    assert page.locator("#transcript button").count() == 122
    page.evaluate("document.fonts.ready")
    page.screenshot(path=out / "videos-desktop.png")
    page.click("summary")
    page.locator("#transcript button").last.click()
    page.wait_for_function(
        "document.querySelector('video').currentTime>1061.8 && !document.querySelector('video').paused"
    )
    page.click("summary")
    page.locator('#list a[href="#arabic"]').click()
    page.wait_for_function("document.querySelector('video').currentTime>.2")
    assert page.locator('#transcript [lang="ar"]').count() == 122
    assert page.locator("#jump option").count() == 11
    assert page.evaluate(
        "Math.abs(document.querySelector('video').duration-window.arabicFilm.duration)<.3"
    )
    page.select_option("#jump", index=10)
    page.wait_for_function(
        "document.querySelector('video').currentTime >= +document.querySelector('#jump option:last-child').value"
    )
    print("Arabic playback, 122 transcript cues and chapter seeking passed.")
    for i in range(1, 12):
        link = page.locator("#list a").nth(i + 1)
        link.click()
        page.wait_for_function("""() => {
            const player = document.querySelector('video');
            return player.currentTime > .1 && !player.paused && player.readyState >= 2;
        }""")
        assert page.evaluate(
            """i=>Math.abs(document.querySelector('video').duration-window.chapters[i].duration)<.3""",
            i - 1,
        )
        print(link.inner_text().replace("\n", " "), flush=True)
    page.locator("#list a").first.click()
    page.wait_for_function("document.querySelector('video').currentTime>.2")
    assert abs(page.evaluate("document.querySelector('video').duration") - 1075) < 0.3
    page.evaluate("document.querySelector('video').pause()")
    for w in (1024, 768, 390, 320):
        page.set_viewport_size({"width": w, "height": 860})
        assert page.evaluate("document.documentElement.scrollWidth") == w
        if w == 390:
            page.screenshot(path=out / "videos-mobile.png")
    assert not errors, errors
    print(
        "Playback, transcript seeking, full presentation, 11 chapters and responsive layouts passed."
    )
    browser.close()
