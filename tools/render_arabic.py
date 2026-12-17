"""Time the English visuals to the Arabic lecture and embed chapter markers."""

import json
import subprocess
import sys
import wave

import numpy as np
from PIL import Image

from narrate import FILM, arabic_lines, chapters
from render import FF, FPS, H, OUT, RATE, W, compose, timestamp

AUDIO = FILM.parent / "arabic"
SAMPLES = RATE // FPS


def narration(name):
    source = AUDIO / (name + ".mp3")
    raw = subprocess.check_output(
        [
            FF,
            "-v",
            "error",
            "-xerror",
            "-i",
            str(source),
            "-af",
            "atempo=1.05",
            "-f",
            "s16le",
            "-ac",
            "1",
            "-ar",
            str(RATE),
            "-",
        ]
    )
    # Leave short pauses intact. Cap long silences between sentences.
    audio = np.frombuffer(raw, dtype="<i2")
    step = RATE // 100
    windows = audio[: len(audio) // step * step].reshape(-1, step)
    active = np.flatnonzero(np.max(np.abs(windows.astype(np.int32)), axis=1) > 65)
    assert len(active) > 100, name
    start = max(0, active[0] - 9)
    pieces = []
    for a, b in zip(active[:-1], active[1:]):
        if b - a > 55:
            pieces.append(windows[start : a + 26])
            start = b - 22
    pieces.append(windows[start : active[-1] + 16])
    voice = np.concatenate(pieces).tobytes()
    audio = bytes(int(0.16 * RATE) * 2) + voice + bytes(int(0.44 * RATE) * 2)
    return audio + bytes(-len(audio) % (2 * SAMPLES))


def time_scenes():
    lines = arabic_lines()
    names = {n for _, rows in chapters.values() for n, _, _ in rows}
    assert lines.keys() == names
    missing = [
        name
        for name in names
        if not (AUDIO / (name + ".txt")).exists()
        or not (AUDIO / (name + ".mp3")).stat().st_size
    ]
    if missing:
        raise RuntimeError("Missing audio for " + ", ".join(sorted(missing)))
    items, scenes = [], []
    cues, metadata = ["WEBVTT\n"], [";FFMETADATA1", "title=Folio | Arabic presentation"]
    with wave.open(str(AUDIO / "lecture.wav"), "wb") as stream:
        stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
        for number, (title, rows) in enumerate(chapters.values(), 1):
            begin = stream.getnframes() / RATE
            for index, (name, label, english) in enumerate(rows, 1):
                start = stream.getnframes() / RATE
                audio = narration(name)
                stream.writeframes(audio)
                stop = stream.getnframes() / RATE
                seconds = stop - start
                assert 3 < seconds < 40, (name, seconds)
                scenes.append(
                    (name, label, number, index, english, round(seconds * FPS))
                )
                items.append(
                    dict(
                        time=round(start, 3),
                        chapter=title,
                        label=label,
                        text=lines[name],
                    )
                )
                cues.append(
                    f"{timestamp(start)} --> {timestamp(stop)}\n{lines[name]}\n"
                )
            metadata.extend(
                [
                    "[CHAPTER]",
                    "TIMEBASE=1/1000",
                    f"START={round(begin * 1000)}",
                    f"END={round(stop * 1000)}",
                    "title=" + title,
                ]
            )
            print(timestamp(begin), title, flush=True)
    (AUDIO / "markers.txt").write_text("\n".join(metadata) + "\n", encoding="utf8")
    (OUT / "arabic.vtt").write_text("\n".join(cues), encoding="utf8")
    movie = dict(
        key="arabic", title="Arabic presentation", duration=round(stop, 3), items=items
    )
    (OUT / "arabic.js").write_text(
        "window.arabicFilm = "
        + json.dumps(movie, ensure_ascii=False, indent=2)
        + ";\n",
        encoding="utf8",
    )
    print("Total", timestamp(stop), flush=True)
    return scenes


def encode(scenes):
    output = AUDIO / "arabic.mp4"
    args = [
        FF,
        "-v",
        "error",
        "-y",
        "-f",
        "rawvideo",
        "-pixel_format",
        "rgb24",
        "-video_size",
        f"{W}x{H}",
        "-framerate",
        str(FPS),
        "-i",
        "-",
        "-i",
        str(AUDIO / "lecture.wav"),
        "-f",
        "ffmetadata",
        "-i",
        str(AUDIO / "markers.txt"),
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-map_metadata",
        "2",
        "-map_chapters",
        "2",
        "-metadata:s:a:0",
        "language=ara",
        "-c:v",
        "libx264",
        "-pix_fmt",
        "yuv420p",
        "-threads",
        "4",
        "-preset",
        "veryfast",
        "-crf",
        "20",
        "-g",
        "90",
        "-c:a",
        "aac",
        "-b:a",
        "80k",
        "-movflags",
        "+faststart",
        str(output),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as encoder:
        for name, label, number, index, english, duration in scenes:
            a, b = [
                compose(name, label, number, index, english, end)
                for end in (False, True)
            ]
            if index == 1:
                print("Encoding chapter", number, flush=True)
            # Change only the progress strip on static frames.
            strip = 860 * W * 3
            raw = [bytearray(frame.tobytes()) for frame in (a, b)]
            for n in range(duration):
                t = min(1, max(0, (n - duration * 0.48) / 2))
                pixels = (
                    raw[0]
                    if t == 0
                    else raw[1]
                    if t == 1
                    else bytearray(Image.blend(a, b, t).tobytes())
                )
                width = round(W * (n + 1) / duration)
                bar = bytes.fromhex("edbc77") * width + bytes.fromhex("425454") * (
                    W - width
                )
                pixels[strip : strip + W * 12] = bar * 4
                encoder.stdin.write(pixels)
        encoder.stdin.close()
        assert encoder.wait() == 0
    output.replace(OUT / "arabic.mp4")


if __name__ == "__main__":
    timeline = time_scenes()
    if "--timings-only" not in sys.argv:
        encode(timeline)
