"""Create the presentation's explanatory frames, using local project artwork."""

import csv
from html import escape
from pathlib import Path
from shutil import copyfile
from playwright.sync_api import sync_playwright

from narrate import ROOT, FILM

CARDS = {
    "intro": (
        "Folio",
        "Library management system",
        "Tanta University  ·  Faculty of Engineering",
        "Software Engineering  /  CCE 418",
    ),
    "problem": (
        "Can I take it home?",
        "Clean Code   /   Two physical copies",
        "C5   ·   Already on loan",
        "C4   ·   One more decision",
    ),
    "conflict": (
        "Who gets the last copy?",
        "A visitor wants to read inside the library.",
        "A member wants to take the book home.",
        "Another member may have first priority.",
    ),
    "scope": (
        "One desk, four roles",
        "Visitor   /   Discover and read on site",
        "Member   /   Borrow and reserve through staff",
        "Librarian   /   Manage records and circulation",
        "Administrator   /   Audit and recover",
    ),
    "route": (
        "Following a book",
        "01   /   Requirements and feasibility",
        "02   /   A live library demonstration",
        "03   /   UML and implementation",
        "04   /   Verification and change control",
    ),
    "elicitation": (
        "How do we find out?",
        "Observe a complete loan and return.",
        "Reconcile a paper entry with the shelf.",
        "Ask staff about overdue books and lost cards.",
    ),
    "stories": (
        "Eight user goals",
        "Find a book   ·   Read on site",
        "Register   ·   Borrow a copy",
        "Return a copy   ·   Join a queue",
        "Manage stock   ·   Review activity",
    ),
    "quality": (
        "Across every workflow",
        "Q01   /   Offline persistence",
        "Q02   /   Authorization",
        "Q03   /   Exclusive use of each copy",
        "Q04   /   Bilingual search",
        "Q05   /   Recoverable records",
    ),
    "iterations": (
        "Three increments",
        "Plan   /   Confirm scope, risks and cost",
        "01   /   Catalog, membership and inventory",
        "02   /   Reading, borrowing and returns",
        "03   /   Reservations and reports",
    ),
    "options": (
        "Choosing a system",
        "Paper   /   Separate ledgers",
        "Spreadsheet   /   Manual rule enforcement",
        "Existing package   /   Assess fit and migration",
        "Local prototype   /   One desk, offline use",
    ),
    "schedule": (
        "An 80-hour pilot",
        "24 hours   /   Scope and modeling",
        "40 hours   /   Implementation",
        "16 hours   /   Verification",
        "4 weeks at 20 hours per week",
    ),
    "benefit": (
        "120 hours per year",
        "20 transactions × 240 working days",
        "4,800 transactions × 1.5 minutes saved",
        "7,200 minutes ÷ 60 = 120 hours",
        "120 hours × EGP 75 = EGP 9,000",
    ),
    "payback": (
        "Payback in 1.38 years",
        "Five-year benefit   /   EGP 45,000",
        "Five-year cost   /   EGP 20,000",
        "Benefit to cost ratio   /   2.25",
        "EGP 9,500 ÷ (9,000 − 2,100) per year",
    ),
    "pilot": (
        "Measure before rollout",
        "Time a sample of real transactions.",
        "Keep a paper fallback during migration.",
        "Reconcile all entries before reopening.",
    ),
    "eligibility": (
        "Before lending C4",
        "Active member with fewer than 3 open loans",
        "No other open loan for this title by M6",
        "Copy available for home use",
        "No earlier reader waiting for pickup",
    ),
    "cohesion": (
        "One lending decision",
        "Keyboard   /   Camera   /   Uploaded QR",
        "Member ID + copy ID",
        "POST  /action/borrow",
        "Library.run  →  SQLite transaction",
    ),
    "results": (
        "Who gets the book?",
        "Free copy   /   Check the member and queue",
        "In use   /   Block the next checkout",
        "Returned   /   Give the first request priority",
        "13 checks passed   ·   62 observations",
    ),
    "modes": (
        "The hosted demo",
        "Temporary records per browser session",
        "Use fictional information only.",
        "Demo & videos   →   Reset demo",
    ),
    "offline": (
        "The offline edition",
        "Extract Folio-Offline.zip   /   Python 3.13",
        "Start.cmd   /   Keep records on this laptop",
        "Rehearse.cmd   /   Fresh practice data and lab",
        "Folio.html   /   Guide, videos and documents",
    ),
    "limits": (
        "Before real use",
        "Replace shared PINs with staff accounts.",
        "Review access, retention and privacy.",
        "Test recovery on a separate copy.",
        "Measure desk traffic and time saved.",
    ),
    "conclusion": (
        "Thank you",
        "Folio   /   Library management system",
        "8 use cases    ·    25 UML pages    ·    13 checks",
        "github.com/Abdelrahman-Nashaat/folio-library",
    ),
}
SNIPPETS = {
    "constraint": (
        "library.py",
        "CREATE UNIQUE INDEX IF NOT EXISTS single_loan",
        1,
        "At most one open loan per copy",
    ),
    "transaction": (
        "app.py",
        'with g.db:\n                    g.db.execute("BEGIN IMMEDIATE")',
        8,
        "One transaction per change",
    ),
    "ranking": (
        "catalog.py",
        "docs = [tokens(describe(b))",
        7,
        "Weight and normalize the terms",
    ),
    "cosine": ("catalog.py", "scores = []", 9, "Compare unseen titles"),
}


def frames(p):
    p.goto((ROOT / "Folio.html").as_uri())
    p.evaluate("document.body.replaceChildren()")
    p.add_style_tag(
        content="""
        body{background:#0b1416;color:#fff3dd}
        article{height:860px;padding:94px 100px;display:flex;flex-direction:column;justify-content:center}
        article div{font:700 19px Manrope;color:#f1c17d;letter-spacing:4px}
        article h1{font:500 88px/1 Archive;margin:42px 0 40px;max-width:none;letter-spacing:-2px}
        article p{font:500 30px Manrope;color:#edece5;margin:0 0 22px}
        pre{color:#b8e1d8;font:24px/1.6 Consolas;white-space:pre-wrap;overflow-wrap:anywhere;margin:0}
        table{background:#0c191bf2;font-size:23px;border-collapse:collapse}
        pre{background:#0c191bef;padding:25px}
        td, th{padding:18px 12px;text-align:left;border-bottom:1px solid #729e98}
        th{color:#f1c17d}
    """
    )

    def save(name, heading, content, art="observatory", kicker="FOLIO    /    CCE 418"):
        block = f"<article><div>{kicker}</div><h1>{heading}</h1>{content}</article>"
        p.evaluate(
            """([block, art])=>{
            document.body.innerHTML=block;
            const node=document.querySelector('article');
            node.style.background='linear-gradient(90deg,#081212 3%,#071211e8 42%,#08121244 100%), url(static/art/'+art+'.webp) center / cover';
        }""",
            [block, art],
        )
        p.evaluate("document.fonts.ready")
        assert p.evaluate("document.body.scrollHeight<=860"), name
        p.screenshot(path=FILM / (name + ".png"))

    for i, (name, (title, *points)) in enumerate(CARDS.items()):
        scene = ["observatory", "code", "valley", "moon", "gold", "shire"][i % 6]
        save(name, title, "".join("<p>" + escape(s) + "</p>" for s in points), scene)
    for name, (file, start, count, title) in SNIPPETS.items():
        text = (ROOT / file).read_text(encoding="utf8")
        lines = text[text.index(start) :].splitlines()[:count]
        if len(lines) > 1:
            indent = len(text[: text.index(start)].split("\n")[-1])
            lines[1:] = [l[indent:] for l in lines[1:]]
        code = "\n".join(lines).replace("single_loan ON", "single_loan\n    ON")
        save(
            name,
            title,
            "<pre>" + escape(code) + "</pre>",
            "code",
            "SOURCE    /    " + file,
        )
    with (FILM / "loans.csv").open(encoding="utf-8-sig") as stream:
        rows = list(csv.reader(stream))
    head = "".join("<th>" + c + "</th>" for c in rows[0])
    body = "".join(
        "<tr>" + "".join("<td>" + escape(c) + "</td>" for c in row) + "</tr>"
        for row in rows[1:]
        if row[-1] == "Dune"
    )
    save(
        "csv",
        "Two loans for copy C3",
        "<table><tr>" + head + "</tr>" + body + "</table>",
        "code",
        "EXPORT    /    loans.csv    /    Dune",
    )
    for key, source in [
        ("notation", "uml1"),
        ("actors", "uml4"),
        ("multiplicity", "uml8"),
        ("lifelines", "uml11"),
        ("worldview", "world-b"),
    ]:
        copyfile(FILM / (source + ".png"), FILM / (key + ".png"))


if __name__ == "__main__":
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="msedge", headless=True)
        frames(browser.new_page(viewport={"width": 1440, "height": 860}))
        browser.close()
