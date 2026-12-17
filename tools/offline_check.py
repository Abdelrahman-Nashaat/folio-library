"""Run checkout, return and restart in separate processes with networking denied."""

import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def deny_connections(event, args):
    if event in {"socket.connect", "socket.getaddrinfo", "socket.sendto"}:
        raise PermissionError("Offline test process")


def phase(path, step):
    # Restrict only this disposable interpreter. No laptop adapter settings change.
    sys.addaudithook(deny_connections)
    import socket

    with socket.socket() as sock:
        try:
            sock.connect(("127.0.0.1", 0))
        except PermissionError as error:
            assert str(error) == "Offline test process"
        else:
            raise AssertionError("Network restriction missing")

    sys.path.insert(0, str(ROOT))
    from app import create_app

    c = create_app(path).test_client()
    c.post("/action/login", data={"role": "librarian", "pin": "4181"})

    def loans():
        return [row for row in c.get("/api/loans").json if row["copy"] == 4]

    if step == "issue":
        assert loans() == []
        c.post("/action/borrow", data={"member": "M6", "copy": "C4"})
        assert len(loans()) == 1 and loans()[0]["returned"] is None
    elif step == "return":
        original = loans()[0]
        assert original["returned"] is None and original["member"] == 6
        c.post("/action/return", data={"copy": 4, "record": original["id"]})
        assert loans()[0]["returned"]
    else:
        assert len(loans()) == 1
        record = loans()[0]
        assert record["member"] == 6 and record["returned"] and record["fine"] == 0
        assert c.get("/api/catalog?q=Clean+Code").json[0]["available"] == 1


if __name__ == "__main__":
    if len(sys.argv) == 1:
        with TemporaryDirectory(prefix="folio-offline-") as directory:
            for step in ["issue", "return", "verify"]:
                subprocess.run(
                    [sys.executable, "-B", "-S", __file__, directory, step], check=True
                )
        print(
            "Q01 passed across three Python processes with socket connections and DNS denied. C4 returned, M6 history retained."
        )
    else:
        phase(Path(sys.argv[1]) / "library.db", sys.argv[2])
