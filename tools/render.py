"""Build narrated H.264 chapters from the captured rehearsal and PDF pages."""

import json
import subprocess
import sys
import wave

import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
from narrate import chapters, FILM, ROOT

OUT = ROOT / "docs" / "videos"
OUT.mkdir(exist_ok=True)
FF = imageio_ffmpeg.get_ffmpeg_exe()
RATE, FPS = 24000, 6
W, H = 1440, 980
font = ImageFont.truetype("segoeui.ttf", 24)
bold = ImageFont.truetype("segoeuib.ttf", 21)
small = ImageFont.truetype("segoeuib.ttf", 16)


def timestamp(seconds):
    ms = round(seconds * 1000)
    return f"00:{ms // 60000:02}:{ms // 1000 % 60:02}.{ms % 1000:03}"


def compose(name, label, number, index, text, end):
    image = Image.new("RGB", (W, H), "#0e1b1d")
    extra = name + ("-b" if end else "-a")
    path = FILM / (extra + ".png")
    frame = Image.open(path if path.exists() else FILM / (name + ".png")).convert("RGB")
    if frame.height > 865:
        y = frame.height - 860 if end else 0
        frame = frame.crop((0, y, frame.width, y + 860))
    image.paste(frame, ((W - frame.width) // 2, 0))
    d = ImageDraw.Draw(image)
    d.rectangle((0, 860, W, H), fill="#0e1b1d")
    d.text(
        (34, 880),
        f"F O L I O    /    {number:02}    ·    {index:02}",
        font=small,
        fill="#e2b77d",
    )
    d.text((34, 915), label, font=bold, fill="#ffefd8")
    assert bold.getlength(label) < 365, label
    d.line((410, 887, 410, 952), fill="#546561")
    lines = [""]
    for word in text.split():
        if font.getlength(lines[-1] + " " + word) > 950:
            lines.append("")
        lines[-1] = (lines[-1] + " " + word).strip()
    assert len(lines) <= 3
    d.multiline_text(
        (442, 902 - 16 * (len(lines) - 1)),
        "\n".join(lines),
        font=font,
        fill="#f6f6eb",
        spacing=6,
    )
    return image


def render(key, number, title, rows, encode):
    pcm = bytearray()
    frames, cues = [], ["WEBVTT\n"]
    items = []
    for i, (name, label, text) in enumerate(rows, 1):
        samples = subprocess.check_output(
            [
                FF,
                "-loglevel",
                "error",
                "-i",
                str(FILM / (name + ".mp3")),
                "-f",
                "s16le",
                "-ac",
                "1",
                "-ar",
                str(RATE),
                "-",
            ]
        )
        assert len(samples) > 2 * RATE * 2, name
        start = len(pcm) / (2 * RATE)
        pcm.extend(bytes(RATE // 2))
        pcm.extend(samples)
        pcm.extend(bytes(RATE))
        pcm.extend(bytes(-len(pcm) % (2 * RATE // FPS)))
        stop = len(pcm) / (2 * RATE)
        items.append(dict(time=round(start, 3), label=label, text=text))
        cues.append(f"{timestamp(start)} --> {timestamp(stop)}\n{text}\n")
        if encode:
            frames.append((name, label, i, text, round((stop - start) * FPS)))
    if encode:
        (OUT / (key + ".vtt")).write_text("\n".join(cues), encoding="utf8")
        audio = FILM / (key + ".wav")
        with wave.open(str(audio), "wb") as stream:
            stream.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            stream.writeframes(pcm)
        encoder = subprocess.Popen(
            [
                FF,
                "-loglevel",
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
                str(audio),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-threads",
                "4",
                "-preset",
                "veryfast",
                "-crf",
                "19",
                "-g",
                "72",
                "-c:a",
                "aac",
                "-b:a",
                "72k",
                "-movflags",
                "+faststart",
                str(OUT / (key + ".mp4")),
            ],
            stdin=subprocess.PIPE,
        )
        for name, label, i, text, duration in frames:
            a, b = [compose(name, label, number, i, text, end) for end in (False, True)]
            if i == 1:
                a.resize((720, 490), Image.Resampling.LANCZOS).save(
                    OUT / (key + ".webp"), quality=86
                )
            for n in range(duration):
                factor = min(1, max(0, (n - duration * 0.48) / 2))
                image = (
                    a
                    if factor == 0
                    else b
                    if factor == 1
                    else Image.blend(a, b, factor)
                ).copy()
                d = ImageDraw.Draw(image)
                d.rectangle((0, 860, W, 863), fill="#425454")
                d.rectangle(
                    (0, 860, round(W * (n + 1) / duration), 863), fill="#edbc77"
                )
                encoder.stdin.write(image.tobytes())
        encoder.stdin.close()
        assert encoder.wait() == 0
    print(key, stop, flush=True)
    return dict(key=key, title=title, duration=round(stop, 3), items=items)


if __name__ == "__main__":
    manifest = []
    for number, (key, (title, rows)) in enumerate(chapters.items(), 1):
        if len(sys.argv) > 1 and key not in sys.argv and "index" not in sys.argv:
            continue
        manifest.append(
            render(key, number, title, rows, len(sys.argv) == 1 or key in sys.argv)
        )
    if len(manifest) == len(chapters):
        listing = FILM / "chapters.ffconcat"
        audio = FILM / "presentation.wav"
        playlist = []
        cues = ["WEBVTT\n"]
        with wave.open(str(audio), "wb") as final:
            final.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
            for chapter in manifest:
                key = chapter["key"]
                start = final.getnframes() / RATE
                chapter["start"] = round(start, 3)
                with wave.open(str(FILM / (key + ".wav")), "rb") as wav:
                    duration = wav.getnframes() / RATE
                    final.writeframes(wav.readframes(wav.getnframes()))
                playlist.append(
                    f"file '../../docs/videos/{key}.mp4'\nduration {duration:.9f}"
                )
                for i, point in enumerate(chapter["items"]):
                    finish = (
                        chapter["items"][i + 1]["time"]
                        if i + 1 < len(chapter["items"])
                        else duration
                    )
                    cues.append(
                        f"{timestamp(start + point['time'])} --> {timestamp(start + finish)}\n{point['text']}\n"
                    )
        listing.write_text("\n".join(playlist) + "\n", encoding="utf8")
        (OUT / "presentation.vtt").write_text("\n".join(cues), encoding="utf8")
        subprocess.run(
            [
                FF,
                "-loglevel",
                "error",
                "-y",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                str(listing),
                "-i",
                str(audio),
                "-map",
                "0:v",
                "-map",
                "1:a",
                "-c:v",
                "copy",
                "-c:a",
                "aac",
                "-b:a",
                "72k",
                "-movflags",
                "+faststart",
                str(OUT / "presentation.mp4"),
            ],
            check=True,
        )
        (OUT / "index.js").write_text(
            "window.chapters = " + json.dumps(manifest, indent=2) + ";\n",
            encoding="utf8",
        )
