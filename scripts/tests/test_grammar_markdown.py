import csv
import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

from scripts import import_grammars
from scripts.grammar_markdown import load_markdown


GRAMMARS = Path(__file__).resolve().parents[2] / "grammars"
LESSON = """---
version: 1
name: "Articles"
order: 4
minutes: 2
description: "حروف تعریف"
---

# حروف تعریف

این **قاعده** در دو
خط نوشته شده است.

## کتاب

> - EN: a book
> - FA: یه کتاب
> - EN: the book
> - FA: همون کتاب
"""


class GrammarMarkdownTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        (self.root / "a1_grammar_to_lessons.csv").write_text(
            "grammar_name,conversation_id\nArticles,2\nHave got,\n", encoding="utf-8"
        )
        self.path = self.root / "a1-articles.md"
        self.path.write_text(LESSON, encoding="utf-8")

    def test_compiled_payload(self):
        grammar = load_markdown(self.path)["grammar"]
        rows = grammar.pop("lessons")
        self.assertEqual(grammar, dict(name="Articles", levelId=1, order=4,
                                       estimatedTimeMinutes=2, description="حروف تعریف",
                                       parentGrammarId=0))
        self.assertEqual([r["order"] for r in rows], [1, 2, 3, 4, 5])
        self.assertEqual([r["htmlTag"] for r in rows], [1, 0, 2, 0, 0])
        self.assertEqual([r["language"] for r in rows], ["fa", "fa", "fa", "en", "fa"])
        self.assertEqual([r["title"] for r in rows], ["حروف تعریف"] * 2 + ["کتاب"] * 3)
        self.assertTrue(all(r["voiceId"] == 0 for r in rows))
        self.assertEqual(rows[1]["content"], "این قاعده در دو خط نوشته شده است.")
        self.assertEqual(rows[3]["content"], "a book\nthe book")
        self.assertEqual(rows[4]["content"], "«یه کتاب»\n«همون کتاب»")

    def test_shared_translation_and_note_are_separate_cards(self):
        text = LESSON + """
> - EN: I am Sara.
> - EN: I’m Sara.
> - FA-BOTH: من سارام.

> - EN: I’m a teacher.
> - NOTE: گوینده شغلش را می‌گوید.
"""
        self.path.write_text(text, encoding="utf-8")
        rows = load_markdown(self.path)["grammar"]["lessons"]
        self.assertEqual([r["content"] for r in rows[-4:]], [
            "I am Sara.\nI’m Sara.", "«من سارام.»", "I’m a teacher.", "گوینده شغلش را می‌گوید."
        ])

    def test_invalid_markdown_reports_source_location(self):
        for before, after in [
            ("version: 1", "version: 2"), ("order: 4", "order: true"),
            ("minutes: 2", "minutes: 0"), ("minutes: 2", "duration: 2"),
            ("minutes: 2", "order: 5"), ("Articles", "Missing"),
            ("# حروف تعریف", "## حروف تعریف"), ("## کتاب", "# کتاب"),
            ("## کتاب", "## خالی\n\n## کتاب"), ("**قاعده**", "*قاعده*"),
            ("> - FA: یه کتاب", "> - FA: "), ("> - FA: همون کتاب", ""),
            ("FA: یه کتاب", "FA-BOTH: یه کتاب"), ("FA: همون کتاب", "NOTE: کتاب"),
            ("EN: the book", "TEXT: the book"), ("FA: یه کتاب", "FA: «یه کتاب»"),
        ]:
            with self.subTest(after=after):
                self.path.write_text(LESSON.replace(before, after), encoding="utf-8")
                with self.assertRaisesRegex(ValueError, r"a1-articles\.md:\d+:"):
                    load_markdown(self.path)

    def test_duplicate_topic_or_order_is_rejected(self):
        for text in [LESSON.replace("order: 4", "order: 3"), LESSON.replace("Articles", "Have got")]:
            (self.root / "a1-other.md").write_text(text, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate"):
                import_grammars.load_directory(self.root)

    def test_mixed_batch_and_validation_before_import(self):
        (self.root / "a1.md").write_text("# Index", encoding="utf-8")
        legacy = {"name": "Articles", "levelId": 2, "order": 4, "lessons": []}
        (self.root / "a2-other.json").write_text(json.dumps(legacy), encoding="utf-8")
        args = ["import_grammars.py", str(self.root)]
        with patch.object(import_grammars, "post_json") as post, redirect_stdout(io.StringIO()):
            with patch("sys.argv", args + ["--check"]):
                self.assertEqual(import_grammars.main(), 0)
                post.assert_not_called()
            with patch("sys.argv", args):
                self.assertEqual(import_grammars.main(), 0)
                self.assertEqual([c.args[1] for c in post.call_args_list],
                                 [load_markdown(self.path), {"grammar": legacy}])
                post.reset_mock()
                (self.root / "a1-other.md").write_text("invalid", encoding="utf-8")
                with redirect_stderr(io.StringIO()):
                    self.assertEqual(import_grammars.main(), 1)
                post.assert_not_called()

    def test_a1_catalog(self):
        folder = GRAMMARS / "a1"
        with (folder / "a1_grammar_to_lessons.csv").open(encoding="utf-8-sig") as source:
            rows = list(csv.DictReader(source))
        names = [row["grammar_name"] for row in rows]
        assigned = {row["grammar_name"]: int(row["conversation_id"])
                    for row in rows if row["conversation_id"]}
        self.assertEqual(len(assigned), len(set(assigned.values())),
                         "An A1 conversation can introduce at most one grammar topic")
        sources = sorted(p for p in folder.glob("*.md") if p.name != "README.md")
        self.assertFalse(list(folder.glob("*.json")))
        self.assertCountEqual([load_markdown(p)["grammar"]["name"] for p in sources], names)
        index = (folder / "README.md").read_text(encoding="utf-8")
        for path in sources:
            self.assertIn(f"]({path.name})", index)
            number = assigned.get(load_markdown(path)["grammar"]["name"])
            if number is not None:
                self.assertRegex(path.name, rf"^{number:02d}-.+-{number:02d}\.md$")
                self.assertTrue((GRAMMARS.parent / f"lessons/a1/{number}.txt").is_file())
