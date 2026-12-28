#!/usr/bin/env python3
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin
from urllib.request import Request, urlopen

if __package__:
    from .grammar_markdown import LEVELS, load_markdown
else:
    from grammar_markdown import LEVELS, load_markdown


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Validate and import Markdown and JSON grammar lessons through the LearnUp API."
    )
    parser.add_argument(
        "directory",
        type=Path,
        help="Grammar root or course folder. Each course's CSV is regenerated from its files.",
    )
    parser.add_argument(
        "--base-url",
        default="http://localhost:5050",
        help="LearnUp API base URL. Default: http://localhost:5050",
    )
    parser.add_argument(
        "--token",
        help="Optional bearer token for authenticated environments.",
    )
    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Read grammar files recursively.",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Validate locally and refresh lesson CSVs without contacting LearnUp.",
    )
    return parser.parse_args()


def load_payload(path: Path) -> dict:
    if path.suffix == ".md":
        return load_markdown(path)
    with path.open("r", encoding="utf-8-sig") as file:
        try:
            data = json.load(file)
        except json.JSONDecodeError as exc:
            raise ValueError(f"{path}:{exc.lineno}: {exc.msg}") from exc

    if not isinstance(data, dict):
        raise ValueError(f"{path}:1: top-level JSON value must be an object")

    return data if "grammar" in data else {"grammar": data}


def lesson_number(path: Path) -> int | None:
    """Read the introduction lesson from a course filename, or None for zz-."""
    prefix, _, topic = path.stem.partition("-")
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", topic):
        raise ValueError(f"{path}: expected a hyphenated topic after the lesson prefix")
    if prefix == "zz":
        return None
    if not re.fullmatch(r"0[1-9]|[1-9][0-9]+", prefix):
        raise ValueError(f"{path}: expected a lesson prefix such as 01- or zz-")
    if topic.endswith("-" + prefix):
        raise ValueError(f"{path}: remove the repeated lesson number")
    return int(prefix)


def lesson_sort_key(path: Path) -> tuple:
    if path.parent.name in LEVELS:
        return (LEVELS[path.parent.name], lesson_number(path) or float("inf"), path)
    # Legacy flat imports have a level prefix and no lesson assignments.
    return (LEVELS.get(path.stem.partition("-")[0], 99), float("inf"), path)


def load_directory(directory: Path, recursive: bool = False) -> dict[Path, dict]:
    """Check the entire batch before posting any lessons."""
    has_course_folders = any((directory / level).is_dir() for level in LEVELS)
    paths = directory.rglob("*") if recursive or has_course_folders else directory.iterdir()
    sources = []
    for path in paths:
        level, _, topic = path.stem.partition("-")
        is_course_lesson = path.parent.name in LEVELS and path.stem != "README"
        is_lesson = path.suffix == ".md" and (is_course_lesson or (level in LEVELS and bool(topic)))
        if not path.is_file() or (path.suffix != ".json" and not is_lesson):
            continue
        sources.append(path)

    payloads = {}
    seen = {}
    a1_lessons = {}
    for path in sorted(sources, key=lesson_sort_key):
        if path.suffix == ".md" and path.with_suffix(".json").exists():
            raise ValueError(f"{path}:1: both Markdown and JSON exist for this topic")
        payload = load_payload(path)
        grammar = payload["grammar"]
        if (not isinstance(grammar, dict) or not isinstance(grammar.get("name"), str)
                or not grammar["name"].strip()
                or type(grammar.get("levelId")) is not int or type(grammar.get("order")) is not int):
            raise ValueError(f"{path}:1: expected a grammar name, numeric levelId and order")
        level = path.parent.name
        if level in LEVELS and grammar["levelId"] != LEVELS[level]:
            raise ValueError(f"{path}: levelId must match the {level} folder")
        if level == "a1" and (number := lesson_number(path)) is not None:
            if number in a1_lessons:
                raise ValueError(f"{path}: A1 lesson {number} already introduces {a1_lessons[number]}")
            a1_lessons[number] = path.name
        for field in ("name", "order"):
            key = (grammar["levelId"], field, grammar[field])
            if key in seen:
                raise ValueError(f"{path}:1: duplicate {field} {grammar[field]!r} also in {seen[key]}")
            seen[key] = path
        payloads[path] = payload
    return payloads


def refresh_csvs(directory: Path, payloads: dict[Path, dict]) -> None:
    """Export the validated batch in lesson order, with unassigned topics last."""
    # Include courses whose last topic was removed so their exports lose stale rows.
    folders = [directory] if directory.name in LEVELS else [directory / level for level in LEVELS]
    rows = {folder: [] for folder in folders if folder.is_dir()}
    for path, payload in payloads.items():
        if path.parent.name in LEVELS:
            rows.setdefault(path.parent, []).append((payload["grammar"]["name"], lesson_number(path)))

    for folder, entries in rows.items():
        target = folder / f"{folder.name}_grammar_to_lessons.csv"
        buffer = io.StringIO()
        writer = csv.writer(buffer, lineterminator="\n")
        writer.writerow(("grammar_name", "conversation_id"))
        writer.writerows(entries)
        data = buffer.getvalue().encode("utf-8")
        if not target.exists() or target.read_bytes() != data:
            target.write_bytes(data)
            print(f"Updated {target}")


def post_json(url: str, payload: dict, token: str | None) -> str:
    body = json.dumps(payload).encode("utf-8")
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
    }

    if token:
        headers["Authorization"] = f"Bearer {token}"

    request = Request(url, data=body, headers=headers, method="POST")

    with urlopen(request, timeout=60) as response:
        return response.read().decode("utf-8")


def main() -> int:
    args = parse_args()
    directory = args.directory.resolve()

    if not directory.is_dir():
        print(f"Directory not found: {directory}", file=sys.stderr)
        return 1

    try:
        payloads = load_directory(directory, args.recursive)
        if not payloads:
            raise ValueError(f"no grammar files found in {directory}")
        refresh_csvs(directory, payloads)
    except (ValueError, OSError) as exc:
        print(f"FAILED {exc}", file=sys.stderr)
        return 1
    if args.check:
        print(f"Validated {len(payloads)} grammar payloads. No requests sent.")
        return 0

    endpoint = urljoin(args.base_url.rstrip("/") + "/", "Admin/Import/grammars")
    failed = 0

    for path, payload in payloads.items():
        try:
            response = post_json(endpoint, payload, args.token)
            print(f"OK     {path.name}: grammar id {response}")
        except HTTPError as exception:
            failed += 1
            details = exception.read().decode("utf-8", errors="replace")
            print(
                f"FAILED {path.name}: HTTP {exception.code} {exception.reason}: {details}",
                file=sys.stderr,
            )
        except URLError as exception:
            failed += 1
            print(f"FAILED {path.name}: request failed: {exception.reason}", file=sys.stderr)

    imported = len(payloads) - failed
    print(f"Imported {imported}/{len(payloads)} grammar file(s).")

    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
