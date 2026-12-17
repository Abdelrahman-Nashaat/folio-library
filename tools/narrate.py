"""Generate the English or Egyptian Arabic narration with edge-tts."""

import asyncio
import hashlib
import sys
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILM = ROOT / ".qa" / "film"
FILM.mkdir(parents=True, exist_ok=True)
chapters = {}
for line in (
    Path(__file__).with_name("chapters.txt").read_text(encoding="utf8").splitlines()
):
    if line.startswith("# "):
        key, title = line[2:].split(" | ")
        chapters[key] = title, []
    elif line:
        chapters[key][1].append(line.split(" | "))


def arabic_lines():
    script = Path(__file__).with_name("arabic.txt").read_text(encoding="utf8")
    return dict(line.split(" | ", 1) for line in script.splitlines() if line.strip())


def pronunciation(text):
    # Keep the displayed transcript intact while spacing acronyms for speech.
    spoken = {
        "UML": "U M L",
        "QR": "Q R",
        "CSV": "C S V",
        "PIN": "pin",
        "SQL": "S Q L",
        "JSON": "جَيْسُون",
        "Iteration": "إِتِرَيْشَن",
        "Iterations": "إِتِرَيْشَنْز",
        "Dune": "دْيُون",
        "Transaction": "تْرانْزَاكْشَن",
        "Reservation": "رِزِرْفَيْشَن",
        "Implementation": "إمبْلِمِنْتَيْشَن",
        "API": "A P I",
        "HTTP": "H T T P",
        "TF-IDF": "T F I D F",
        "GitHub": "Git Hub",
        "draw.io": "draw dot I O",
        "إزاي": "إزَّاي",
        "كده": "كِدَه",
        "الـ": "ال",
        "Circulation": "سِركْيولَيْشَن",
        "Diagram": "دَايَجْرام",
        "Diagrams": "دَايَجْرامز",
        "Gallery": "جاليري",
        "Checkout": "تْشِيك آوْت",
        "SQLite": "S Q L لايْت",
    }
    for word in sorted(spoken, key=len, reverse=True):
        text = re.sub(r"\b" + re.escape(word) + r"\b", spoken[word], text)
    return text.replace("الـ", "ال")


async def speak(arabic=False, selected=()):
    import edge_tts

    limit = asyncio.Semaphore(4)
    folder = FILM.parent / "arabic" if arabic else FILM
    folder.mkdir(exist_ok=True)
    lines = arabic_lines() if arabic else {}
    speaker, rate = (
        ("ar-EG-ShakirNeural", "+0%") if arabic else ("en-US-AndrewNeural", "+4%")
    )

    async def voice(name, _, text):
        if arabic:
            text = pronunciation(lines[name])
        target = folder / (name + ".mp3")
        pending = target.with_suffix(".partial.mp3")
        stamp = target.with_suffix(".txt")
        digest = hashlib.sha256(
            ((speaker + rate if arabic else "") + text).encode()
        ).hexdigest()
        if (
            stamp.exists()
            and stamp.read_text() == digest
            and target.exists()
            and target.stat().st_size > 2000
        ):
            return
        for attempt in range(10):
            try:
                async with limit:
                    await edge_tts.Communicate(text, speaker, rate=rate).save(
                        str(pending)
                    )
                assert pending.stat().st_size > 2000
                pending.replace(target)
                stamp.write_text(digest)
                print(name, flush=True)
                return
            except Exception as err:
                print(name, str(err)[:100], flush=True)
                if attempt == 9:
                    raise
                await asyncio.sleep(min(20, 2**attempt))

    results = await asyncio.gather(
        *(
            voice(*row)
            for key, (_, rows) in chapters.items()
            for row in rows
            if not selected or key in selected or row[0] in selected
        ),
        return_exceptions=True,
    )
    for result in results:
        if isinstance(result, Exception):
            raise result


if __name__ == "__main__":
    asyncio.run(speak("--arabic" in sys.argv, sys.argv[2:]))
