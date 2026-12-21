#!/usr/bin/python3 -I
"""Restricted server-side receiver, called only for the Learnup API key's audio command."""

import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import signal
import sys
import tempfile


def checksum(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def receive(root, source, reply):
    request = json.loads(source.readline(65536))
    level, lesson, files = request["level"], request["lesson"], request["files"]
    if not re.fullmatch(r"[abc][12]", level) or type(lesson) is not int or not 1 <= lesson <= 9999:
        raise ValueError("Invalid lesson")
    if not isinstance(files, dict) or not 3 <= len(files) <= 500:
        raise ValueError("Invalid recording count")
    clips = [f"{n:02d}.mp3" for n in range(1, len(files) - 1)]
    names = [*clips, "conversation.mp3", "metadata.json"]
    if set(files) != set(names):
        raise ValueError("Unexpected filenames")
    for size, digest in files.values():
        if type(size) is not int or size <= 0 or not re.fullmatch("[a-f0-9]{64}", digest):
            raise ValueError("Invalid file size or checksum")
    if sum(s for s, _ in files.values()) > 128 * 1024**2 or files["metadata.json"][0] > 1024**2:
        raise ValueError("Lesson too large")

    folder = root / level / str(lesson)
    folder.mkdir(parents=True, exist_ok=True)
    # Hold a per-lesson lock while comparing, receiving and installing the files.
    with (folder / ".lock").open("a") as lock, tempfile.TemporaryDirectory(dir=folder) as tmp:
        fcntl.flock(lock, fcntl.LOCK_EX)
        changed = [n for n in names if not (folder / n).is_file() or checksum(folder / n) != files[n][1]]
        print(json.dumps(changed), file=reply, flush=True)
        stage = Path(tmp)
        for name in changed:
            size, digest = files[name]
            with (stage / name).open("xb") as dest:
                while size:
                    chunk = source.read(min(256 * 1024, size))
                    if not chunk:
                        raise ValueError("Incomplete upload")
                    dest.write(chunk)
                    size -= len(chunk)
            if checksum(stage / name) != digest:
                raise ValueError("Checksum mismatch")
        meta = "metadata.json"
        info = json.loads(((stage if meta in changed else folder) / meta).read_bytes())
        if (info["level"], info["lesson"], info["conversation"], [t["file"] for t in info["turns"]]) != (
                level, lesson, "conversation.mp3", clips):
            raise ValueError("Metadata does not match upload")
        # Validate every file before switching any of them. Publish the manifest last.
        for name in changed:
            (stage / name).replace(folder / name)
        if any(checksum(folder / n) != files[n][1] for n in names):
            raise ValueError("Installed checksum mismatch")
        print("verified", file=reply, flush=True)


if __name__ == "__main__":
    if os.getuid() == 0 or os.environ.get("SSH_ORIGINAL_COMMAND") != "audio":
        sys.exit("Requires the restricted audio command")
    signal.alarm(180)
    os.umask(0o022)
    receive(Path("/srv/learnup/audio"), sys.stdin.buffer, sys.stdout)
