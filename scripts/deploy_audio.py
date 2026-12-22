"""Publish verified lesson recordings using the existing Learnup deployment key and .pgpass."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import psycopg

from generate_audio import ROOT, lesson_numbers, lesson_turns

HOST = "94.184.25.132"
KEYS = Path.home() / ".ssh" / "learnup-test"


def prepare(level, number):
    title, turns = lesson_turns(level, number)
    directory = ROOT / "audio" / level / str(number)
    manifest = directory / "metadata.json"
    meta = json.loads(manifest.read_bytes())
    if (meta["level"], meta["lesson"], meta["title"], meta["conversation"]) != (
            level, number, title, "conversation.mp3") or len(meta["turns"]) != len(turns):
        raise ValueError(f"Incorrect metadata for {level}/{number}")
    end = 0
    for turn, actual in zip(turns, meta["turns"], strict=True):
        if any(turn[k] != actual[k] for k in ("speaker", "voice", "text", "file")):
            raise ValueError(f"Stale recording for {title} ({turn['file']})")
        if not end <= actual["start_ms"] < actual["end_ms"] <= meta["duration_ms"]:
            raise ValueError(f"Invalid timing for {title}")
        end = actual["end_ms"]
    files = {}
    for name in ["metadata.json", "conversation.mp3", *(t["file"] for t in turns)]:
        path = directory / name
        if path.is_symlink() or not path.is_file() or not path.stat().st_size:
            raise ValueError(f"Missing or invalid file: {name}")
        with path.open("rb") as src:
            files[name] = [path.stat().st_size, hashlib.file_digest(src, "sha256").hexdigest()]
    return {"level": level, "lesson": number, "files": files}, meta


def conversation(db, meta):
    rows = db.execute("""
        SELECT c."Id", c."Title", c."VoiceId", i."Order", i."Person", i."Content"
        FROM "Course" a JOIN "Lesson" l ON l."CourseId"=a."Id"
        JOIN "LessonConversation" link ON link."LessonId"=l."Id"
        JOIN "Conversation" c ON c."Id"=link."ConversationId"
        JOIN "ConversationItem" i ON i."ConversationId"=c."Id"
        WHERE a."LanguageId"=1 AND a."Code"=%s AND l."Order"=%s
        ORDER BY i."Order"
    """, (meta["level"].upper(), meta["lesson"])).fetchall()
    expected = [(i, 1 if t["speaker"] == "A" else 2, t["text"]) for i, t in enumerate(meta["turns"], 1)]
    if (len({r[0] for r in rows}) != 1 or rows[0][1] != meta["title"] or
            [r[3:] for r in rows] != expected):
        raise ValueError(f"Database dialogue differs from {meta['title']}. No audio linked.")
    return rows[0][0], rows[0][2]


def upload(request, folder):
    cmd = ["ssh", "-T", "-i", str(KEYS / "api"), "-o", "BatchMode=yes", "-o", "IdentitiesOnly=yes",
           "-o", "StrictHostKeyChecking=yes", "-o", f"UserKnownHostsFile={KEYS / 'known_hosts'}",
           "-o", "ConnectTimeout=10", "-o", "ServerAliveInterval=10", f"learnup-api@{HOST}", "audio"]
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE) as proc:
        proc.stdin.write(json.dumps(request).encode() + b"\n")
        proc.stdin.flush()
        todo = json.loads(proc.stdout.readline())
        if not isinstance(todo, list) or not set(todo).issubset(request["files"]) or len(set(todo)) != len(todo):
            raise ValueError("Invalid upload request")
        for name in todo:
            with (folder / name).open("rb") as src:
                shutil.copyfileobj(src, proc.stdin)
        proc.stdin.close()
        if proc.stdout.readline().strip() != b"verified" or proc.wait() != 0:
            raise ValueError(f"Upload failed for {folder}")
    return len(todo)


def deploy(level, numbers, dry_run):
    lessons = [prepare(level, n) for n in numbers]
    with psycopg.connect(host=HOST, dbname="learnup", user="learnup_remote", sslmode="require",
                         connect_timeout=10, autocommit=True) as db:
        targets = [conversation(db, meta) for _, meta in lessons]
        for (request, meta), (cid, old) in zip(lessons, targets, strict=True):
            folder = f"audio/{level}/{request['lesson']}"
            total = len(request["files"])
            if dry_run:
                print(f"Checked {folder} ({total} files) against conversation {cid}")
                continue
            changed = upload(request, ROOT / folder)
            with db.transaction():
                if conversation(db, meta) != (cid, old):
                    raise ValueError(f"Conversation {cid} changed during upload")
                db.execute("""
                    UPDATE "Conversation" SET "VoiceId"=%s, "Status"="Status" | 2
                    WHERE "Id"=%s AND "VoiceId" IS NOT DISTINCT FROM %s
                      AND ("VoiceId" IS DISTINCT FROM %s OR ("Status" & 2)=0)
                """, (folder, cid, old, folder))
                if db.execute('SELECT "VoiceId", ("Status" & 2) FROM "Conversation" WHERE "Id"=%s',
                              (cid,)).fetchone() != (folder, 2):
                    raise ValueError(f"Cannot verify audio link for conversation {cid}")
            print(f"{folder} — {changed} uploaded, {total} verified, conversation {cid} linked")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", type=str.lower, choices=["a1", "a2", "b1", "b2", "c1", "c2"])
    parser.add_argument("lessons", type=lesson_numbers, help="Lesson numbers, e.g. 1,3-5")
    parser.add_argument("--dry-run", action="store_true", help="Validate source and database without uploading")
    args = parser.parse_args()
    try:
        deploy(args.level, args.lessons, args.dry_run)
    except (OSError, ValueError, KeyError, psycopg.Error) as exc:
        sys.exit(f"Audio deployment failed: {exc}")
