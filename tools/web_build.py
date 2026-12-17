"""Stage a public Flask deployment using only the named code and assets."""

from pathlib import Path
from shutil import copy2
import json

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / ".qa/webapp"
PUBLIC = OUT / "public"


def stage(relative, destination=OUT):
    source = ROOT / relative
    target = destination / relative
    if source.is_dir():
        for item in source.rglob("*"):
            if item.is_file() and not item.name.startswith((".", "~")):
                stage(item.relative_to(ROOT), destination)
    else:
        target.parent.mkdir(parents=True, exist_ok=True)
        copy2(source, target)


for name in (
    "app.py",
    "catalog.py",
    "editions.py",
    "extensions.py",
    "hosted.py",
    "lab.py",
    "library.py",
    "scenarios.py",
    "templates",
    "requirements.txt",
):
    stage(name)
for name in (
    "Folio.html",
    "videos.html",
    "static",
    "docs/qr",
    "docs/report",
    "docs/slides",
    "docs/uml",
    "docs/videos",
    "docs/Acceptance.pdf",
    "docs/acceptance.json",
    "docs/verification.txt",
    "docs/Folio-Worlds.mp4",
    "docs/Folio-Tour.mp4",
):
    stage(name, PUBLIC)

with (OUT / "app.py").open("a", encoding="utf8") as f:
    f.write("""
if __name__ != '__main__':
    seed = Path(tempfile.mkdtemp(prefix='folio-')) / 'seed.db'
    app = create_app(seed, rehearsal=True, web_demo=True)
""")
(OUT / "vercel.json").write_text(json.dumps({"framework": "flask"}))
(OUT / ".python-version").write_text("3.13\n")
(OUT / ".vercelignore").write_text(".env*\n__pycache__\n*.db\n*.key\n*.folio\n")
print(
    "Public assets",
    sum(f.stat().st_size for f in PUBLIC.rglob("*") if f.is_file()),
    "bytes",
)
