import tempfile
import unittest
from pathlib import Path

from scripts.sync_lesson_vocab_order import plan, read_order


class LessonVocabOrderTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "1.txt"
        self.path.write_text(
            "Greetings\nVocabulary: hello, meet, you\nCore Vocabs: hi, I, nice to meet you\n",
            encoding="utf-8",
        )
        self.rows = [
            (1, "Greetings", 7, "nice to meet you", None),
            (1, "Greetings", 19, "i", 2),
            (1, "Greetings", 25, "hi", 3),
        ]

    def test_core_list_wins_and_phrases_keep_one_position(self):
        self.assertEqual(plan(self.path, self.rows), [(1, 1, 25), (3, 1, 7)])

    def test_repeating_sync_is_a_no_op(self):
        positions = {vid: pos for pos, _, vid in plan(self.path, self.rows)}
        saved = [(lid, title, vid, word, positions.get(vid, old))
                 for lid, title, vid, word, old in self.rows]
        self.assertEqual(plan(self.path, saved), [])

    def test_vocabulary_fallback_and_apostrophes(self):
        self.path.write_text("Greetings\nVocabulary: I’m late, hi\n", encoding="utf-8")
        self.assertEqual(plan(self.path, [(1, "Greetings", 3, "hi", None),
                                          (1, "Greetings", 8, "I'm late", None)]),
                         [(1, 1, 8), (2, 1, 3)])

    def test_rejects_missing_extra_and_ambiguous_links(self):
        for rows in ([], self.rows[:-1], self.rows + [(1, "Greetings", 20, "bye", None)],
                     self.rows + [(1, "Greetings", 20, "Hi", None)],
                     self.rows + [(2, "Greetings", 25, "hi", None)]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                plan(self.path, rows)

    def test_rejects_bad_metadata(self):
        for line in ("", "Core Vocabs:", "Core Vocabs: I, i", "Vocabulary: hi,",
                     "Core Vocabs: hi\nCore Vocabs: bye"):
            self.path.write_text("Greetings\n" + line, encoding="utf-8")
            with self.subTest(line=line), self.assertRaises(ValueError):
                read_order(self.path)
