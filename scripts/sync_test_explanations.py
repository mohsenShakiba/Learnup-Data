"""Sync explanations to existing English A1 tests without replacing questions or answers."""

import argparse
import json
import os
from pathlib import Path
import sys


TESTS = Path(__file__).resolve().parents[1] / "tests" / "a1"


def question_key(question):
    options = question["Options"]
    return (question["Type"], question["Question"],
            tuple(sorted((option["Text"], option["IsCorrect"]) for option in options)))


def plan(path, rows):
    questions = json.loads(path.read_text(encoding="utf-8"))
    explanations = {question_key(q): q["Explanation"].strip() for q in questions}
    if len(explanations) != 10 or len(questions) != 10 or not all(explanations.values()):
        raise ValueError(f"{path}: expected 10 distinct questions with explanations")

    changes = []
    for test_id, question, previous in rows:
        key = question_key(question)
        if key not in explanations:
            raise ValueError(f"{path}: unexpected or duplicate test {test_id}")
        explanation = explanations.pop(key)
        if explanation != previous:
            changes.append((explanation, test_id))
    if explanations:
        raise ValueError(f"{path}: {len(explanations)} questions missing from the database")
    return changes


def sync(db, apply):
    paths = sorted(TESTS.glob("*.json"), key=lambda path: int(path.stem))
    if not paths:
        raise ValueError(f"No test files in {TESTS}")
    changes = []
    for path in paths:
        rows = db.execute("""
            SELECT t."Id", json_build_object(
                'Type', t."QuestionType", 'Question', t."Question",
                'Options', json_agg(json_build_object('Text', o."Text", 'IsCorrect', o."IsCorrect"))
            ), t."Explanation"
            FROM "Course" c
            JOIN "Lesson" l ON l."CourseId" = c."Id"
            JOIN "Test" t ON t."LessonId" = l."Id"
            JOIN "TestOption" o ON o."TestId" = t."Id"
            WHERE c."LanguageId" = 1 AND c."Code" = 'A1' AND l."Order" = %s
              AND t."Type" = 1 AND t."Status" = 1
            GROUP BY t."Id"
        """, (int(path.stem),))
        changes.extend(plan(path, rows))

    if apply and changes:
        with db.cursor() as cursor:
            cursor.executemany('UPDATE "Test" SET "Explanation" = %s WHERE "Id" = %s', changes)
            if cursor.rowcount != len(changes):
                raise ValueError("Could not update all explanations")
    return len(changes)


def main():
    import psycopg

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--apply", action="store_true", help="Save changes. Default is a dry run.")
    args = parser.parse_args()
    try:
        with psycopg.connect(os.getenv("DATABASE_URL", ""), connect_timeout=10) as db:
            db.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
            count = sync(db, args.apply)
    except (OSError, ValueError, KeyError, psycopg.Error) as exc:
        sys.exit(f"Explanation sync failed: {exc}")
    print(f"{'Updated' if args.apply else 'Would update'} {count} A1 test explanations.")


if __name__ == "__main__":
    main()
