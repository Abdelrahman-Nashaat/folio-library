"""Course traceability and repeatable checks, mounted only in rehearsal mode."""

import logging
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from time import perf_counter

from flask import abort, jsonify, redirect, render_template, request, send_file

import extensions
import scenarios

DOCS = Path(__file__).parent / "docs"
FILES = {
    "report": DOCS / "report/Folio.pdf",
    "atlas": DOCS / "uml/Folio.pdf",
    "editor": DOCS / "uml/Edit.html",
}
# Each row follows the numbering and dependencies on report page 7.
CASES = [
    (
        "Search the catalog",
        1,
        "Catalog data",
        "Visitors can find a title by author and see when its last copy is out.",
        "/api/catalog · catalog.rank",
    ),
    (
        "Read on site",
        2,
        "FR01, FR07",
        "A visitor can read on site without joining. No one can borrow that copy until the session ends.",
        "/action/read · /action/finish",
    ),
    (
        "Register a member",
        1,
        "Staff access",
        "Similar names must receive distinct IDs. A new card must work at checkout.",
        "/action/register · /members",
    ),
    (
        "Borrow a copy",
        2,
        "FR03, FR07, FR02",
        "An eligible member can borrow a free copy for 14 days. The desk must reject a duplicate issue and a fourth open loan.",
        "/action/borrow · Library.run",
    ),
    (
        "Return a copy",
        2,
        "FR04",
        "Staff can close each loan once. Each calendar day after the saved deadline costs EGP 2.",
        "/action/return · library.fee",
    ),
    (
        "Reserve a title",
        3,
        "FR03, FR04, FR05",
        "When a copy comes back, the earliest pending request takes priority. Later requests stay in order.",
        "/action/reserve · /action/borrow",
    ),
    (
        "Manage inventory",
        1,
        "Staff access",
        "Two copies of one title must have different IDs. Lending one leaves the other available.",
        "/action/new · /action/add",
    ),
    (
        "Reconcile reports",
        3,
        "FR04, FR05",
        "The active count must follow checkout and return. The CSV must retain the completed loan.",
        "/reports · /export.csv",
    ),
    (
        "Offline persistence",
        0,
        "T04, T05",
        "Reopen the same local database in a fresh app instance and verify the returned loan. Check physical disconnection separately on the laptop.",
        "create_app · SQLite",
    ),
    (
        "Access control",
        0,
        "Staff roles",
        "Guests cannot issue loans. Librarians cannot open the audit log or restore a snapshot.",
        "app.staff · /action/restore",
    ),
    (
        "Concurrent requests",
        0,
        "FR02, FR04",
        "Two clients request the same copy for reading and borrowing at once. Exactly one request may succeed.",
        "BEGIN IMMEDIATE · Library.run",
    ),
    (
        "Bilingual search",
        0,
        "FR01",
        "Search for the same topic in English and Arabic. Compare book IDs and check right-to-left rendering.",
        "catalog.tokens · /action/lang",
    ),
    (
        "Backup recovery",
        0,
        "Administrator",
        "Restore the original member and loan records after a temporary change. Check every original ID and field.",
        "/backup · /action/restore",
    ),
]


def traceability():
    cases = []
    for i, (title, iteration, depends, rule, source) in enumerate(CASES, 1):
        number = f"{i if iteration else i - 8:02d}"
        code = ("T" if iteration else "Q") + number
        branch = extensions.BRANCHES.get(code)
        cases.append(
            {
                "id": code,
                "extension": {
                    "title": branch.title,
                    "action": branch.action,
                    "response": branch.response,
                    "recovery": branch.recovery,
                }
                if branch
                else None,
                "requirement": ("FR" if iteration else "NFR") + number,
                "title": title,
                "iteration": iteration,
                "depends": depends,
                "rule": rule,
                "source": source,
                "report": i + 9 if iteration else 7,
                "analysis": 8 + 2 * i if iteration else None,
                "design": 9 + 2 * i if iteration else None,
            }
        )
    return cases


def run_check(factory, code, days=21):
    start = perf_counter()
    with TemporaryDirectory(prefix="folio-check-") as folder:
        probe = scenarios.Probe(factory, Path(folder) / "isolated.db")
        try:
            if code == "policy":
                scenarios.change_policy(probe, days)
            else:
                scenarios.CHECKS[code](probe)
                if code in extensions.BRANCHES:
                    extra = scenarios.Probe(factory, Path(folder) / "extension.db")
                    extensions.verify(extra, extensions.BRANCHES[code])
                    probe.rows.extend(extra.rows)
        except scenarios.Unmet:
            pass
        except Exception as error:
            logging.getLogger(__name__).exception(
                "Acceptance check %s interrupted", code
            )
            probe.rows.append(
                {
                    "label": "Scenario interrupted",
                    "expected": "Completed",
                    "actual": type(error).__name__,
                    "passed": False,
                }
            )
    return {
        "id": code,
        "passed": bool(probe.rows) and all(r["passed"] for r in probe.rows),
        "rows": probe.rows,
        "elapsed": round((perf_counter() - start) * 1000),
        "time": datetime.now().astimezone().isoformat(timespec="seconds"),
    }


def install_lab(app, factory, staff):
    @app.get("/lab")
    def lab():
        staff()
        return render_template("lab.html", cases=traceability())

    @app.get("/lab/file/<name>")
    def course_file(name):
        staff()
        if name not in FILES:
            abort(404)
        if app.config.get("HOSTED_DEMO"):
            query = request.full_path.partition("?")[2]
            return redirect(
                "/docs/"
                + FILES[name].relative_to(DOCS).as_posix()
                + ("?" + query if query else "")
            )
        return send_file(FILES[name])

    @app.post("/lab/check/<code>")
    def check(code):
        staff()
        if code not in scenarios.CHECKS and code != "policy":
            abort(404)
        days = request.form.get("days", type=int)
        if code == "policy" and (days is None or not 1 <= days <= 60):
            abort(400)
        return jsonify(run_check(factory, code, days))
