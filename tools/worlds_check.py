"""Check the illustrated Worlds view in Edge with a disposable library."""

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

    p.goto(url)
    p.wait_for_selector(".inspect.rendered", timeout=12000)

    def settle():
        p.evaluate(
            "() => new Promise(done=>requestAnimationFrame(()=>requestAnimationFrame(()=>done(true))))"
        )

    settle()
    snap("worlds")
    titles = [
        "Dune",
        "A Brief History of Time",
        "The Alchemist",
        "The Hobbit",
        "Atomic Habits",
        "Clean Code",
    ]
    for i, title in enumerate(titles):
        p.click(f".frames button:nth-child({i + 1})")
        assert p.inner_text(".introductions article:visible h1") == title
        assert p.get_attribute(".frames button[aria-pressed=true]", "title") == title
        p.wait_for_selector(f'canvas[data-title="{title}"]')
        settle()
        snap(f"world-{i}")
    p.keyboard.press("ArrowRight")
    p.click(".introductions article:visible .mark")
    p.wait_for_selector(".volume [data-save='2'][aria-pressed=true]")
    p.click(".read:visible")
    assert "Dune" in p.inner_text("dialog[open]")
    p.keyboard.press("Escape")
    p.click(".inspect")
    p.wait_for_selector(".world.closeup")
    settle()
    front = p.locator("canvas").first.screenshot()
    p.click(".turn")
    settle()
    snap("reverse")
    assert front != p.locator("canvas").first.screenshot()
    p.keyboard.press("Escape")
    p.wait_for_selector(".world.closeup", state="detached")
    p.mouse.move(840, 388)
    p.mouse.down()
    p.mouse.move(1000, 410, steps=6)
    p.mouse.up()
    settle()
    assert not p.is_visible(".world.closeup")
    snap("dragged")
    p.keyboard.press("/")
    p.wait_for_selector("input[type=search]:focus")
    p.goto(url + "/worlds")
    p.wait_for_selector(".inspect.rendered")
    for width, height in [
        (1280, 720),
        (1024, 768),
        (768, 1024),
        (390, 844),
        (360, 740),
        (320, 740),
    ]:
        p.set_viewport_size(dict(width=width, height=height))
        p.keyboard.press("ArrowRight")
        settle()
        assert p.evaluate("document.documentElement.scrollWidth") <= width
        if width <= 680:
            hint = p.locator(".turn").bounding_box()
            intro = p.locator(".introductions").bounding_box()
            assert hint["y"] + hint["height"] < intro["y"]
        snap(f"screen-{width}")
    p.click(".language")
    p.wait_for_selector("html[dir=rtl] .inspect.rendered")
    assert p.evaluate("document.documentElement.scrollWidth") <= 320
    snap("world-ar")
    p.add_init_script("""const original=HTMLCanvasElement.prototype.getContext;
    HTMLCanvasElement.prototype.getContext=function(type,...args){
    if(type.startsWith('webgl'))return null;
    return original.call(this,type,...args)}""")
    p.goto(url + "/worlds")
    p.click(".frames button:nth-child(2)")
    assert p.is_visible(".inspect .sheet1.col1.line0")
    assert not p.is_visible(".turn")
    snap("fallback")
    assert not errors, errors
    print(
        "Edge passed all six Worlds, details, bookmarks, zoom, flip, drag, search, English and Arabic layouts and WebGL fallback."
    )
    br.close()
    server.shutdown()
