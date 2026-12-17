"""Rehearsal isolation, simulated dates and evidence checks."""

import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import extensions
from app import create_app
from lab import run_check, traceability


class LabTests(unittest.TestCase):
    def setUp(self):
        self.folder = TemporaryDirectory()
        self.addCleanup(self.folder.cleanup)
        self.path = Path(self.folder.name) / "practice.db"
        self.app = create_app(self.path, rehearsal=True)
        self.c = self.app.test_client()

    def login(self):
        self.c.post("/action/login", data={"role": "librarian", "pin": "4181"})

    def test_lab_access_and_files(self):
        for method, path in [
            ("get", "/lab"),
            ("get", "/lab/file/report"),
            ("post", "/lab/check/T04"),
        ]:
            self.assertEqual(getattr(self.c, method)(path).status_code, 403)
        self.login()
        self.assertEqual(self.c.get("/lab").status_code, 200)
        self.assertEqual(self.c.get("/lab/file/app.py").status_code, 404)
        self.assertEqual(self.c.post("/lab/check/unknown").status_code, 404)
        for file in ("report", "atlas", "editor"):
            with self.c.get("/lab/file/" + file) as response:
                self.assertEqual(response.status_code, 200)
        normal = create_app(Path(self.folder.name) / "regular.db").test_client()
        self.assertEqual(normal.get("/lab").status_code, 404)
        self.assertEqual(normal.post("/lab/check/T04").status_code, 404)

    def test_all_scenarios_leave_rehearsal_unchanged(self):
        self.login()
        initial = self.path.read_bytes()
        cases = traceability()
        self.assertEqual(
            [c["id"] for c in cases],
            [f"T{i:02d}" for i in range(1, 9)] + [f"Q{i:02d}" for i in range(1, 6)],
        )
        for case in cases:
            with self.subTest(case=case["id"]):
                result = self.c.post("/lab/check/" + case["id"]).json
                self.assertTrue(result["passed"], result)
                self.assertGreaterEqual(len(result["rows"]), 2)
                extra = [r for r in result["rows"] if r.get("extension")]
                if case["iteration"]:
                    self.assertEqual(
                        [r["actual"] for r in extra],
                        [case["extension"]["response"], "None"],
                    )
                else:
                    self.assertEqual(extra, [])
                for row in result["rows"]:
                    self.assertEqual(row["expected"], row["actual"])
        self.assertEqual(self.path.read_bytes(), initial)

    def test_correct_rejection_with_side_effect_is_detected(self):
        from dataclasses import replace

        original = extensions.BRANCHES["T04"]

        def faulty(p):
            request = original.prepare(p)

            def attempt():
                response = request()
                p.post("toggle", member=6)
                return response

            return attempt

        branch = replace(original, prepare=faulty)
        with patch.dict(extensions.BRANCHES, {"T04": branch}):
            result = run_check(create_app, "T04")
        self.assertFalse(result["passed"])
        self.assertEqual(result["rows"][-2]["actual"], "Member suspended")
        self.assertEqual(result["rows"][-1]["actual"], "member, audit")

    def test_policy_boundaries_and_original_due_dates(self):
        self.login()
        for days in ["", 0, "21.5", "abc", 61]:
            self.assertEqual(
                self.c.post("/lab/check/policy", data={"days": days}).status_code, 400
            )
        for days, charge in [(1, 32), (14, 6), (17, 0), (21, 0), (60, 0)]:
            result = self.c.post("/lab/check/policy", data={"days": days}).json
            self.assertTrue(result["passed"], result)
            expected = [
                "2026-12-15",
                str(date(2026, 12, 1) + timedelta(days=days)),
                "6",
                str(charge),
            ]
            self.assertEqual([r["actual"] for r in result["rows"]], expected)
        self.c.post("/action/borrow", data={"member": 6, "copy": 4})
        loan = next(r for r in self.c.get("/api/loans").json if r["copy"] == 4)
        self.assertEqual(
            date.fromisoformat(loan["due"]) - date.fromisoformat(loan["issued"]),
            timedelta(days=14),
        )

    def test_mismatch_is_reported(self):
        def wrong_period(*args, **kwargs):
            app = create_app(*args, **kwargs)
            app.config["LOAN_DAYS"] = 21
            return app

        result = run_check(wrong_period, "T04")
        self.assertFalse(result["passed"])
        row = result["rows"][-1]
        self.assertEqual((row["expected"], row["actual"]), ("2026-12-15", "2026-12-22"))
