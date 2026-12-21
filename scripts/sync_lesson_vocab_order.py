"""Check or apply the vocabulary order from lesson files to existing Learnup lessons."""

import argparse
import os
from pathlib import Path
import sys

if __package__:
    from .generate_audio import find_lesson, lesson_numbers
else:
    from generate_audio import find_lesson, lesson_numbers


LESSONS = Path(__file__).resolve().parents[1] / "lessons"


def key(word):
    return word.strip().replace("’", "'").casefold()


def read_order(path):
    lines = path.read_text(encoding="utf-8-sig").splitlines()
    for label in ("Core Vocabs:", "Vocabulary:"):
        lists = [line.split(":", 1)[1] for line in lines if line.strip().casefold().startswith(label.casefold())]
        if lists:
            words = [key(word) for word in lists[0].split(",")]
            if len(lists) != 1 or "" in words or len(set(words)) != len(words):
                raise ValueError(f"{path}: ambiguous or empty {label} list")
            return lines[0].strip(), words
    raise ValueError(f"{path}: no vocabulary list")


def plan(path, rows):
    """Return only changed (position, lesson ID, vocab ID) tuples."""
    title, words = read_order(path)
    if len({row[0] for row in rows}) != 1 or rows[0][1] != title:
        raise ValueError(f"{path}: expected one matching lesson titled {title!r}")
    links = {key(word): (lesson_id, vocab_id, position)
             for lesson_id, _, vocab_id, word, position in rows if word is not None}
    if len(links) != len(rows) or set(links) != set(words):
        raise ValueError(f"{path}: vocabulary links differ or are ambiguous. "
                         f"Missing {sorted(set(words) - links.keys())}, extra {sorted(links.keys() - set(words))}")
    return [(position, links[word][0], links[word][1])
            for position, word in enumerate(words, 1) if links[word][2] != position]


def sync(db, level, numbers, apply):
    paths = {n: find_lesson(LESSONS / level, n) for n in numbers}

    def changes():
        rows = db.execute("""
            SELECT l."Order", l."Id", l."Title", lv."VocabId", v."Word", lv."Order"
            FROM "Course" c JOIN "Lesson" l ON l."CourseId" = c."Id"
            LEFT JOIN "LessonVocab" lv ON lv."LessonId" = l."Id"
            LEFT JOIN "Vocab" v ON v."Id" = lv."VocabId" AND v."LanguageId" = c."LanguageId"
            WHERE c."LanguageId" = 1 AND c."Code" = %s AND l."Order" = ANY(%s)
        """, (level.upper(), numbers))
        by_number = {n: [] for n in numbers}
        for number, *link in rows:
            by_number[number].append(link)
        return [change for n in numbers for change in plan(paths[n], by_number[n])]

    updates = changes()
    if apply and updates:
        with db.cursor() as cursor:
            cursor.executemany("""
                UPDATE "LessonVocab" SET "Order" = %s WHERE "LessonId" = %s AND "VocabId" = %s
            """, updates)
        if changes():
            raise ValueError("Could not verify all vocabulary positions.")
    return len(updates)


def main():
    import psycopg

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("level", type=str.lower, choices=["a1", "a2", "b1", "b2", "c1", "c2"])
    parser.add_argument("lessons", type=lesson_numbers, help="Lesson numbers, e.g. 1,3-5")
    parser.add_argument("--apply", action="store_true", help="Save changes. Default is a dry run.")
    args = parser.parse_args()
    try:
        with psycopg.connect(os.getenv("DATABASE_URL", ""), connect_timeout=10) as db:
            db.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
            count = sync(db, args.level, args.lessons, args.apply)
    except (OSError, ValueError, psycopg.Error) as exc:
        sys.exit(f"Vocabulary order sync failed: {exc}")
    print(f"Checked {len(args.lessons)} lessons. {'Updated' if args.apply else 'Would update'} {count} positions.")


if __name__ == "__main__":
    main()
