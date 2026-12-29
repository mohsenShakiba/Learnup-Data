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
        self.path = self.root / "a1-articles.md"
        self.path.write_text(LESSON, encoding="utf-8")

    def test_table_is_one_block_with_header_and_rows(self):
        grid = "| کی؟ | کی رو؟ |\n| --- | --- |\n| he | him |\n| she | her |"
        self.path.write_text(LESSON.replace("## کتاب", grid + "\n\n## کتاب"))
        rows = load_markdown(self.path)["grammar"]["lessons"]
        self.assertEqual(rows[2], dict(title="حروف تعریف", htmlTag=17, order=3,
                                        content="کی؟\tکی رو؟\nhe\thim\nshe\ther",
                                        language="fa", voiceId=0))
        self.assertEqual(rows[3]["htmlTag"], 2)
        self.path.write_text(LESSON + "\n" + grid)
        self.assertEqual(load_markdown(self.path)["grammar"]["lessons"][-1]["htmlTag"], 17)

    def test_table_can_follow_the_lesson_title(self):
        grid = "| کلمه | معنی |\n| --- | --- |\n| where | کجا؟ |"
        self.path.write_text(LESSON.replace("این **قاعده** در دو\nخط نوشته شده است.", grid))
        rows = load_markdown(self.path)["grammar"]["lessons"]
        self.assertEqual([row["htmlTag"] for row in rows[:3]], [1, 17, 2])
        self.assertEqual(rows[1]["title"], rows[0]["content"])

    def test_first_subheading_and_table_examples_without_cards(self):
        intro = LESSON.split("این **قاعده**")[0]
        self.path.write_text(intro + "## کتاب\n\n| مثال | معنی |\n| --- | --- |\n| a book | یه کتاب |")
        rows = load_markdown(self.path)["grammar"]["lessons"]
        self.assertEqual([row["htmlTag"] for row in rows], [1, 2, 17])
        self.assertEqual(rows[-1]["title"], "کتاب")

    def test_table_header_alone_does_not_count_as_a_bilingual_example(self):
        intro = LESSON.split("## کتاب")[0]
        self.path.write_text(intro + "| مفرد | جمع |\n| --- | --- |\n| book | books |")
        with self.assertRaisesRegex(ValueError, "expected an example"):
            load_markdown(self.path)

    def test_invalid_tables(self):
        for grid in ("| A | B |\n| --- | --- |", "| A | B |\n| x | y |\n| x | y |",
                     "| A | B |\n| --- | --- |\n| x | y | z |",
                     "| A | B |\n| --- | --- |\n| x | |",
                     "| A | B |\n| --- | --- |\n| x | y\tz |"):
            with self.subTest(grid=grid), self.assertRaises(ValueError):
                self.path.write_text(LESSON + "\n" + grid)
                load_markdown(self.path)

    def test_important_rule_and_bilingual_cell(self):
        self.path.write_text(LESSON + """
:::important
بعد از **does** فعل رو
به شکل ساده بیار.
:::

| نوع | مثال |
| --- | --- |
| مثبت | You drink coffee. = تو قهوه می‌خوری. |
""")
        rule, table = load_markdown(self.path)["grammar"]["lessons"][-2:]
        self.assertEqual(rule, dict(title="کتاب", htmlTag=13, order=6, language="fa",
                                   voiceId=0, content="بعد از does فعل رو به شکل ساده بیار."))
        self.assertEqual(table["content"], "نوع\tمثال\nمثبت\tYou drink coffee. = تو قهوه می‌خوری.")

    def test_invalid_important_rule(self):
        for block in (":::important\n:::", ":::important\nناقص", ":::important text\n:::",
                      ":::important\nمتن\n:::\n:::important\nمتن\n:::", "متن\n:::important\nمتن\n:::"):
            with self.subTest(block=block), self.assertRaises(ValueError):
                self.path.write_text(LESSON + "\n" + block)
                load_markdown(self.path)

    def test_numbered_section_with_examples(self):
        self.path.write_text(LESSON + """
## ۱. مثال

- I know **him**. = من او را می‌شناسم.
- She calls **me**.
""")
        heading, items = load_markdown(self.path)["grammar"]["lessons"][-2:]
        self.assertEqual(heading["title"], "۱. مثال")
        self.assertEqual(items["htmlTag"], 6)
        self.assertEqual(items["content"], "I know **him**. = من او را می‌شناسم.\nShe calls **me**.")

    def test_retired_practice_directive_is_rejected(self):
        self.path.write_text(LESSON + "\n:::practice تمرین\n1. I know ____. | he | **him**\n:::\n")
        with self.assertRaisesRegex(ValueError, "unexpected directive"):
            load_markdown(self.path)

    def test_invalid_lists(self):
        for block in ("- first\nsecond", "- **unfinished"):
            with self.subTest(block=block), self.assertRaises(ValueError):
                self.path.write_text(LESSON + "\n" + block)
                load_markdown(self.path)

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
            ("minutes: 2", "order: 5"), ("Articles", " "),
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


class GrammarMappingTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.folder = self.root / "a1"
        self.folder.mkdir()
        self.path = self.folder / "02-articles.md"
        self.path.write_text(LESSON, encoding="utf-8")
        self.csv = self.folder / "a1_grammar_to_lessons.csv"

    def run_import(self, directory, check=True, expected=0):
        args = ["import_grammars.py", str(directory)]
        if check:
            args.append("--check")
        with patch("sys.argv", args), patch.object(import_grammars, "post_json") as post, \
                redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            self.assertEqual(import_grammars.main(), expected)
            if check or expected:
                post.assert_not_called()
            else:
                post.assert_called_once()

    def test_rename_overrides_stale_csv_without_changing_library_order(self):
        self.run_import(self.root)
        header = "grammar_name,conversation_id\n"
        self.assertEqual(self.csv.read_text(), header + "Articles,2\n")
        self.csv.write_text("stale", encoding="utf-8")
        moved = self.path.rename(self.folder / "31-articles.md")
        self.run_import(self.folder, check=False)
        self.assertEqual(self.csv.read_text(), header + "Articles,31\n")
        self.assertEqual(load_markdown(moved)["grammar"]["order"], 4)
        moved.rename(self.folder / "zz-articles.md")
        self.run_import(self.root)
        self.assertEqual(self.csv.read_text(), header + "Articles,\n")

    def test_json_scoped_by_folder_and_sorted_by_lesson_then_topic(self):
        folder = self.root / "a2"
        folder.mkdir()
        for order, (stem, name) in enumerate([
            ("zz-later", "Later"), ("100-other", "Other"),
            ("02-second", "Two"), ("02-first", "One, first")
        ], 1):
            data = {"grammar": {"name": name, "order": order, "levelId": 2}}
            (folder / (stem + ".json")).write_text(json.dumps(data), encoding="utf-8")
        self.run_import(self.root)
        self.assertEqual((folder / "a2_grammar_to_lessons.csv").read_text(),
                         'grammar_name,conversation_id\n"One, first",2\nTwo,2\nOther,100\nLater,\n')
        self.path.unlink()
        self.run_import(self.root)
        self.assertEqual(self.csv.read_text(), "grammar_name,conversation_id\n")

    def test_invalid_batch_leaves_exports_untouched(self):
        self.csv.write_text("previous", encoding="utf-8")
        folder = self.root / "b1"
        folder.mkdir()
        (folder / "01-example.json").write_text(
            '{"name": "Wrong level", "levelId": 2, "order": 1}', encoding="utf-8")
        self.run_import(self.root, check=False, expected=1)
        self.assertEqual(self.csv.read_text(), "previous")
        self.assertFalse((folder / "b1_grammar_to_lessons.csv").exists())

    def test_invalid_filename_and_duplicate_a1_lesson(self):
        for name in ("00-topic.md", "2-topic.md", "002-topic.md", "02-topic-02.md",
                     "topic.md", "zz-.md", "02-other.md"):
            with self.subTest(name=name):
                other = self.folder / name
                other.write_text(LESSON.replace("Articles", "New").replace("order: 4", "order: 5"))
                with self.assertRaisesRegex(ValueError, name):
                    import_grammars.load_directory(self.root)
                other.unlink()

    def test_a1_library_follows_curriculum(self):
        topics = import_grammars.load_directory(GRAMMARS / "a1")
        orders = [payload["grammar"]["order"] for path, payload in topics.items()
                  if import_grammars.lesson_number(path) is not None]
        self.assertEqual(orders, sorted(orders))

    def test_course_exports_and_conversations(self):
        payloads = import_grammars.load_directory(GRAMMARS)
        for level in import_grammars.LEVELS:
            folder = GRAMMARS / level
            lessons = {int(p.stem.split("_")[0]) for p in (GRAMMARS.parent / "lessons" / level).glob("*.txt")
                       if p.stem.split("_")[0].isdigit()}
            expected = []
            for path, payload in payloads.items():
                if path.parent != folder:
                    continue
                if level == "a1":
                    self.assertEqual(path.suffix, ".md")
                prefix = path.stem.partition("-")[0]
                number = "" if prefix == "zz" else str(int(prefix))
                if number:
                    self.assertIn(int(number), lessons, path)
                expected.append([payload["grammar"]["name"], number])
            with (folder / f"{level}_grammar_to_lessons.csv").open(encoding="utf-8-sig") as source:
                self.assertEqual(list(csv.reader(source)), [["grammar_name", "conversation_id"], *expected])
