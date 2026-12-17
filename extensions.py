"""Alternative actor–system interactions for UC01–UC08.

Each function prepares a case, then returns the single request to observe.
The lab compares the response and checks for unintended changes independently.
"""

from collections.abc import Callable
from dataclasses import dataclass


@dataclass(frozen=True)
class Extension:
    title: str
    action: str
    response: str
    recovery: str
    prepare: Callable


def held_copy(p):
    p.post("reserve", book=2, member=1)
    p.give_back(3)

    def search():
        title = p.search("Dune")[0]
        if (title["title"], title["available"], title["reserved"]) != ("Dune", 1, 1):
            return "Missing held copy"
        result = p.visitor.get("/api/catalog?q=Dune&available=1").get_json()
        return f"{len(result)} matches"

    return search


def old_reading(p):
    p.post("read", copy=2)
    old = p.scalar("SELECT id FROM reading WHERE copy=2 AND finished IS NULL")
    p.post("finish", copy=2, record=old)
    p.post("read", copy=2)
    return lambda: p.decision("finish", copy=2, record=old)


def duplicate_card(p):
    p.post("register", name="Ada Noor", email="ada@example.org")
    return lambda: p.decision("register", name="Ada Noor", email="ADA@example.org")


def suspended(p):
    p.post("toggle", member=6)
    return lambda: p.decision("borrow", copy=4, member=6)


def stale_return(p):
    p.issue(4, member=6)
    old = p.give_back(4)
    p.issue(4, member=1)
    return lambda: p.decision("return", copy=4, record=old)


def twice_in_queue(p):
    p.post("reserve", book=2, member=1)
    p.post("reserve", book=2, member=3)
    return lambda: p.decision("reserve", book=2, member=1)


def last_copy(p):
    _, copy = p.new_book()
    return lambda: p.decision("retire", copy=copy)


def signed_out(p):
    p.staff.post("/action/logout")
    return lambda: f"HTTP {p.staff.get('/export.csv').status_code}"


BRANCHES = {
    "T01": Extension(
        "A returned copy is on hold",
        "A visitor searches for Dune with Available selected after C3 returns to a waiting queue.",
        "0 matches",
        "Clear the filter to see the title marked Held for pickup.",
        held_copy,
    ),
    "T02": Extension(
        "A second visitor has the copy",
        "A librarian submits the previous visitor’s End reading form after a new session starts on C2.",
        "Record changed. Refresh and try again.",
        "Refresh Circulation. Leave the new reading open until that visitor finishes.",
        old_reading,
    ),
    "T03": Extension(
        "The email is already registered",
        "A librarian registers the same address again using uppercase letters.",
        "Duplicate entry",
        "Look up the existing card and verify the visitor’s identity before reusing it.",
        duplicate_card,
    ),
    "T04": Extension(
        "A member is suspended",
        "A librarian tries to lend the free copy C4 to suspended member M6.",
        "Member suspended",
        "Check the member record. Resolve the suspension before retrying checkout.",
        suspended,
    ),
    "T05": Extension(
        "A copy has changed hands",
        "M6 returns C4 and M1 borrows it. A librarian submits the old M6 return form again.",
        "Record changed. Refresh and try again.",
        "Refresh Circulation and confirm that C4 is still on loan to M1.",
        stale_return,
    ),
    "T06": Extension(
        "A reader already has a place",
        "M1 queues for Dune before M3. A librarian submits another request for M1.",
        "Duplicate entry",
        "Keep M1 first and M3 second. Review the queue before promising a pickup.",
        twice_in_queue,
    ),
    "T07": Extension(
        "Only one copy remains",
        "A librarian tries to retire the last copy of an active title.",
        "Keep one copy",
        "Add a replacement first, or archive the whole title after resolving active uses and holds.",
        last_copy,
    ),
    "T08": Extension(
        "The staff session has ended",
        "After signing out, a librarian follows a saved CSV export link.",
        "HTTP 403",
        "Sign in again with a staff account before requesting a fresh export.",
        signed_out,
    ),
}


def verify(p, branch):
    request = branch.prepare(p)
    before = p.snapshot()
    observed = request()
    after = p.snapshot()
    changed = [name for name in before if before[name] != after[name]]
    # Record both outcomes even if a faulty request modified data AND returned the wrong message.
    for label, expected, actual in [
        ("System response", branch.response, observed),
        ("Tables changed", "None", ", ".join(changed) or "None"),
    ]:
        p.rows.append(
            {
                "label": label,
                "expected": expected,
                "actual": actual,
                "passed": expected == actual,
                "extension": True,
            }
        )
