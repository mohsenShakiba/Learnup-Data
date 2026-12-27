import json
import unittest

from scripts.sync_test_explanations import TESTS, plan


class TestExplanations(unittest.TestCase):
    def setUp(self):
        self.path = TESTS / "1.json"
        self.questions = json.loads(self.path.read_text(encoding="utf-8"))
        self.rows = [(i, q, q["Explanation"]) for i, q in enumerate(self.questions, 101)]

    def test_all_a1_questions_have_feedback_and_one_correct_choice(self):
        for path in TESTS.glob("*.json"):
            with self.subTest(path=path):
                questions = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(len(questions), 10)
                for q in questions:
                    self.assertRegex(q["Explanation"], r"[آ-ی]")
                    self.assertNotIn("Hint", q)
                    self.assertEqual(len({o["Text"] for o in q["Options"]}), 4)
                    self.assertEqual(sum(o["IsCorrect"] for o in q["Options"]), 1)

    def test_matches_by_content_and_updates_only_changed_explanations(self):
        self.assertEqual(plan(self.path, self.rows), [])
        question = self.questions[0]
        question["Options"].reverse()
        self.rows[0] = (101, question, None)
        self.assertEqual(plan(self.path, reversed(self.rows)), [(question["Explanation"], 101)])

    def test_rejects_missing_duplicate_or_changed_questions(self):
        for rows in (self.rows[:-1], self.rows + [self.rows[0]]):
            with self.assertRaises(ValueError):
                plan(self.path, rows)
        for option in self.questions[0]["Options"][:2]:
            option["IsCorrect"] = not option["IsCorrect"]
        with self.assertRaises(ValueError):
            plan(self.path, self.rows)
