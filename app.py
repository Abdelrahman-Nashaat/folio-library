"""Folio local web interface and JSON endpoints."""

import csv
import io
import secrets
import sys
import tempfile
import webbrowser
from collections import Counter
from contextlib import contextmanager
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "vendor"))
import qrcode
from flask import (
    Flask,
    Response,
    abort,
    flash,
    g,
    jsonify,
    redirect,
    render_template,
    request,
    send_from_directory,
    session,
)
from itsdangerous import BadSignature, URLSafeSerializer
from qrcode.image.svg import SvgPathImage

from catalog import rank
from editions import prepare
from library import (
    DAILY_FEE,
    DAYS,
    LIMIT,
    Library,
    connect,
    date,
    fee,
    initialize,
    require,
    sqlite3,
)

PAGES = {
    "catalog": "library",
    "desk": "arrow-right-left",
    "members": "users",
    "reports": "chart-column",
    "admin": "shield-check",
}
TABLES = ("book", "copy", "member", "loan", "reading", "reservation", "audit")
ERRORS = dict(
    zip(
        "Saved|Invalid entry|Record not found|Member suspended|Cancel reservations first|Title in use|Copy available|Already borrowed|Copy unavailable|Reserved for next member|Keep one copy|Loan limit reached|Choose a valid backup|Wrong PIN|Duplicate entry|Invalid backup".split(
            "|"
        ),
        "تم الحفظ|بيانات غير صالحة|السجل غير موجود|العضوية موقوفة|ألغ الحجوزات أولًا|الكتاب قيد الاستخدام|توجد نسخة متاحة|تمت الاستعارة بالفعل|النسخة غير متاحة|محجوز للعضو التالي|احتفظ بنسخة واحدة|بلغت حد الاستعارة|اختر نسخة صالحة|رمز خطأ|بيانات مكررة|نسخة غير صالحة".split(
            "|"
        ),
    )
)


ERRORS["Record changed. Refresh and try again."] = "تغير السجل. حدّث الصفحة وحاول مجددًا."


@contextmanager
def launch_app(rehearse=False):
    if rehearse:
        with tempfile.TemporaryDirectory(prefix="folio-practice-") as folder:
            yield create_app(Path(folder) / "practice.db", rehearsal=True)
    else:
        yield create_app()


def create_app(
    path=ROOT / "data" / "folio.db",
    *,
    rehearsal=False,
    clock=date.today,
    web_demo=False,
    flask_app=None,
):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    key = path.with_suffix(".key")
    if not web_demo and not key.exists():
        key.write_bytes(secrets.token_bytes(32))
    initialize(path, clock())
    app = flask_app or Flask(__name__)
    app.config.update(
        LOAN_DAYS=DAYS,
        SECRET_KEY=secrets.token_bytes(32) if web_demo else key.read_bytes(),
        MAX_CONTENT_LENGTH=8_000_000,
        SESSION_COOKIE_SAMESITE="Strict",
        SESSION_COOKIE_NAME="folio_practice" if rehearsal else "session",
    )
    if web_demo:
        from hosted import configure, sandbox

        configure(app, TABLES)
    serializer = URLSafeSerializer(app.secret_key, "folio-v1")

    @app.before_request
    def start():
        if not web_demo and request.host.split(":")[0] not in (
            "localhost",
            "127.0.0.1",
        ):
            abort(403)
        if request.method == "POST" and request.headers.get("Origin") not in (
            None,
            request.host_url.rstrip("/"),
        ):
            abort(403)
        g.db = sandbox(path, TABLES) if web_demo else connect(path)
        g.lib = Library(g.db, clock(), app.config["LOAN_DAYS"])
        g.role = session.get("role", "guest")

    @app.teardown_request
    def close(error):
        if "db" in g:
            g.db.close()

    def staff(admin=False):
        if g.role == "guest" or (admin and g.role != "admin"):
            abort(403)

    if not web_demo:

        @app.get("/Folio.html")
        def guide():
            return send_from_directory(ROOT, "Folio.html")

        @app.get("/videos.html")
        def videos():
            return send_from_directory(ROOT, "videos.html")

        @app.get("/docs/<path:name>")
        def media(name):
            return send_from_directory(ROOT / "docs", name)

    if rehearsal:
        from lab import install_lab

        install_lab(app, create_app, staff)

    @app.get("/qr/<code>")
    def qr(code):
        staff()
        if code[:1] not in ("M", "C") or not code[1:].isdecimal() or len(code) > 11:
            abort(404)
        svg = qrcode.make(code, image_factory=SvgPathImage).to_string()
        return Response(svg, mimetype="image/svg+xml")

    def catalog():
        books = g.lib.catalog()
        if request.args.get("category"):
            books = [b for b in books if b["category"] == request.args["category"]]
        if request.args.get("available"):
            books = [b for b in books if b["available"] and not b["reserved"]]
        return rank(books, request.args.get("q", "").strip())

    def loans():
        rows = g.lib.rows("""SELECT loan.*,name,title FROM loan JOIN member ON member.id=member
            JOIN copy ON copy.id=loan.copy JOIN book ON book.id=copy.book ORDER BY returned IS NOT NULL,due""")
        for row in rows:
            if not row["returned"]:
                row["fine"] = fee(row["due"], g.lib.today)
        return rows

    @app.get("/api/catalog")
    def api_catalog():
        return jsonify(catalog())

    @app.get("/api/preview")
    def preview():
        if "related" in request.args:
            book_id = request.args.get("related", type=int)
            titles = g.lib.catalog()
            if not any(b["id"] == book_id for b in titles):
                return jsonify([])
            books = rank(titles, history={book_id})[:3]
        else:
            books = catalog()
            if request.args.get("shelf") == "1":
                saved = set(session.get("saved", []))
                books = [b for b in books if b["id"] in saved]
            books = books[:4]
        keys = ("id", "title", "author", "art", "available", "reserved")
        return jsonify([{k: b[k] for k in keys} for b in prepare(books)])

    @app.post("/shelf/<int:book>")
    def bookmark(book):
        if book > 2147483647 or not g.lib.rows(
            "SELECT id FROM book WHERE id=? AND active", book
        ):
            abort(404)
        saved = set(session.get("saved", []))
        if book in saved:
            saved.remove(book)
        elif len(saved) < 150:
            saved.add(book)
        else:
            abort(409)
        session["saved"] = sorted(saved)
        return jsonify(saved=book in saved)

    @app.get("/labels")
    def labels():
        staff()
        items = g.lib.rows("""
            SELECT copy.id, book.title FROM copy JOIN book ON book.id=copy.book
            WHERE copy.active AND book.active ORDER BY copy.id
        """)
        return render_template("labels.html", items=items)

    @app.get("/api/loans")
    def api_loans():
        staff()
        return jsonify(loans())

    @app.get("/export.csv")
    def export():
        staff()
        stream = io.StringIO()
        writer = csv.writer(stream)
        writer.writerow(
            [
                "ID",
                "Copy",
                "Member",
                "Issued",
                "Due",
                "Returned",
                "Fee EGP",
                "Name",
                "Title",
            ]
        )
        for row in loans():
            writer.writerow(
                [
                    "'" + v
                    if isinstance(v, str)
                    and v.lstrip().startswith(("=", "+", "-", "@"))
                    else v
                    for v in row.values()
                ]
            )
        return Response(
            "\ufeff" + stream.getvalue(),
            mimetype="text/csv",
            headers={"Content-Disposition": "attachment; filename=loans.csv"},
        )

    @app.get("/backup")
    def backup():
        staff(True)
        with g.db:
            g.db.execute("BEGIN IMMEDIATE")
            g.db.execute(
                "INSERT INTO audit(staff,action,details) VALUES('admin','backup','Snapshot')"
            )
            data = {
                t: [list(row) for row in g.db.execute("SELECT * FROM " + t)]
                for t in TABLES
            }
        return Response(
            serializer.dumps(data),
            mimetype="application/octet-stream",
            headers={"Content-Disposition": "attachment; filename=folio.folio"},
        )

    def restore():
        staff(True)
        file = request.files.get("snapshot")
        require(file and request.form.get("confirm"), "Choose a valid backup")
        data = serializer.loads(file.read())
        for t in reversed(TABLES):
            g.db.execute("DELETE FROM " + t)
        for t in TABLES:
            for row in data[t]:
                g.db.execute(
                    "INSERT INTO " + t + " VALUES(" + ",".join("?" * len(row)) + ")",
                    row,
                )
        g.db.execute(
            "INSERT INTO audit(staff,action,details) VALUES('admin','restore','Snapshot')"
        )

    @app.post("/action/<action>")
    def change(action):
        form = request.form
        target = form.get("back", "/")
        if not target.startswith("/") or target.startswith("//") or "\\" in target:
            target = "/"
        try:
            if action == "login":
                role = form.get("role")
                require(
                    role in ("admin", "librarian")
                    and form.get("pin") == {"admin": "4180", "librarian": "4181"}[role],
                    "Wrong PIN",
                )
                session["role"] = role
                return redirect("/")
            if action == "logout":
                session.pop("role", None)
                return redirect("/")
            if action in ("lang", "dark"):
                session[action] = not session.get(action, False)
            else:
                staff()
                with g.db:
                    g.db.execute("BEGIN IMMEDIATE")
                    if action == "restore":
                        restore()
                        details = ""
                    else:
                        details = g.lib.run(action, form, g.role)
                flash(("Saved", details))
        except (ValueError, BadSignature, sqlite3.IntegrityError) as e:
            message = (
                "Duplicate entry"
                if isinstance(e, sqlite3.IntegrityError)
                else "Invalid backup"
                if isinstance(e, BadSignature)
                else str(e)
            )
            flash(
                (
                    message,
                    "librarian"
                    if message == "Wrong PIN" and form.get("role") == "librarian"
                    else "",
                )
            )
        return redirect(target)

    @app.get("/")
    @app.get("/<page>")
    def screen(page="catalog"):
        demo = page == "demo"
        if demo:
            if not rehearsal:
                abort(404)
            staff()
        exhibit = (
            demo
            or page == "worlds"
            or (request.path == "/" and not request.args and g.role == "guest")
        )
        if page == "worlds" or demo:
            page = "catalog"
        if page not in PAGES:
            abort(404)
        if page != "catalog":
            staff(page == "admin")
        rows = g.lib.rows
        all_books = g.lib.catalog()
        saved = set(session.get("saved", [])) & {b["id"] for b in all_books}
        personal = page == "catalog" and request.args.get("shelf") == "1"
        books = catalog()
        if personal:
            books = [b for b in books if b["id"] in saved]
        prepare(books, featured=not request.args.get("q"))
        scenes = {
            0: "eclipse",
            1: "nebula",
            2: "moon",
            4: "shire",
            3: "gold",
            6: "code",
        }
        worlds = []
        if exhibit:
            for art, scene in scenes.items():
                feature = next((b for b in books if b["art"] == art), None)
                if feature:
                    worlds.append(dict(feature, scene=scene))
        payload = {
            "page": page,
            "rehearsal": rehearsal,
            "web_demo": web_demo,
            "pages": PAGES,
            "role": g.role,
            "books": books,
            "worlds": worlds,
            "scenes": scenes,
            "saved": saved,
            "personal": personal,
            "categories": sorted({b["category"] for b in all_books}),
            "total": len(all_books),
            "today": g.lib.today,
            "days": g.lib.loan_days,
            "limit": LIMIT,
            "rate": DAILY_FEE,
        }
        if g.role != "guest":
            members = rows("SELECT * FROM member ORDER BY id DESC")
            copies = rows("""SELECT copy.id,book.id book,title,loan.id loan,reading.id reading
                FROM copy JOIN book ON book.id=copy.book
                LEFT JOIN loan ON loan.copy=copy.id AND loan.returned IS NULL
                LEFT JOIN reading ON reading.copy=copy.id AND reading.finished IS NULL
                WHERE book.active AND copy.active ORDER BY copy.id""")
            history = loans()
            by_book = {b["id"]: b for b in prepare(all_books)}
            by_copy = {c["id"]: by_book[c["book"]] for c in copies}
            for loan in history:
                loan["edition"] = by_copy.get(loan["copy"])
            active = [l for l in history if not l["returned"]]
            if demo:
                # The presentation uses the same circulation records and forms as the desk.
                worlds[:] = [b for b in worlds if b["art"] == 6 and b["id"] == 3]
                pair = [c for c in copies if c["book"] == 3]
                reader = next(
                    (m for m in members if m["id"] == 6 and m["active"]), None
                )
                if not worlds or [c["id"] for c in pair] != [4, 5] or not reader:
                    flash(
                        (
                            "Restart Rehearse.cmd to restore the sample books and member.",
                            "",
                        )
                    )
                    return redirect("/catalog")
                latest = next((l for l in history if l["copy"] == 4), None)
                current = latest if latest and not latest["returned"] else None
                payload["demo"] = {
                    "reader": reader,
                    "pair": pair,
                    "current": current,
                    "latest": latest,
                    "step": 2 if current else 3 if latest else 1,
                }
            holds = rows("""SELECT reservation.*,title,name FROM reservation JOIN book ON book.id=book
                         JOIN member ON member.id=member ORDER BY reservation.id""")
            # Only the first request per title can use a free copy.
            free = {}
            for item in copies:
                if not item["loan"] and not item["reading"]:
                    free.setdefault(item["book"], item["id"])
            positions = Counter()
            for hold in holds:
                book = hold["book"]
                positions[book] += 1
                hold["position"] = positions[book]
                hold["pickup"] = free.pop(book, None)
            for loan in active:
                loan["late"] = max(
                    0, (g.lib.today - date.fromisoformat(loan["due"])).days
                )
            payload.update(
                members=members,
                copies=copies,
                history=history,
                active=active,
                holds=holds,
                readings=rows("""SELECT reading.*,title FROM reading JOIN copy ON copy.id=copy
                    JOIN book ON book.id=book ORDER BY reading.id DESC"""),
            )
            if page == "desk":
                payload["due"] = g.lib.today + timedelta(days=g.lib.loan_days)
                payload["editions"] = by_book.values()
                payload["waiting"] = {
                    h["book"]: h["member"] for h in holds if h["position"] == 1
                }
            if page == "members":
                copy_titles = {item["id"]: item["book"] for item in copies}
                for m in members:
                    m["loans"] = [l for l in history if l["member"] == m["id"]]
                    m["open"] = [l for l in m["loans"] if not l["returned"]]
                    m["fees"] = sum(l["fine"] for l in m["open"])
                    m["holds"] = [h for h in holds if h["member"] == m["id"]]
                    past = {
                        copy_titles[l["copy"]]
                        for l in m["loans"]
                        if l["copy"] in copy_titles
                    }
                    m["picks"] = rank(all_books, history=past)[:3] if past else []
            if page == "reports":
                top = rows("""SELECT book.id,title,author,count(*) n FROM loan JOIN copy ON loan.copy=copy.id
                    JOIN book ON book.id=copy.book GROUP BY book.id ORDER BY n DESC,title,book.id LIMIT 6""")
                payload["popular"] = prepare(top)
                monthly = Counter(l["issued"][:7] for l in history)
                payload["months"] = [
                    (month, monthly[month])
                    for month in sorted(monthly, reverse=True)[:6]
                ]
                payload["current_ids"] = by_book.keys()
                held = sum(b["available"] for b in all_books if b["reserved"])
                room = sum(bool(c["reading"]) for c in copies)
                payload["inventory"] = [
                    len(copies) - len(active) - room - held,
                    len(active),
                    held,
                    room,
                ]
                # Each point spans seven days. The newest window ends today.
                weeks = []
                for offset in range(7, -1, -1):
                    end = g.lib.today - timedelta(weeks=offset)
                    start = end - timedelta(days=6)
                    weeks.append(
                        dict(
                            start=start.isoformat(),
                            end=end.isoformat(),
                            label=end.strftime("%d/%m"),
                            issued=sum(
                                str(start) <= l["issued"] <= str(end) for l in history
                            ),
                            returned=sum(
                                bool(l["returned"])
                                and str(start) <= l["returned"] <= str(end)
                                for l in history
                            ),
                        )
                    )
                payload["weeks"] = weeks
            if page == "admin":
                payload["events"] = rows("SELECT * FROM audit ORDER BY id DESC")
        return render_template("main.html", errors=ERRORS, **payload)

    return app


if __name__ == "__main__":
    from werkzeug.serving import make_server

    with launch_app("--rehearse" in sys.argv) as app:
        with make_server("127.0.0.1", 0, app, threaded=True) as server:
            address = f"http://127.0.0.1:{server.server_port}"
            print(
                "Folio is running at",
                address,
                " | Keep this window open. Ctrl+C to stop.",
            )
            webbrowser.open(address)
            server.serve_forever()
