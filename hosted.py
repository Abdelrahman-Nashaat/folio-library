"""Temporary, browser-specific demo state for the hosted classroom edition."""

import os

from flask import g, redirect, session
from werkzeug.middleware.proxy_fix import ProxyFix

from library import connect


def sandbox(path, tables):
    db = connect(":memory:")
    source = connect(path)
    try:
        source.backup(db)
    finally:
        source.close()
    # A signed snapshot always contains the full set of related records.
    state = session.get("records")
    if state:
        with db:
            for table in reversed(tables):
                db.execute("DELETE FROM " + table)
            for table in (*tables, "sqlite_sequence"):
                if table == "sqlite_sequence":
                    db.execute("DELETE FROM sqlite_sequence")
                rows = state[table]
                if rows:
                    slots = ",".join("?" for _ in rows[0])
                    db.executemany(f"INSERT INTO {table} VALUES ({slots})", rows)
    g.initial_changes = db.total_changes
    return db


def configure(app, tables):
    app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1)
    app.config.update(
        HOSTED_DEMO=True,
        SECRET_KEY=os.environ["FOLIO_KEY"],
        SESSION_COOKIE_NAME="__Host-folio_demo",
        SESSION_COOKIE_SECURE=True,
        SESSION_COOKIE_SAMESITE="Lax",
        MAX_CONTENT_LENGTH=128_000,
    )

    @app.post("/reset")
    def reset():
        session.clear()
        return redirect("/")

    @app.after_request
    def preserve(response):
        if (
            "db" in g
            and response.status_code < 400
            and g.db.total_changes > g.initial_changes
        ):
            state = {
                table: [list(row) for row in g.db.execute("SELECT * FROM " + table)]
                for table in (*tables, "sqlite_sequence")
            }
            signer = app.session_interface.get_signing_serializer(app)
            if len(signer.dumps(dict(session, records=state))) > 3600:
                session.pop("_flashes", None)
                response = app.response_class(
                    "<h1>Demo storage is full</h1><p>This change was not saved. "
                    "Download a backup from Administration or reset the demo.</p>"
                    '<a href="/">Return to Folio</a>',
                    status=413,
                )
            else:
                session["records"] = state
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response
