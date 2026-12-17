"""Exercise actual Folio endpoints with seeded data and a controllable calendar."""

import csv
import io
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from datetime import date, timedelta
from threading import Barrier

from library import connect

DECEMBER = date(2026, 12, 1)


class Unmet(Exception):
    """Stop a dependent scenario at the first failed expectation."""


def display(value):
    if isinstance(value, list):
        return ", ".join(map(display, value)) or "None"
    if isinstance(value, tuple):
        return " · ".join(map(display, value))
    if isinstance(value, bool):
        return "Yes" if value else "No"
    return str(value)


class Probe:
    def __init__(self, factory, path):
        self.factory, self.path = factory, path
        self.day = DECEMBER
        self.rows = []
        self.restart()

    def restart(self):
        self.app = self.factory(self.path, clock=lambda: self.day)
        self.app.testing = True
        self.staff = self.login()
        self.visitor = self.app.test_client()

    def login(self, role="admin"):
        client = self.app.test_client()
        client.post(
            "/action/login",
            data={"role": role, "pin": "4180" if role == "admin" else "4181"},
        )
        return client

    def expect(self, label, expected, actual):
        passed = actual == expected
        self.rows.append(
            {
                "label": label,
                "expected": display(expected),
                "actual": display(actual),
                "passed": passed,
            }
        )
        if not passed:
            raise Unmet(label)

    def sql(self, query):
        with closing(connect(self.path)) as db:
            return [tuple(r) for r in db.execute(query)]

    def scalar(self, query):
        return self.sql(query)[0][0]

    def snapshot(self):
        tables = ("book", "copy", "member", "loan", "reading", "reservation", "audit")
        with closing(connect(self.path)) as db:
            return {
                name: [
                    tuple(r) for r in db.execute(f"SELECT * FROM {name} ORDER BY id")
                ]
                for name in tables
            }

    def decision(self, action, **data):
        response = self.staff.post("/action/" + action, data=data)
        if response.status_code != 302:
            return f"HTTP {response.status_code}"
        with self.staff.session_transaction() as session:
            return session.pop("_flashes")[-1][1][0]

    def post(self, action, *, result="Saved", client=None, **data):
        client = client or self.staff
        response = client.post("/action/" + action, data=data)
        if response.status_code != 302:
            self.expect(action + " response", 302, response.status_code)
        with client.session_transaction() as session:
            message, details = session.pop("_flashes")[-1][1]
        if result != "Saved" or result != message:
            self.expect("Desk response to " + action, result, message)
        return details

    def search(self, term):
        return self.visitor.get("/api/catalog", query_string={"q": term}).get_json()

    def issue(self, copy, member=6, **kwargs):
        self.post("borrow", member=member, copy=copy, **kwargs)

    def give_back(self, copy):
        loan = next(
            row
            for row in self.staff.get("/api/loans").json
            if row["copy"] == copy and not row["returned"]
        )
        self.post("return", copy=copy, record=loan["id"])
        return loan["id"]

    def new_book(self):
        self.post(
            "new", title="Glass Rivers", author="Elara Fenwick", category="Fiction"
        )
        book = self.scalar("SELECT id FROM book WHERE title='Glass Rivers'")
        return book, self.scalar(f"SELECT id FROM copy WHERE book={book}")


def search(p):
    _, copy = p.new_book()
    match = p.search("Fenwick")[0]
    p.expect("Author search", "Glass Rivers", match["title"])
    p.expect("Free copies before issue", 1, match["available"])
    p.issue(copy)
    result = p.search("Fenwick")
    p.expect(
        "Same title after issue",
        [("Glass Rivers", 0)],
        [(b["title"], b["available"]) for b in result],
    )
    p.expect("Unrelated search results", 0, len(p.search("qztrvxyz")))


def reading(p):
    p.post("read", copy=2)
    p.expect("C2 during reading", 0, p.scalar("SELECT count(*) FROM loan WHERE copy=2"))
    p.issue(2, client=p.login(), result="Copy unavailable")
    p.post("finish", copy=2, record=p.scalar("SELECT id FROM reading WHERE copy=2"))
    p.expect("Free copies after reading", 2, p.search("Norman")[0]["available"])
    p.expect(
        "Loans or fees created for C2",
        0,
        p.scalar("SELECT count(*) FROM loan WHERE copy=2"),
    )


def register(p):
    first = p.post("register", name="Ada Noor", email="ada@example.org")
    second = p.post("register", name="Ada Noor", email="ada2@example.org")
    p.expect("Distinct card identifiers", "M7, M8", first + ", " + second)
    card = p.staff.get("/members").text
    p.expect(
        "Name and ID on the first card",
        True,
        "<h2>Ada Noor</h2>M7 · ada@example.org" in card,
    )
    p.issue(4, first)
    p.expect(
        "Borrower recorded for C4", 7, p.scalar("SELECT member FROM loan WHERE copy=4")
    )


def borrow(p):
    p.issue(4)
    p.expect(
        "Issued 1 Dec 2026 · due",
        "2026-12-15",
        p.scalar("SELECT due FROM loan WHERE copy=4"),
    )
    p.issue(4, 1, result="Copy unavailable")
    p.expect(
        "Open loans for C4",
        1,
        p.scalar("SELECT count(*) FROM loan WHERE copy=4 AND returned IS NULL"),
    )
    p.issue(2)
    p.issue(6)
    p.issue(8, result="Loan limit reached")
    p.expect(
        "M6 after a fourth attempt",
        3,
        p.scalar("SELECT count(*) FROM loan WHERE member=6 AND returned IS NULL"),
    )


def returns(p):
    p.issue(2)
    p.issue(4)
    p.expect(
        "Both loans due 15 Dec",
        2,
        p.scalar("SELECT count(*) FROM loan WHERE member=6 AND due='2026-12-15'"),
    )
    p.day = date(2026, 12, 15)
    p.give_back(2)
    p.expect("On time · EGP", 0, p.scalar("SELECT fine FROM loan WHERE copy=2"))
    p.day = date(2026, 12, 18)
    record = p.give_back(4)
    p.expect("Three days late · EGP", 6, p.scalar("SELECT fine FROM loan WHERE copy=4"))
    p.post("return", copy=4, record=record, result="Record not found")
    p.expect(
        "Total after duplicate return · EGP",
        6,
        p.scalar("SELECT sum(fine) FROM loan WHERE member=6"),
    )


def reserve(p):
    book, copy = p.new_book()
    p.issue(copy)
    for member in [1, 3]:
        p.post("reserve", member=member, book=book)
    p.give_back(copy)
    p.issue(copy, 3, result="Reserved for next member")
    p.issue(copy, 1)
    p.expect(
        "Priority borrower",
        1,
        p.scalar(f"SELECT member FROM loan WHERE copy={copy} AND returned IS NULL"),
    )
    p.expect(
        "Remaining queue",
        [(3,)],
        p.sql(f"SELECT member FROM reservation WHERE book={book} ORDER BY id"),
    )


def inventory(p):
    book, copy = p.new_book()
    p.post("add", book=book)
    p.expect(
        "Distinct copy IDs",
        2,
        p.scalar(f"SELECT count(DISTINCT id) FROM copy WHERE book={book}"),
    )
    p.issue(copy)
    result = p.search("Fenwick")
    p.expect("Matching titles", 1, len(result))
    p.expect(
        "Total and available", (2, 1), (result[0]["total"], result[0]["available"])
    )


def report(p):
    def count():
        return sum(not row["returned"] for row in p.staff.get("/api/loans").json)

    def export():
        text = p.staff.get("/export.csv").data.decode("utf-8-sig")
        return [r for r in csv.DictReader(io.StringIO(text)) if r["Copy"] == "4"]

    initial = count()
    p.expect("Initial open loans", 5, initial)
    p.issue(4)
    p.expect("After issue", initial + 1, count())
    p.expect("CSV borrower for C4", ["6"], [r["Member"] for r in export()])
    p.give_back(4)
    p.expect("After return", initial, count())
    p.expect(
        "CSV retains return date", ["2026-12-01"], [r["Returned"] for r in export()]
    )


def restart(p):
    p.issue(4)
    p.give_back(4)
    p.restart()
    result = [
        (row["member"], row["returned"])
        for row in p.staff.get("/api/loans").json
        if row["copy"] == 4
    ]
    p.expect("Reopened C4 loan · member and return date", [(6, "2026-12-01")], result)
    p.expect("SQLite integrity", "ok", p.scalar("PRAGMA integrity_check"))


def access(p):
    p.expect(
        "Visitor checkout",
        403,
        p.visitor.post("/action/borrow", data={"member": 6, "copy": 4}).status_code,
    )
    librarian = p.login("librarian")
    p.expect("Librarian desk", 200, librarian.get("/desk").status_code)
    p.expect("Librarian audit access", 403, librarian.get("/admin").status_code)
    p.expect("Librarian restore", 403, librarian.post("/action/restore").status_code)


def race(p):
    ready = Barrier(2, timeout=8)

    def submit(action):
        client = p.login()
        ready.wait()
        response = client.post("/action/" + action, data={"member": 6, "copy": 4})
        with client.session_transaction() as session:
            return response.status_code, session["_flashes"][-1][1][0]

    with ThreadPoolExecutor(max_workers=2) as pool:
        responses = sorted(pool.map(submit, ["read", "borrow"]))
    p.expect(
        "Simultaneous desk decisions",
        [(302, "Copy unavailable"), (302, "Saved")],
        responses,
    )
    p.expect(
        "Open uses of C4",
        1,
        p.scalar(
            "SELECT (SELECT count(*) FROM loan WHERE copy=4 AND returned IS NULL)+(SELECT count(*) FROM reading WHERE copy=4 AND finished IS NULL)"
        ),
    )


def language(p):
    english = {b["id"] for b in p.search("programming")}
    p.visitor.post("/action/lang")
    arabic = {b["id"] for b in p.search("برمجة")}
    p.expect("Clean Code in both searches", True, 3 in english & arabic)
    p.expect("Same set of book IDs", sorted(english), sorted(arabic))
    p.expect(
        "Right-to-left catalog", True, 'dir="rtl"' in p.visitor.get("/catalog").text
    )


def recovery(p):
    def records():
        return [
            p.sql("SELECT * FROM " + table + " ORDER BY id")
            for table in ("member", "loan")
        ]

    original = records()
    snapshot = p.staff.get("/backup").data
    p.post("register", name="Additional", email="new@example.org")
    p.issue(4)
    p.expect("Members and loans after changes", [7, 9], list(map(len, records())))
    p.post("restore", snapshot=(io.BytesIO(snapshot), "rehearsal.folio"), confirm="on")
    restored = records()
    p.expect("Restored members and loans", [6, 8], list(map(len, restored)))
    p.expect("Every original field matches", True, original == restored)


def change_policy(p, days):
    # Change only the disposable app, after committing the first loan.
    p.issue(2)
    p.app.config["LOAN_DAYS"] = days
    p.issue(4)
    due = DECEMBER + timedelta(days=days)
    p.expect(
        "C2 · original due date",
        "2026-12-15",
        p.scalar("SELECT due FROM loan WHERE copy=2"),
    )
    p.expect(
        "C4 · new due date", str(due), p.scalar("SELECT due FROM loan WHERE copy=4")
    )
    p.day = date(2026, 12, 18)
    for copy, expected in [(2, 6), (4, max(0, (p.day - due).days) * 2)]:
        p.give_back(copy)
        p.expect(
            f"C{copy} · fee on 18 Dec (EGP)",
            expected,
            p.scalar(f"SELECT fine FROM loan WHERE copy={copy}"),
        )


CHECKS = {
    "T01": search,
    "T02": reading,
    "T03": register,
    "T04": borrow,
    "T05": returns,
    "T06": reserve,
    "T07": inventory,
    "T08": report,
    "Q01": restart,
    "Q02": access,
    "Q03": race,
    "Q04": language,
    "Q05": recovery,
}
