"""Run with python -B -m unittest -v. Never opens the user's database."""

import io
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta

from app import DAILY_FEE, DAYS, PAGES, Path, connect, create_app, date, launch_app


class Flows(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "db.sqlite"
        self.app = create_app(self.path)
        self.app.testing = True
        self.c = self.app.test_client()
        self.login(self.c)

    def login(self, c):
        c.post("/action/login", data={"role": "admin", "pin": "4180"})

    def sql(self, stmt):
        db = connect(self.path)
        try:
            return db.execute(stmt).fetchone()[0]
        finally:
            db.close()

    def act(self, action, **fields):
        if action in ("finish", "return") and "record" not in fields:
            table, end = (
                ("loan", "returned") if action == "return" else ("reading", "finished")
            )
            fields["record"] = self.sql(
                f"SELECT coalesce(max(id),0) FROM {table} WHERE copy={int(fields['copy'])} AND {end} IS NULL"
            )
        return self.c.post(
            "/action/" + action, data=fields, follow_redirects=True
        ).get_data(as_text=True)

    def test_checkout_demo_is_staff_only_and_temporary(self):
        self.assertEqual(self.c.get("/demo").status_code, 404)
        with launch_app(True) as app:
            c = app.test_client()
            self.assertEqual(c.get("/demo").status_code, 403)
            self.login(c)
            self.assertIn("Lend C4 to", c.get("/demo").text)
            c.post("/action/borrow", data=dict(copy=4, member=1))
            self.assertIn("View at circulation", c.get("/demo").text)
            self.assertNotIn("Return C4</button>", c.get("/demo").text)
            c.post(
                "/action/edit",
                data=dict(
                    book=3,
                    title="New title",
                    author="Name",
                    category="Computing",
                    tags="",
                ),
            )
            self.assertEqual(c.get("/demo").location, "/catalog")
        self.assertEqual(self.sql("SELECT count(*) FROM loan WHERE copy=4"), 0)

    def test_search_and_ranking(self):
        def lookup(**params):
            return self.c.get("/api/catalog", query_string=params).json

        self.assertEqual(len(lookup()), 24)
        self.assertEqual(lookup(q="Herbert")[0]["available"], 0)
        self.assertEqual(lookup(q="Dune", available=1), [])
        self.assertTrue(any(x["title"] == "Clean Code" for x in lookup(q="coding")))
        self.assertTrue(lookup(q="فضاء", category="Science"))
        self.assertIn("Cosmos", self.c.get("/members").text)

    def test_reading(self):
        self.act("read", copy="C2")
        self.assertIn("Copy unavailable", self.act("borrow", member=1, copy=2))
        self.act("finish", copy=2)
        self.assertIn("Saved", self.act("borrow", member=3, copy=2))
        self.assertIn("Copy unavailable", self.act("read", copy=2))

    def test_member(self):
        self.assertIn("M7", self.act("register", name="Ada", email="ada@example.org"))
        self.assertIn(
            "Duplicate entry", self.act("register", name="Ada", email="ADA@example.org")
        )
        self.act("edit_member", member=7, name="Ada B", email="ab@example.org")
        self.assertEqual(self.sql("select name from member where id=7"), "Ada B")
        self.act("toggle", member=7)
        self.assertIn("Member suspended", self.act("borrow", member=7, copy=2))
        self.assertTrue(self.c.get("/qr/M7").data.startswith(b"<svg"))

    def test_limit_and_due(self):
        for copy in [2, 4, 6]:
            self.assertIn("Saved", self.act("borrow", member="M6", copy=copy))
        self.assertEqual(
            self.sql("select due from loan where member=6 limit 1"),
            str(date.today() + timedelta(days=DAYS)),
        )
        self.assertIn("Loan limit reached", self.act("borrow", member=6, copy=8))

    def test_return(self):
        self.assertIn(f"EGP {5 * DAILY_FEE}", self.act("return", copy=3))
        self.assertIn("Record not found", self.act("return", copy=3))
        self.assertIn("EGP 0", self.act("return", copy=5))
        self.assertEqual(self.sql("select sum(fine) from loan"), 5 * DAILY_FEE)

    def test_priority(self):
        for m in [1, 3]:
            self.act("reserve", book=2, member=m)
        self.act("return", copy=3)
        self.assertIn("Reserved for next member", self.act("borrow", member=3, copy=3))
        self.assertIn("Saved", self.act("borrow", member=1, copy=3))
        self.assertEqual(self.sql("select member from reservation"), 3)
        self.act("cancel", reservation=2)
        self.assertEqual(self.sql("select count(*) from reservation"), 0)

    def test_shelf_is_private_to_browser(self):
        guest = self.app.test_client()
        self.assertEqual(guest.post("/shelf/2").json, {"saved": True})
        self.assertIn('id="b2"', guest.get("/?shelf=1").text)
        self.assertNotIn('id="b2"', self.c.get("/?shelf=1").text)
        self.assertEqual(guest.post("/shelf/2").json, {"saved": False})
        self.assertNotIn('id="b2"', guest.get("/?shelf=1").text)
        self.assertEqual(guest.post("/shelf/99999").status_code, 404)

    def test_preview_scope_and_artwork(self):
        guest = self.app.test_client()

        def lookup(**filters):
            return guest.get("/api/preview", query_string=filters).json

        self.assertEqual(lookup(q="Dune")[0]["art"], 0)
        self.assertEqual(lookup(q="Dune", available=1), [])
        self.assertEqual(lookup(q="Dune", category="Computing"), [])
        guest.post("/shelf/3")
        self.assertEqual([b["id"] for b in lookup(q="coding", shelf=1)], [3])
        self.assertEqual(self.c.get("/api/preview?shelf=1").json, [])
        self.act(
            "edit", book=3, title="Handbook", author="Editor", category="Computing"
        )
        self.assertIsNone(lookup(q="Handbook")[0]["art"])

    def test_related_titles(self):
        guest = self.app.test_client()
        books = guest.get("/api/preview?related=3").json
        self.assertEqual(len(books), 3)
        self.assertIn("Refactoring", [b["title"] for b in books])
        self.assertNotIn(3, [b["id"] for b in books])
        self.assertEqual(
            set(books[0]), {"id", "title", "author", "available", "reserved", "art"}
        )
        self.assertEqual(guest.get("/api/preview?related=missing").json, [])

    def test_jackets_follow_metadata(self):
        page = self.c.get("/").text
        self.assertEqual(page.count('class="cover sheet'), 48)
        self.act("edit", book=2, title="New Book", author="Someone", category="Fiction")
        page = self.c.get("/?q=Someone").text
        self.assertIn('class="cover custom', page)
        self.assertNotIn("On the desert planet", page)

    def test_stale_return_cannot_close_later_loan(self):
        self.act("borrow", member=6, copy=2)
        first = self.sql("select max(id) from loan")
        self.act("return", copy=2, record=first)
        self.act("borrow", member=2, copy=2)
        self.assertIn("Record changed", self.act("return", copy=2, record=first))
        self.assertEqual(
            self.sql("select member from loan where copy=2 and returned is null"), 2
        )
        self.assertEqual(
            self.sql("select count(*) from audit where action='return'"), 1
        )

    def test_stale_reading_cannot_finish_later_visit(self):
        self.act("read", copy=2)
        self.act("finish", copy=2, record=1)
        self.act("read", copy=2)
        self.assertIn("Record changed", self.act("finish", copy=2, record=1))
        self.assertEqual(self.sql("select id from reading where finished is null"), 2)

    def test_current_labels_only(self):
        self.assertEqual(self.app.test_client().get("/labels").status_code, 403)
        self.assertEqual(self.c.get("/labels").text.count('data-copy="'), 40)
        self.act("retire", copy=2)
        self.act("archive", book=24)
        sheet = self.c.get("/labels").text
        self.assertNotIn('data-copy="C2"', sheet)
        self.assertNotIn('data-copy="C40"', sheet)
        self.assertNotIn("Maya Adel", sheet)

    def test_member_summary(self):
        def card(member):
            return (
                self.c.get("/members")
                .text.split(f'<dialog id="m{member}">')[1]
                .split("</dialog>")[0]
            )

        self.assertIn("Estimated late fees · 10 EGP", card(2))
        self.assertNotIn("Estimated late fees", card(1))
        self.act("reserve", book=2, member=1)
        self.assertIn("Queue position 1", card(1))
        self.act("return", copy=3)
        self.assertIn("Ready for pickup", card(1))
        self.assertNotIn("Estimated late fees", card(2))
        self.assertIn("Dune", card(2))

    def test_rehearsal_isolation(self):
        self.act("read", copy=2)
        for _ in range(2):
            with launch_app(True) as demo:
                self.assertNotEqual(demo.secret_key, self.app.secret_key)
                self.assertNotEqual(
                    demo.config["SESSION_COOKIE_NAME"],
                    self.app.config["SESSION_COOKIE_NAME"],
                )
                client = demo.test_client()
                self.login(client)
                self.assertIn("Rehearsal", client.get("/").text)
                self.assertEqual(client.get("/api/catalog").json[0]["available"], 2)
                client.post("/action/borrow", data={"member": 6, "copy": 2})
                self.assertEqual(client.get("/api/catalog").json[0]["available"], 1)
        self.assertNotIn("Rehearsal", self.c.get("/").text)
        self.assertEqual(
            self.sql("select count(*) from reading where finished is null"), 1
        )
        self.assertEqual(self.sql("select count(*) from loan where copy=2"), 0)

    def test_held_copy_visibility(self):
        for m in [1, 3]:
            self.act("reserve", book=2, member=m)
        self.assertNotIn("Prepare pickup", self.c.get("/desk").text)
        self.act("return", copy=3)
        guest = self.app.test_client()
        book = guest.get("/api/catalog?q=Dune").json[0]
        self.assertEqual((book["available"], book["reserved"]), (1, 1))
        self.assertEqual(guest.get("/api/catalog?q=Dune&available=1").json, [])
        public = guest.get("/?q=Dune").text
        self.assertIn("Held for pickup", public)
        self.assertNotIn("Maya Adel", public)
        desk = self.c.get("/desk").text
        self.assertIn("member=M1&copy=C3", desk)
        self.assertNotIn("member=M3&copy=C3", desk)
        self.act("cancel", reservation=1)
        self.assertIn("member=M3&copy=C3", self.c.get("/desk").text)
        self.act("cancel", reservation=2)
        self.assertEqual(len(guest.get("/api/catalog?q=Dune&available=1").json), 1)

    def test_blank_and_prefilled_checkout(self):
        for url in ("/desk", "/desk?copy=C3&member=M1", "/reports"):
            self.assertNotIn("built-in method", self.c.get(url).text)
        self.assertIn("5 days overdue", self.c.get("/desk").text)

    def test_titles(self):
        self.act("new", title="Example", author="A", category="Art")
        self.act("edit", book=25, title="Example II", author="A", category="Art")
        self.act("add", book=25)
        b = self.c.get("/api/catalog").json[-1]
        self.assertEqual((b["title"], b["total"]), ("Example II", 2))
        self.act("retire", copy=42)
        self.assertIn("Keep one copy", self.act("retire", copy=41))
        self.act("archive", book=25)
        self.assertEqual(len(self.c.get("/api/catalog").json), 24)
        self.assertIn("Title in use", self.act("archive", book=2))

    def test_exports(self):
        self.assertEqual(len(self.c.get("/api/loans").json), 8)
        self.assertEqual(len(self.c.get("/export.csv").text.splitlines()), 9)
        self.assertIn("Most borrowed", self.c.get("/reports").text)

    def test_permissions(self):
        c = self.app.test_client()
        for path in [
            "/api/loans",
            "/export.csv",
            "/backup",
            "/members",
            "/desk",
            "/qr/C2",
        ]:
            self.assertEqual(c.get(path).status_code, 403)
        self.assertEqual(c.post("/action/borrow").status_code, 403)
        c.post("/action/login", data={"role": "librarian", "pin": "4181"})
        self.assertEqual(c.get("/desk").status_code, 200)
        self.assertEqual(c.get("/admin").status_code, 403)
        self.assertEqual(c.post("/action/restore").status_code, 403)
        self.assertEqual(
            c.post(
                "/action/read", headers={"Origin": "https://example.org"}
            ).status_code,
            403,
        )

    def test_atomic_issue(self):
        def submit(action):
            c = self.app.test_client()
            self.login(c)
            c.post("/action/" + action, data={"member": 6, "copy": 2})

        with ThreadPoolExecutor(2) as pool:
            list(pool.map(submit, ["read", "borrow"]))
        self.assertEqual(
            self.sql(
                "select (select count(*) from loan where copy=2)+(select count(*) from reading where copy=2)"
            ),
            1,
        )

    def test_languages(self):
        self.act("dark")
        self.act("lang")
        for page in PAGES:
            self.assertIn('dir="rtl"', self.c.get("/" + page).text)
        self.assertIn("تم الحفظ", self.act("read", copy=2))

    def test_recovery(self):
        data = self.c.get("/backup").data
        self.act("register", name="Extra", email="test@example.org")
        self.assertIn(
            "Invalid backup",
            self.act(
                "restore", snapshot=(io.BytesIO(b"bad"), "x.folio"), confirm="yes"
            ),
        )
        self.assertEqual(self.sql("select count(*) from member"), 7)
        self.assertIn(
            "Saved",
            self.act("restore", snapshot=(io.BytesIO(data), "x.folio"), confirm="yes"),
        )
        self.assertEqual(self.sql("select count(*) from member"), 6)
        self.assertEqual(
            self.sql("select action from audit order by id desc limit 1"), "restore"
        )
        self.assertEqual(self.sql("pragma integrity_check"), "ok")

    def test_offline_restart(self):
        self.act("borrow", member=6, copy=4)
        other = create_app(self.path).test_client()
        self.login(other)
        self.assertIn("C4 · Clean Code", other.get("/desk").text)
        self.assertIn("Refactoring", other.get("/members").text)
        other.post(
            "/action/return",
            data={
                "copy": 4,
                "record": self.sql("SELECT max(id) FROM loan WHERE copy=4"),
            },
        )
        self.assertEqual(
            self.sql("select count(*) from loan where copy=4 and returned is null"), 0
        )

    def test_catalog_safety(self):
        self.act(
            "new", title="<script>alert(1)</script>", author="=1+1", category="Security"
        )
        self.assertNotIn("<script>alert(1)</script>", self.c.get("/").text)
        self.act("register", name="=1+1", email="name@example.org")
        self.act("borrow", member=7, copy=2)
        self.assertIn("'=1+1", self.c.get("/export.csv").text)
        self.assertIn(
            "Duplicate entry", self.act("register", name="X", email="NAME@EXAMPLE.ORG")
        )

    def test_duplicate_reservation_and_hold_protection(self):
        self.act("reserve", book=2, member=6)
        self.assertIn("Duplicate entry", self.act("reserve", book=2, member=6))
        self.assertIn("Cancel reservations first", self.act("toggle", member=6))
        self.act("return", copy=3)
        self.assertIn("Reserved for next member", self.act("read", copy=3))
        self.assertIn("Title in use", self.act("archive", book=2))
