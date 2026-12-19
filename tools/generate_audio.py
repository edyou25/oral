"""Build static practice clips. Run with --check for a dependency-free offline check."""

import argparse
import asyncio
import hashlib
import json
import re
import subprocess
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
LESSONS = ROOT / "lessons"
AUDIO = ROOT / "audio"
VOICES = {
    "en": ({"A": "en-GB-HollieNeural", "B": "en-GB-OliverNeural"}, "-5%"),
    "yue": ({"A": "zh-HK-HiuMaanNeural", "B": "zh-HK-WanLungNeural"}, "-4%"),
}


def spoken_text(lang, text):
    # Spell out the room number, even when it occurs in a Cantonese sentence.
    if lang == "yue":
        return text.replace("QR511", "Q R 五一一")
    return (text.replace("QR511", "Q R five one one").replace("PolyU", "Poly U")
            .replace("HK$500", "five hundred Hong Kong dollars")
            .replace("12:30", "twelve thirty").replace("5:30", "five thirty"))


def practice_lines(path):
    headings = []
    sections = []
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if line.startswith("【") and line.endswith("】"):
            headings.append("Notes" if line == "【Note】" else line[1:-1])
            sections.append([])
        elif line and sections:
            sections[-1].append(line)
        elif line:
            raise ValueError(f"{path}: expected a heading before the first line")
    if headings != ["Scene", "Roles"] + ["Vocabulary", "Demo", "Notes"] * 2:
        raise ValueError(f"{path}: expected a scene, roles and two practice languages")

    for lang, start in (("en", 2), ("yue", 5)):
        words, demo, notes = sections[start:start + 3]
        if len(notes) % 2:
            raise ValueError(f"{path}: each note needs an example and an explanation")
        turns = [line.partition(" | ")[0] for line in demo]
        for index, turn in enumerate(turns):
            yield lang, "AB"[index % 2], turn
        # Keep the original speaker for examples taken from the dialogue.
        terms = [word.partition(" — ")[0] for word in words]
        for line in terms + notes[::2]:
            text = line.partition(" | ")[0]
            speaker = next(("AB"[i % 2] for i, turn in enumerate(turns) if text in turn), "A")
            yield lang, speaker, text


def plan():
    catalog = {lang: {"A": {}, "B": {}} for lang in VOICES}
    clips = {}
    for day in (LESSONS / "index.txt").read_text(encoding="utf-8").split():
        for lang, speaker, text in practice_lines(LESSONS / f"{day}.txt"):
            voices, rate = VOICES[lang]
            job = (voices[speaker], rate, spoken_text(lang, text))
            key = hashlib.sha256("\n".join(job).encode()).hexdigest()[:16]
            catalog[lang][speaker][text] = key
            clips[AUDIO / lang / f"{key}.mp3"] = job
    return json.dumps(catalog, ensure_ascii=False, indent=2, sort_keys=True) + "\n", clips


def prepare(source, target):
    """Keep short margins, shorten long gaps between sentences and match voice levels."""
    import imageio_ffmpeg

    def run(args, data=None):
        return subprocess.run(
            [imageio_ffmpeg.get_ffmpeg_exe(), "-nostdin", "-hide_banner", "-nostats", *args],
            input=data, capture_output=True, check=True,
        )

    rate = 24_000
    pcm = ["-f", "s16le", "-ar", str(rate), "-ac", "1"]
    decoded = run(["-i", str(source), "-af", "silencedetect=n=-51dB:d=0.06", *pcm, "-"])
    samples = memoryview(decoded.stdout).cast("h")
    log = decoded.stderr.decode()

    def boundaries(tag):
        times = re.findall(rf"silence_{tag}: ([0-9.e+-]+)", log)
        return [round(float(t) * rate) for t in times]

    starts, ends = boundaries("start"), boundaries("end")
    if not ends or len(starts) != len(ends) or ends[-1] < len(samples) - rate * .05:
        raise ValueError("Missing end of speech")

    parts = []
    start, end = 0, len(samples)
    for a, b in zip(starts, ends):
        if a < rate * .01:
            start = max(0, b - round(rate * .055))
        elif b >= end - rate * .01:
            end = min(end, a + round(rate * .135))
        elif b - a > rate * .6:
            half = round(rate * (.345 if parts else .275) / 2)
            parts.append(samples[start:a + half])
            start = b - half
    data = b"".join([*parts, samples[start:end]])
    stats = run([*pcm, "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"], data)
    report = stats.stderr.decode()
    loudness = float(re.findall(r"I: +(-?[\d.]+) LUFS", report)[-1])
    peak = float(re.findall(r"Peak: +(-?[\d.]+) dBFS", report)[-1])
    gain = min(-19.5 - loudness, -2.0 - peak)
    run([*pcm, "-i", "-", "-af", f"volume={gain:.2f}dB", "-codec:a", "libmp3lame",
         "-b:a", "96k", "-map_metadata", "-1", str(target)], data)


async def generate(missing, jobs):
    import edge_tts

    slots = asyncio.Semaphore(jobs)
    completed = 0
    failed = {}

    async def render(path, voice, rate, text):
        nonlocal completed
        async with slots:
            path.parent.mkdir(parents=True, exist_ok=True)
            for attempt in range(3):
                try:
                    with tempfile.TemporaryDirectory(dir=path.parent) as work:
                        raw, ready = Path(work) / "raw.mp3", Path(work) / "ready.mp3"
                        speech = edge_tts.Communicate(text, voice, rate=rate,
                                                      connect_timeout=15, receive_timeout=30)
                        await asyncio.wait_for(speech.save(str(raw)), timeout=75)
                        prepare(raw, ready)
                        ready.replace(path)
                    completed += 1
                    if completed % 10 == 0 or completed == len(missing):
                        print(f"Generated {completed}/{len(missing)}", flush=True)
                    return
                except Exception as error:
                    print(f"{path.name}: {type(error).__name__} (attempt {attempt + 1})", flush=True)
                    if attempt == 2:
                        failed[path] = (voice, rate, text)
                        return
                    await asyncio.sleep(3 * 2 ** attempt)

    await asyncio.gather(*(render(path, *job) for path, job in missing.items()))
    if failed:
        # Finish the other lines before retrying temporarily unavailable clips.
        retry, failed = failed, {}
        print(f"Retrying {len(retry)} clips", flush=True)
        await asyncio.sleep(15)
        for path, job in retry.items():
            await render(path, *job)
        if failed:
            raise SystemExit(f"{len(failed)} clips still missing. Re-run to resume.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="only check the index and MP3 files")
    parser.add_argument("--jobs", type=int, choices=(1, 2, 3), default=2)
    args = parser.parse_args()
    catalog, clips = plan()
    index = AUDIO / "index.json"
    missing = {p: job for p, job in clips.items() if not p.is_file() or not p.stat().st_size}
    print(f"{len(clips)} clips, {len(missing)} missing", flush=True)
    if args.check:
        if missing or not index.is_file() or index.read_text(encoding="utf-8") != catalog:
            raise SystemExit("Run tools/generate_audio.py to update the audio.")
        return
    if missing:
        asyncio.run(generate(missing, args.jobs))
    AUDIO.mkdir(exist_ok=True)
    index.write_text(catalog, encoding="utf-8")


if __name__ == "__main__":
    main()
