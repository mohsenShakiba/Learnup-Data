#!/usr/bin/env python3
"""Render English dialogue with ElevenLabs as a full MP3, individual turns and timing metadata.

See workflows/audio.md for setup. Example from the project root:
    .venv-audio/bin/python scripts/generate_audio.py --level a1 --lessons 1
"""

import argparse
import base64
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RATE = 24000
TEMPO = 0.90
SENTENCE_MS = 460
REPLY_MS = 920
ANSWER_MS = 1040
MODEL = "eleven_v4"
VOICES = {
    "Sam": "l7kNoIfnJKPg7779LI2t",  # Eddie
    "Sara": "cgSgspJ2msm6clMCkdW9",  # Jessica
    "Alex": "cjVigY5qzO86Huf0OWal",  # Eric
    "Mia": "EXAVITQu4vr4xnSDxMaL",  # Sarah
}


def lesson_numbers(value):
    numbers = set()
    for part in value.split(","):
        match = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not match:
            raise argparse.ArgumentTypeError("Use lesson numbers or ranges, e.g. 1,3-5.")
        start, end = int(match[1]), int(match[2] or match[1])
        if not 1 <= start <= end <= 9999:
            raise argparse.ArgumentTypeError(f"Invalid lesson range: {part}")
        numbers.update(range(start, end + 1))
    return sorted(numbers)


def find_lesson(directory, number):
    files = [p for p in directory.glob("*.txt") if re.match(rf"^0*{number}(?:_|$)", p.stem)]
    if len(files) != 1:
        raise ValueError(f"Expected one lesson {number} in {directory}, found {len(files)}.")
    return files[0]


def read_lesson(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    turns = []
    for line in lines[1:]:
        line = line.strip()
        if line.startswith(("Vocabulary:", "Core Vocabs:", "Speakers:")):
            break
        match = re.fullmatch(r"([AB]):\s*(.*)", line)
        if not match:
            if line and (turns or re.match(r"^[A-Z]:", line)):
                raise ValueError(f"Unexpected dialogue line in {path}: {line}")
            continue
        speaker, text = match.groups()
        if re.search(r"[\u0600-\u06ff]", text):
            if not turns or re.search(r"[a-zA-Z]", text):
                raise ValueError(f"Expected English dialogue in {path}: {line}")
            break
        if not text:
            raise ValueError(f"Empty turn in {path}")
        turns.append((speaker, text))
    if not turns or {s for s, _ in turns} != {"A", "B"}:
        raise ValueError(f"No two-speaker English dialogue found in {path}.")
    return lines[0].strip(), turns


def read_cast(path):
    """Read the lesson's A/B assignments independently of who speaks first."""
    lines = path.read_text(encoding="utf-8-sig").rstrip().splitlines()
    speakers = [line.strip() for line in lines if line.strip().startswith("Speakers:")]
    if not speakers:
        if any(line.strip().startswith("Core Vocabs:") for line in lines):
            raise ValueError(f"Missing Speakers: line after Core Vocabs: in {path}")
        # Keep the original voices for lessons that haven't been converted yet.
        return {"A": "Sam", "B": "Sara"}
    if len(speakers) != 1 or speakers[0] != lines[-1].strip():
        raise ValueError(f"Expected one Speakers: line at the end of {path}")
    match = re.fullmatch(r"Speakers: A=(\w+), B=(\w+)", speakers[0])
    if not match:
        raise ValueError(f"Expected 'Speakers: A=Sam, B=Sara' format in {path}")
    a, b = match.groups()
    if a not in VOICES or b not in VOICES or a == b:
        raise ValueError(f"Choose two different characters from {', '.join(VOICES)} in {path}")
    return {"A": a, "B": b}


def lesson_turns(level, number):
    path = find_lesson(ROOT / "lessons" / level, number)
    title, dialogue = read_lesson(path)
    cast = read_cast(path)
    turns = [
        {"speaker": speaker, "voice": VOICES[cast[speaker]], "text": text, "file": f"{i:02d}.mp3"}
        for i, (speaker, text) in enumerate(dialogue, start=1)
    ]
    return title, turns


def request_body(turns):
    inputs = [{"text": t["text"], "voice_id": t["voice"]} for t in turns]
    if sum(len(t["text"]) for t in inputs) > 2000:
        raise ValueError("This dialogue exceeds the 2,000-character single-request limit.")
    return json.dumps({"model_id": MODEL, "inputs": inputs, "language_code": "en"}).encode()


def source_path(output, turns):
    digest = hashlib.sha256(request_body(turns)).hexdigest()
    return output / ".elevenlabs" / f"{RATE}-{digest}.json"


def save_source(path, data):
    # Keep the original take for future edits to timing, without retaining credentials.
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ("audio_base64", "voice_segments", "alignment", "pause_cues")
    with tempfile.TemporaryDirectory(dir=path.parent) as tmp:
        stage = Path(tmp) / path.name
        stage.write_text(json.dumps({k: data[k] for k in fields if k in data}), encoding="utf-8")
        stage.replace(path)


def elevenlabs_source(turns, path, force=False):
    if not force and path.is_file():
        return json.loads(path.read_text(encoding="utf-8"))
    key = os.environ.get("ELEVENLABS_API_KEY", "").strip()
    key_file = Path.home() / ".elevenlabs-api-key"
    if not key and key_file.is_file():
        key = key_file.read_text().strip()
    if not key:
        raise ValueError("Set ELEVENLABS_API_KEY or save the key in ~/.elevenlabs-api-key.")
    request = Request(
        f"https://api.elevenlabs.io/v1/text-to-dialogue/with-timestamps?output_format=pcm_{RATE}",
        headers={"xi-api-key": key, "Content-Type": "application/json"},
        data=request_body(turns),
    )
    try:
        with urlopen(request, timeout=180) as response:
            data = json.load(response)
    except HTTPError as exc:
        detail = exc.read(500).decode(errors="replace").replace(key, "[redacted]")
        raise RuntimeError(f"ElevenLabs HTTP {exc.code}: {detail}") from exc
    if not data.get("audio_base64") or not data.get("voice_segments"):
        raise ValueError("Missing speech or speaker timestamps in ElevenLabs response.")
    save_source(path, data)
    return data


def segment_bounds(segments, turns, length):
    """Group split voice segments by input and reject missing or overlapping replies."""
    bounds = []
    for segment in segments:
        index = segment["dialogue_input_index"]
        start = round(segment["start_time_seconds"] * RATE)
        end = round(segment["end_time_seconds"] * RATE)
        # Eleven v4 can include a little trailing silence in the final timestamp
        # beyond the returned PCM. Only trim this overrun on the very last turn.
        if index == len(turns) - 1 and length < end <= length + RATE // 10:
            end = length
        if (not 0 <= index < len(turns) or turns[index]["voice"] != segment["voice_id"]
                or not 0 <= start < end <= length):
            raise ValueError("Invalid ElevenLabs voice or timestamps.")
        if bounds and index == len(bounds) - 1 and start >= bounds[-1][0]:
            bounds[-1] = (bounds[-1][0], max(end, bounds[-1][1]))
        elif index == len(bounds) and (not bounds or start >= bounds[-1][1]):
            bounds.append((start, end))
        else:
            raise ValueError("Overlapping or out-of-order dialogue turns.")
    if len(bounds) != len(turns):
        raise ValueError("Missing ElevenLabs dialogue turns.")
    return bounds


class Pause(NamedTuple):
    cut_ms: int
    quiet_ms: int
    target_ms: int
    new_turn: bool


def quiet_intervals(samples, threshold_db):
    """Locate room tone in 5 ms windows, excluding brief gaps inside words."""
    import numpy as np

    frame = RATE // 200
    windows = samples[:len(samples) // frame * frame].reshape(-1, frame)
    quiet = np.mean(windows**2, axis=1) < 10 ** (threshold_db / 10)
    edges = np.flatnonzero(np.diff(np.r_[False, quiet, False])).reshape(-1, 2)
    return [(int(a) * 5, int(b) * 5) for a, b in edges if b - a >= 8]


def find_pauses(samples, turns, bounds, alignment):
    """Use text timestamps as anchors, then cut inside actual quiet intervals."""
    quiet = quiet_intervals(samples, -51)
    soft = quiet_intervals(samples, -42)
    ends = alignment.get("character_end_times_seconds", [])
    text = "".join(t["text"] for t in turns)
    if "".join(alignment.get("characters", [])) != text or len(ends) != len(text):
        ends = []  # Text normalization can change offsets. Keep natural sentence gaps.

    pauses = []
    offset = 0
    for i, (turn, (_, end)) in enumerate(zip(turns, bounds)):
        line = turn["text"]
        anchors = []
        if ends:
            for mark in re.finditer(r"[.!?](?=\s+\S)", line):
                anchors.append((round(1000 * ends[offset + mark.start()]), SENTENCE_MS, False))
        offset += len(line)
        if i < len(turns) - 1:
            boundary = (end + bounds[i + 1][0]) // 2
            target = ANSWER_MS if line.endswith("?") else REPLY_MS
            anchors.append((round(1000 * boundary / RATE), target, True))

        for anchor, target, new_turn in anchors:
            # Alignment can be early or late, especially on final consonants.
            previous = pauses[-1].cut_ms if pauses else 0
            for intervals in (quiet, soft):
                candidates = [
                    (a, b) for a, b in intervals
                    if a - 120 <= anchor <= b + 120 and (a + b) // 2 > previous + 120
                    and b < len(samples) * 1000 / RATE
                ]
                if candidates:
                    a, b = min(candidates, key=lambda pair: abs(sum(pair) / 2 - anchor))
                    pauses.append(Pause((a + b) // 2, b - a, target, new_turn))
                    break
            else:
                if new_turn:
                    raise ValueError(f"No clean break after turn {i + 1} near {anchor} ms.")
                # A connected phrase sounds better intact than cut mid-word.
    return pauses


def render_phrase(samples):
    """Match the approved preview's gain, short edge fades and pitch-preserving tempo."""
    import numpy as np

    phrase = samples.copy()
    peak = np.max(np.abs(phrase))
    if peak < 0.003 or len(phrase) < RATE // 20:
        raise ValueError("Received empty or invalid speech.")
    phrase *= min(0.83 / peak, 0.081 / np.sqrt(np.mean(phrase**2)))
    fade = RATE * 3 // 1000
    phrase[:fade] *= np.linspace(0, 1, fade)
    phrase[-fade:] *= np.linspace(1, 0, fade)
    pcm = (phrase * 32767).astype("<i2").tobytes()
    return ffmpeg(pcm, "-af", f"atempo={TEMPO},afade=t=in:d=0.002", "-f", "s16le", "-")


def render_turns(data, turns):
    """Yield each replay clip and the silence to insert before the next speaker."""
    import numpy as np

    raw = base64.b64decode(data["audio_base64"], validate=True)
    samples = np.frombuffer(raw, dtype="<i2") / 32768
    bounds = segment_bounds(data["voice_segments"], turns, len(samples))
    if "pause_cues" in data:
        # Manually timed takes retain the exact cuts and pauses approved on review.
        pauses = [Pause(**cue) for cue in data["pause_cues"]]
    else:
        pauses = find_pauses(samples, turns, bounds, data.get("alignment") or {})
    if sum(p.new_turn for p in pauses) != len(turns) - 1:
        raise ValueError("Expected one clip per dialogue turn.")

    start = 0
    clip = bytearray()
    for pause in pauses:
        cut = round(pause.cut_ms * RATE / 1000)
        if not start < cut < len(samples):
            raise ValueError("Invalid pause position.")
        clip.extend(render_phrase(samples[start:cut]))
        # Both halves of the original quiet interval are already in the audio.
        extra_ms = max(0, pause.target_ms - pause.quiet_ms / TEMPO)
        gap = bytes(round(extra_ms * RATE / 1000) * 2)
        if pause.new_turn:
            yield bytes(clip), gap
            clip.clear()
        else:
            clip.extend(gap)
        start = cut
    clip.extend(render_phrase(samples[start:]))
    yield bytes(clip), b""


def ffmpeg(pcm, *args):
    from imageio_ffmpeg import get_ffmpeg_exe

    result = subprocess.run(
        [get_ffmpeg_exe(), "-v", "error", "-f", "s16le", "-ar", str(RATE), "-ac", "1", "-i", "-", *args],
        input=pcm, capture_output=True,
        env={name: value for name, value in os.environ.items() if name != "ELEVENLABS_API_KEY"},
    )
    if result.returncode:
        raise RuntimeError(result.stderr.decode(errors="replace"))
    return result.stdout


def decoded_ms(path):
    """Measure the actual MP3 timeline, including any trailing encoder padding."""
    from imageio_ffmpeg import get_ffmpeg_exe

    samples = subprocess.check_output(
        [get_ffmpeg_exe(), "-v", "error", "-i", str(path), "-f", "s16le", "-"],
        env={name: value for name, value in os.environ.items() if name != "ELEVENLABS_API_KEY"},
    )
    return round(len(samples) * 1000 / (2 * RATE))


def write_audio(directory, metadata, data):
    turns = metadata["turns"]
    full = bytearray()
    for turn, (clip, gap) in zip(turns, render_turns(data, turns), strict=True):
        if not clip:
            raise ValueError("Empty audio clip.")
        turn["start_ms"] = round(len(full) * 1000 / (2 * RATE))
        full.extend(clip)
        turn["end_ms"] = round(len(full) * 1000 / (2 * RATE))
        full.extend(gap)
    track = directory / "conversation.mp3"
    ffmpeg(full, "-b:a", "112k", str(track))
    metadata["duration_ms"] = turns[-1]["end_ms"] = decoded_ms(track)

    # Use exact millisecond boundaries for replay. At 24 kHz an MP3 frame
    # spans 24 ms. A 1 ms remainder can acquire another millisecond of padding.
    # Move that boundary in the surrounding silence, keeping the master intact.
    full.extend(bytes(2 * RATE * 3 // 1000))
    for turn in turns:
        if (turn["end_ms"] - turn["start_ms"]) % 24 == 1:
            if turn is turns[-1]:
                turn["start_ms"] -= 1
            else:
                turn["end_ms"] += 1
        start = turn["start_ms"] * 2 * RATE // 1000
        end = turn["end_ms"] * 2 * RATE // 1000
        ffmpeg(full[start:end], "-b:a", "112k", str(directory / turn["file"]))
    (directory / "metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


def generate(args, number):
    title, turns = lesson_turns(args.level, number)
    source = source_path(args.output, turns)
    metadata = {
        "level": args.level, "lesson": number, "title": title, "provider": "elevenlabs",
        "model": MODEL, "sample_rate_hz": RATE, "tempo": TEMPO,
        "conversation": "conversation.mp3", "turns": turns,
    }
    folder = args.output / args.level / str(number)
    label = f"{args.level}/{number} {title} ({len(turns)} turns, ElevenLabs)"
    if args.dry_run:
        characters = {voice: name for name, voice in VOICES.items()}
        cast = {t["speaker"]: characters[t["voice"]] for t in turns}
        label += f" [A={cast['A']}, B={cast['B']}]"
    # Avoid another paid request when only the script or Persian translation changes.
    settings = [metadata, SENTENCE_MS, REPLY_MS, ANSWER_MS]
    metadata["fingerprint"] = hashlib.sha256(json.dumps(settings, sort_keys=True).encode()).hexdigest()
    manifest = folder / "metadata.json"
    old = json.loads(manifest.read_text(encoding="utf-8")) if manifest.exists() else {}
    files = ["conversation.mp3", *(t["file"] for t in turns)]
    if (not args.force and not args.reprocess and old.get("fingerprint") == metadata["fingerprint"]
            and all((folder / f).is_file() and (folder / f).stat().st_size for f in files)):
        print(f"SKIP {label} (unchanged)")
        return
    if args.reprocess and not source.is_file():
        raise ValueError(f"No cached ElevenLabs take for {label}.")
    if args.dry_run:
        action = "new take" if args.force or not source.is_file() else "cached take"
        print(f"PLAN {label} -> {folder} ({action})")
        return
    from imageio_ffmpeg import get_ffmpeg_exe
    import numpy  # Check both audio dependencies before sending a paid request.

    get_ffmpeg_exe()
    print(f"RENDER {label}", flush=True)
    folder.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=folder.parent) as temp:
        stage = Path(temp)
        data = elevenlabs_source(turns, source, force=args.force)
        write_audio(stage, metadata, data)
        folder.mkdir(exist_ok=True)
        for name in [*files, "metadata.json"]:
            (stage / name).replace(folder / name)
        for turn in old.get("turns", []):
            name = turn.get("file", "")
            if name not in files and re.fullmatch(r"\d+\.mp3", name):
                (folder / name).unlink(missing_ok=True)
    print(f"OK {folder / 'conversation.mp3'} ({metadata['duration_ms'] / 1000:.2f}s)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--level", default="a1", choices=["a1", "a2", "b1", "b2", "c1"])
    parser.add_argument("--lessons", required=True, type=lesson_numbers, help="e.g. 1 or 1-5,7")
    parser.add_argument("--output", type=Path, default=ROOT / "audio")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--force", action="store_true", help="Request a fresh paid ElevenLabs take.")
    mode.add_argument("--reprocess", action="store_true", help="Rebuild only from cached takes, offline.")
    parser.add_argument("--dry-run", action="store_true", help="Check lessons without generating audio.")
    args = parser.parse_args()
    try:
        for number in args.lessons:
            generate(args, number)
    except ImportError as exc:
        sys.exit(f"{exc}. Install scripts/requirements-audio.txt using Python 3.10–3.13.")
    except (OSError, RuntimeError, ValueError, KeyError) as exc:
        sys.exit(f"Audio generation failed: {exc}")


if __name__ == "__main__":
    main()
