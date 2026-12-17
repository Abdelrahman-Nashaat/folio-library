"""Application service. All writes run inside one caller-owned transaction."""

import sqlite3
from datetime import date, timedelta

from catalog import BOOKS

DAYS, LIMIT, DAILY_FEE = 14, 3, 2

SCHEMA = """
CREATE TABLE IF NOT EXISTS book(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT,author TEXT,category TEXT,tags TEXT,active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS copy(id INTEGER PRIMARY KEY AUTOINCREMENT,book INTEGER REFERENCES book,active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS member(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT,email TEXT UNIQUE COLLATE NOCASE,active INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS loan(id INTEGER PRIMARY KEY,copy INTEGER REFERENCES copy,member INTEGER REFERENCES member,issued TEXT,due TEXT,returned TEXT,fine INTEGER DEFAULT 0);
CREATE UNIQUE INDEX IF NOT EXISTS single_loan ON loan(copy) WHERE returned IS NULL;
CREATE TABLE IF NOT EXISTS reading(id INTEGER PRIMARY KEY,copy INTEGER REFERENCES copy,started TEXT DEFAULT CURRENT_TIMESTAMP,finished TEXT);
CREATE TABLE IF NOT EXISTS reservation(id INTEGER PRIMARY KEY AUTOINCREMENT,book INTEGER REFERENCES book,member INTEGER REFERENCES member,UNIQUE(book,member));
CREATE TABLE IF NOT EXISTS audit(id INTEGER PRIMARY KEY,staff TEXT,action TEXT,details TEXT,stamp TEXT DEFAULT CURRENT_TIMESTAMP);
"""


def connect(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys=ON")
    return db


def initialize(path, today=None):
    db = connect(path)
    db.executescript(SCHEMA)
    if not db.execute("SELECT 1 FROM book").fetchone():
        with db:
            for row in BOOKS:
                b = db.execute(
                    "INSERT INTO book(title,author,category,tags) VALUES(?,?,?,?)",
                    row.split("|"),
                ).lastrowid
                for _ in range(1 if b % 3 == 2 else 2):
                    db.execute("INSERT INTO copy(book) VALUES(?)", (b,))
            for name in [
                "Maya Adel",
                "Omar Samir",
                "Lina Hassan",
                "Adam Tarek",
                "Sara Youssef",
                "Noor Ali",
            ]:
                db.execute(
                    "INSERT INTO member(name,email) VALUES(?,?)",
                    (name, name.split()[0].lower() + "@example.org"),
                )
            for c, m, age, duration in [
                (1, 1, 43, 7),
                (8, 2, 32, 9),
                (9, 1, 21, 10),
                (3, 2, 19, 0),
                (5, 4, 10, 0),
                (12, 5, 5, 0),
                (17, 3, 2, 0),
                (26, 1, 1, 0),
            ]:
                start = (today or date.today()) - timedelta(days=age)
                db.execute(
                    "INSERT INTO loan(copy,member,issued,due,returned) VALUES(?,?,?,?,?)",
                    (
                        c,
                        m,
                        str(start),
                        str(start + timedelta(days=DAYS)),
                        str(start + timedelta(days=duration)) if duration else None,
                    ),
                )
            db.execute(
                "INSERT INTO audit(staff,action,details) VALUES('system','seed','Demo dataset')"
            )
    db.close()


def require(ok, message="Invalid entry"):
    if not ok:
        raise ValueError(message)


def fee(due, today=None):
    return max(0, ((today or date.today()) - date.fromisoformat(due)).days) * DAILY_FEE


class Library:
    def __init__(self, db, today=None, loan_days=DAYS):
        self.db = db
        self.today = today or date.today()
        self.loan_days = loan_days

    def rows(self, sql, *args):
        return list(map(dict, self.db.execute(sql, args)))

    def one(self, sql, *args):
        result = self.rows(sql, *args)
        require(result, "Record not found")
        return result[0]

    def catalog(self):
        return self.rows("""SELECT book.*,count(copy.id) total,
            EXISTS(SELECT 1 FROM reservation WHERE reservation.book=book.id) AS reserved,
            sum(CASE WHEN copy.id IS NOT NULL AND loan.id IS NULL AND reading.id IS NULL THEN 1 ELSE 0 END) available
            FROM book LEFT JOIN copy ON copy.book=book.id AND copy.active
            LEFT JOIN loan ON loan.copy=copy.id AND returned IS NULL
            LEFT JOIN reading ON reading.copy=copy.id AND finished IS NULL
            WHERE book.active GROUP BY book.id ORDER BY book.id""")

    def run(self, action, form, staff):
        def value(k):
            s = form.get(k, "").strip()
            require(0 < len(s) <= 150)
            return s

        def number(k):
            s = value(k).upper()
            prefix = {"copy": "C", "member": "M"}.get(k)
            if prefix:
                s = s.removeprefix(prefix)
            require(s.isdecimal() and len(s) < 10)
            return int(s)

        execute = self.db.execute
        today = self.today
        details = []
        if action in ("register", "edit_member", "borrow", "reserve", "toggle"):
            if action != "register":
                m = number("member")
                member = self.one("SELECT * FROM member WHERE id=?", m)
                require(
                    member["active"] or action in ("toggle", "edit_member"),
                    "Member suspended",
                )
            if action in ("register", "edit_member"):
                fields = value("name"), value("email")
                require("@" in fields[1])
                if action == "register":
                    m = execute(
                        "INSERT INTO member(name,email) VALUES(?,?)", fields
                    ).lastrowid
                else:
                    execute("UPDATE member SET name=?,email=? WHERE id=?", (*fields, m))
            if action == "toggle":
                require(
                    not self.rows("SELECT 1 FROM reservation WHERE member=?", m),
                    "Cancel reservations first",
                )
                execute("UPDATE member SET active=1-active WHERE id=?", (m,))
            details.append(f"M{m}")
        if action in ("new", "edit", "add", "archive", "reserve"):
            if action != "new":
                b = number("book")
                self.one("SELECT * FROM book WHERE id=? AND active", b)
            if action in ("new", "edit"):
                fields = (
                    value("title"),
                    value("author"),
                    value("category"),
                    form.get("tags", "").strip()[:300],
                )
                if action == "new":
                    b = execute(
                        "INSERT INTO book(title,author,category,tags) VALUES(?,?,?,?)",
                        fields,
                    ).lastrowid
                else:
                    execute(
                        "UPDATE book SET title=?,author=?,category=?,tags=? WHERE id=?",
                        (*fields, b),
                    )
            if action in ("add", "new"):
                execute("INSERT INTO copy(book) VALUES(?)", (b,))
            if action == "archive":
                item = next(x for x in self.catalog() if x["id"] == b)
                require(
                    item["available"] == item["total"]
                    and not self.rows("SELECT 1 FROM reservation WHERE book=?", b),
                    "Title in use",
                )
                execute("UPDATE book SET active=0 WHERE id=?", (b,))
            if action == "reserve":
                require(
                    not next(x for x in self.catalog() if x["id"] == b)["available"],
                    "Copy available",
                )
                require(
                    not self.rows(
                        "SELECT 1 FROM loan JOIN copy ON loan.copy=copy.id WHERE book=? AND member=? AND returned IS NULL",
                        b,
                        m,
                    ),
                    "Already borrowed",
                )
                execute("INSERT INTO reservation(book,member) VALUES(?,?)", (b, m))
            details.append(f"B{b}")
        elif action == "cancel":
            r = number("reservation")
            require(execute("DELETE FROM reservation WHERE id=?", (r,)).rowcount)
            details.append(f"R{r}")
        elif action in ("read", "finish", "borrow", "return", "retire"):
            c = number("copy")
            b = self.one(
                "SELECT book FROM copy JOIN book ON book.id=copy.book WHERE copy.id=? AND copy.active AND book.active",
                c,
            )["book"]
            details.append(f"C{c}")
            if action == "finish":
                reading = self.one(
                    "SELECT id FROM reading WHERE copy=? AND finished IS NULL", c
                )
                require(
                    number("record") == reading["id"],
                    "Record changed. Refresh and try again.",
                )
                require(
                    execute(
                        "UPDATE reading SET finished=CURRENT_TIMESTAMP WHERE copy=? AND finished IS NULL",
                        (c,),
                    ).rowcount
                )
            elif action == "return":
                loan = self.one(
                    "SELECT * FROM loan WHERE copy=? AND returned IS NULL", c
                )
                require(
                    number("record") == loan["id"],
                    "Record changed. Refresh and try again.",
                )
                charge = fee(loan["due"], today)
                execute(
                    "UPDATE loan SET returned=?,fine=? WHERE id=?",
                    (str(today), charge, loan["id"]),
                )
                details.append(f"EGP {charge}")
            else:
                require(
                    not self.rows(
                        "SELECT 1 FROM loan WHERE copy=? AND returned IS NULL", c
                    )
                    and not self.rows(
                        "SELECT 1 FROM reading WHERE copy=? AND finished IS NULL", c
                    ),
                    "Copy unavailable",
                )
                queue = self.rows(
                    "SELECT member FROM reservation WHERE book=? ORDER BY id", b
                )
                require(
                    not queue or (action == "borrow" and queue[0]["member"] == m),
                    "Reserved for next member",
                )
                if action == "read":
                    execute("INSERT INTO reading(copy) VALUES(?)", (c,))
                elif action == "retire":
                    require(
                        len(self.rows("SELECT id FROM copy WHERE active AND book=?", b))
                        > 1,
                        "Keep one copy",
                    )
                    execute("UPDATE copy SET active=0 WHERE id=?", (c,))
                else:
                    current = self.rows(
                        "SELECT book FROM loan JOIN copy ON copy.id=loan.copy WHERE member=? AND returned IS NULL",
                        m,
                    )
                    require(len(current) < LIMIT, "Loan limit reached")
                    require(all(x["book"] != b for x in current), "Already borrowed")
                    due = str(today + timedelta(days=self.loan_days))
                    execute(
                        "INSERT INTO loan(copy,member,issued,due) VALUES(?,?,?,?)",
                        (c, m, str(today), due),
                    )
                    execute("DELETE FROM reservation WHERE member=? AND book=?", (m, b))
                    details.append(due)
        else:
            require(action in ("register", "edit_member", "toggle"))
        execute(
            "INSERT INTO audit(staff,action,details) VALUES(?,?,?)",
            (staff, action, " · ".join(details)),
        )
        return " · ".join(details)
