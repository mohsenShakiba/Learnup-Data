"""Compile the small Markdown subset in workflows/grammar.md#a1-markdown."""

import json
import re
from itertools import groupby
from pathlib import Path

LEVELS = {"a1": 1, "a2": 2, "b1": 3, "b2": 4, "c1": 5}
REQUIRED = {"version", "name", "order", "minutes", "description"}
ROLE = re.compile(r"> - (EN|FA|FA-BOTH|NOTE): (.+)")
UNORDERED_LIST = 6
ORDERED_LIST = 7
TABLE = 17  # LearnUp HTMLTag.Table


def read_header(path: Path, lines: list[str]) -> tuple[dict, int]:
    if not lines or lines[0] != "---":
        raise ValueError(f"{path}:1: expected a header starting with ---")
    fields = {}
    for n, line in enumerate(lines[1:], 2):
        if line == "---":
            break
        key, separator, raw = line.partition(": ")
        if not separator or key not in REQUIRED | {"parentGrammarId"} or key in fields:
            raise ValueError(f"{path}:{n}: invalid or duplicate field {key!r}")
        try:
            value = json.loads(raw)
        except ValueError as exc:
            raise ValueError(f"{path}:{n}: invalid value for {key}") from exc
        if key in ("name", "description"):
            if not isinstance(value, str) or not value.strip() or "\n" in value or "\r" in value:
                raise ValueError(f"{path}:{n}: expected nonempty quoted text for {key}")
        elif type(value) is not int or value < (0 if key == "parentGrammarId" else 1):
            raise ValueError(f"{path}:{n}: invalid integer for {key}")
        if key == "version" and value != 1:
            raise ValueError(f"{path}:{n}: unsupported grammar version {value}")
        fields[key] = value
    else:
        raise ValueError(f"{path}:{len(lines)}: missing closing ---")

    missing = REQUIRED - fields.keys()
    if missing:
        raise ValueError(f"{path}:{n}: missing {', '.join(sorted(missing))}")
    if path.parent.name in LEVELS:
        level = path.parent.name
    else:
        level, _, topic = path.stem.partition("-")
        if level not in LEVELS or not topic:
            raise ValueError(f"{path}:1: expected a course folder or <level>-<topic>.md")
    return {
        "name": fields["name"],
        "levelId": LEVELS[level],
        "order": fields["order"],
        "estimatedTimeMinutes": fields["minutes"],
        "description": fields["description"],
        "parentGrammarId": fields.get("parentGrammarId", 0),
    }, n


def plain(text: str, location: str) -> str:
    value = re.sub(r"\*\*([^*]+)\*\*", r"\1", text).strip()
    if not value or re.search(r"[*_`]|~~|\[.*?\]\(|<[/!a-zA-Z]|^([-+#>] |\d+\. )", value):
        raise ValueError(f"{location}: empty text or unsupported Markdown")
    return value


def card(path: Path, block: list[tuple[int, str]]) -> tuple[str, str]:
    roles, english, persian = [], [], []
    for n, line in block:
        match = ROLE.fullmatch(line)
        if not match:
            raise ValueError(f"{path}:{n}: expected a tagged card line such as > - EN: Hello!")
        role, text = match.groups()
        roles.append(role)
        value = plain(text, f"{path}:{n}")
        if role == "EN":
            english.append(value)
        elif role == "NOTE":
            persian.append(value)
        else:
            if value.startswith("«") and value.endswith("»"):
                raise ValueError(f"{path}:{n}: omit the outer «» from translations")
            persian.append(f"«{value}»")
    if not re.fullmatch(r"EN FA( EN FA)*|EN EN FA-BOTH|EN NOTE", " ".join(roles)):
        raise ValueError(f"{path}:{block[0][0]}: expected EN/FA pairs, EN/EN/FA-BOTH or EN/NOTE")
    return "\n".join(english), "\n".join(persian)


def table(path: Path, block: list[tuple[int, str]]) -> str:
    """Send a header and plain-text rows as tab-separated cells."""
    if len(block) < 3:
        raise ValueError(f"{path}:{block[0][0]}: expected table header, separator and data")
    rows = []
    for i, (n, line) in enumerate(block):
        location = f"{path}:{n}"
        if not line.startswith("|") or not line.endswith("|") or "\t" in line:
            raise ValueError(f"{location}: expected a pipe-delimited table row")
        cells = [cell.strip() for cell in line[1:-1].split("|")]
        if len(cells) < 2 or (i and len(cells) != len(rows[0])):
            raise ValueError(f"{location}: invalid table column count")
        if i == 1:
            if not all(re.fullmatch(r"-{3,}", cell) for cell in cells):
                raise ValueError(f"{location}: expected --- in each table separator cell")
            continue
        rows.append([plain(cell, location) for cell in cells])
    return "\n".join("\t".join(row) for row in rows)


def bullets(path: Path, block: list[tuple[int, str]]) -> str:
    items = []
    for n, line in block:
        if not line.startswith("- "):
            raise ValueError(f"{path}:{n}: expected a list item")
        item = line[2:].strip()
        plain(item, f"{path}:{n}")  # Keep emphasis on individual words in examples.
        items.append(item)
    return "\n".join(items)


def practice(path: Path, block: list[tuple[int, str]]) -> str:
    n, first = block[0]
    if len(block) < 3 or block[-1][1] != ":::":
        raise ValueError(f"{path}:{n}: expected questions and a closing :::")
    title = plain(first.removeprefix(":::practice "), f"{path}:{n}")
    questions = []
    for i, (n, line) in enumerate(block[1:-1], 1):
        location = f"{path}:{n}"
        prompt, *options = (s.strip() for s in line.split("|"))
        if not prompt.startswith(f"{i}. ") or prompt.count("____") != 1:
            raise ValueError(f"{location}: expected question {i} with one ____ blank")
        prompt = prompt.removeprefix(f"{i}. ")
        plain(prompt.replace("____", "blank"), location)
        choices = [plain(option, location) for option in options]
        answers = [j for j, option in enumerate(options) if option == f"**{choices[j]}**"]
        if len(choices) < 2 or len(set(choices)) != len(choices) or len(answers) != 1:
            raise ValueError(f"{location}: use distinct options and mark one **answer**")
        questions.append(dict(prompt=prompt, choices=choices, answer=answers[0]))
    return json.dumps(dict(type="practice", title=title, questions=questions), ensure_ascii=False)


def load_markdown(path: Path) -> dict:
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    grammar, start = read_header(path, lines)
    lessons = []
    title = ""

    def add(content: str, tag: int = 0, language: str = "fa") -> None:
        lessons.append({
            "title": title, "htmlTag": tag, "content": content,
            "order": len(lessons) + 1, "language": language, "voiceId": 0,
        })

    body = enumerate(lines[start:], start + 1)
    for blank, group in groupby(body, key=lambda item: not item[1].strip()):
        if blank:
            continue
        block = list(group)
        n, first = block[0]
        location = f"{path}:{n}"
        if first.startswith("#"):
            prefix = "## " if lessons else "# "
            if not first.startswith(prefix) or len(block) != 1:
                raise ValueError(f"{location}: expected {prefix}heading on its own block")
            if lessons and lessons[-1]["htmlTag"] in (1, 2):
                raise ValueError(f"{location}: previous section is empty")
            number, heading = re.fullmatch(r"(\d+\. )?(.*)", first[len(prefix):]).groups()
            title = (number or "") + plain(heading, location)
            add(title, 2 if lessons else 1)
        elif not lessons:
            raise ValueError(f"{location}: expected a # title")
        elif first.startswith("- "):
            add(bullets(path, block), UNORDERED_LIST)
        elif first.startswith(":::practice "):
            add(practice(path, block), ORDERED_LIST)
        elif first.startswith("|"):
            if len(lessons) == 1:
                raise ValueError(f"{location}: put a short rule before the first table")
            add(table(path, block), TABLE)
        elif first.startswith(">"):
            if len(lessons) == 1:
                raise ValueError(f"{location}: put a short rule before the first example")
            en, fa = card(path, block)
            add(en, language="en")
            add(fa)
        else:
            for line_number, line in block:
                if re.match(r"\s*(?:[#>|]|---|(?:- )?[A-Z-]+: )", line):
                    raise ValueError(f"{path}:{line_number}: expected a separate heading or card")
            add(plain(" ".join(line.strip() for _, line in block), location))

    if not lessons or lessons[-1]["htmlTag"] in (1, 2):
        raise ValueError(f"{path}:{len(lines)}: empty lesson or section")
    if not any(entry["language"] == "en" for entry in lessons):
        raise ValueError(f"{path}:{len(lines)}: expected an example card")
    return {"grammar": {**grammar, "lessons": lessons}}
