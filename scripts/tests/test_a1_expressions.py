import csv
import unittest
from pathlib import Path

from scripts.sync_lesson_vocab_order import key, read_order


ROOT = Path(__file__).resolve().parents[2]


class A1ExpressionTests(unittest.TestCase):
    def test_multiword_core_items_are_in_expression_catalog(self):
        with (ROOT / "expressions/expressions.csv").open(encoding="utf-8-sig", newline="") as source:
            expressions = {key(row["expression"]) for row in csv.DictReader(source)}

        for lesson in sorted((ROOT / "lessons/a1").glob("[0-9]*.txt")):
            # Unrevised lessons have only a first-use vocabulary list.
            if "Core Vocabs:" not in lesson.read_text(encoding="utf-8-sig"):
                continue
            with self.subTest(lesson=lesson.name):
                _, items = read_order(lesson)
                missing = [item for item in items if len(item.split()) > 1 and item not in expressions]
                self.assertEqual(missing, [])
