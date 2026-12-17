"""Check hosted session isolation without contacting Vercel."""

import os
import secrets
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from app import create_app


class Hosted(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.seed = Path(folder.name) / "seed.db"
        with patch.dict(os.environ, FOLIO_KEY=secrets.token_hex()):
            self.app = create_app(self.seed, rehearsal=True, web_demo=True)
        self.app.config.update(TESTING=True, PREFERRED_URL_SCHEME="https")
        self.first, self.second = self.app.test_client(), self.app.test_client()
        self.first.post("/action/login", data={"role": "admin", "pin": "4180"})

    def free(self, client):
        return next(b for b in client.get("/api/catalog").json if b["id"] == 3)[
            "available"
        ]

    def test_private_demo(self):
        self.assertEqual(self.first.get("/admin").status_code, 200)
        self.assertEqual(self.second.get("/admin").status_code, 403)
        response = self.first.post(
            "/action/borrow", data={"copy": "C4", "member": "M6"}
        )
        self.assertIn("Secure", response.headers["Set-Cookie"])
        self.assertLess(len(response.headers["Set-Cookie"]), 4096)
        self.assertEqual(self.free(self.first), 0)
        self.assertEqual(self.free(self.second), 1)
        self.assertEqual(self.first.get("/demo").status_code, 200)
        self.first.post("/reset")
        self.assertEqual(self.free(self.first), 1)
        self.assertEqual(self.first.get("/desk").status_code, 403)

    def test_queue_and_links(self):
        self.first.post("/action/reserve", data={"book": 2, "member": 1})
        loan = next(x for x in self.first.get("/api/loans").json if x["copy"] == 3)
        self.first.post("/action/return", data={"copy": 3, "record": loan["id"]})
        self.assertIn(b"Prepare pickup", self.first.get("/desk").data)
        self.first.post("/action/borrow", data={"copy": 3, "member": 1})
        self.assertNotIn(b"Prepare pickup", self.first.get("/desk").data)
        self.assertEqual(
            self.first.get("/lab/file/editor?preview&page=17").location,
            "/docs/uml/Edit.html?preview&page=17",
        )
        self.assertTrue(self.first.post("/lab/check/T04").json["passed"])

    def test_request_boundaries(self):
        self.assertEqual(
            self.first.post(
                "/reset", headers={"Origin": "https://example.org"}
            ).status_code,
            403,
        )
        self.assertEqual(self.first.get("/api/loans").cache_control.no_store, True)
        offline = create_app(self.seed.parent / "local.db").test_client()
        self.assertEqual(
            offline.get("/", base_url="https://example.org").status_code, 403
        )
        self.assertEqual(offline.post("/reset").status_code, 405)
