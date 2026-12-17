"""Generate the English narration for the walkthroughs with edge-tts."""

import asyncio
import hashlib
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


async def speak():
    import edge_tts

    limit = asyncio.Semaphore(4)

    async def voice(name, _, text):
        target = FILM / (name + ".mp3")
        stamp = target.with_suffix(".txt")
        digest = hashlib.sha256(text.encode()).hexdigest()
        if stamp.exists() and stamp.read_text() == digest and target.exists():
            return
        for attempt in range(6):
            try:
                async with limit:
                    await edge_tts.Communicate(
                        text, "en-US-AndrewNeural", rate="+4%"
                    ).save(str(target))
                assert target.stat().st_size > 2000
                stamp.write_text(digest)
                print(name, flush=True)
                return
            except Exception as err:
                print(name, str(err)[:100], flush=True)
                if attempt == 5:
                    raise
                await asyncio.sleep(2**attempt)

    await asyncio.gather(
        *(voice(*row) for _, rows in chapters.values() for row in rows)
    )


if __name__ == "__main__":
    asyncio.run(speak())
