#!/usr/bin/env python3
import argparse
import json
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
        help="Directory containing grammar lessons and their level CSVs.",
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
        help="Build and validate the payloads locally without contacting LearnUp.",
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


def load_directory(directory: Path, recursive: bool = False) -> dict[Path, dict]:
    """Check the entire batch before posting any lessons."""
    has_course_folders = any((directory / level).is_dir() for level in LEVELS)
    paths = directory.rglob("*") if recursive or has_course_folders else directory.iterdir()
    payloads = {}
    seen = {}
    def lesson_sort_key(path: Path) -> tuple:
        import re
        match = re.match(r"^(\d+)-", path.stem)
        level = path.parent.name if path.parent.name in LEVELS else path.stem.partition("-")[0]
        return (LEVELS.get(level, 99), int(match.group(1)) if match else float("inf"), str(path))

    for path in sorted(paths, key=lesson_sort_key):
        level, _, topic = path.stem.partition("-")
        is_course_lesson = path.parent.name in LEVELS and path.stem != "README"
        is_lesson = path.suffix == ".md" and (is_course_lesson or (level in LEVELS and bool(topic)))
        if not path.is_file() or (path.suffix != ".json" and not is_lesson):
            continue
        if is_lesson and path.with_suffix(".json").exists():
            raise ValueError(f"{path}:1: both Markdown and JSON exist for this topic")
        payload = load_payload(path)
        grammar = payload["grammar"]
        if (not isinstance(grammar, dict) or not isinstance(grammar.get("name"), str)
                or type(grammar.get("levelId")) is not int or type(grammar.get("order")) is not int):
            raise ValueError(f"{path}:1: expected a grammar name, numeric levelId and order")
        for field in ("name", "order"):
            key = (grammar["levelId"], field, grammar[field])
            if key in seen:
                raise ValueError(f"{path}:1: duplicate {field} {grammar[field]!r} also in {seen[key]}")
            seen[key] = path
        payloads[path] = payload
    return payloads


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
    except (ValueError, OSError) as exc:
        print(f"FAILED {exc}", file=sys.stderr)
        return 1
    if not payloads:
        print(f"No grammar files found in {directory}", file=sys.stderr)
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
