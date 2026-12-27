"""Offline checks for the speakers in revised A1 conversations."""

import re
import unittest

from scripts import generate_audio as audio
from scripts.import_conversations import build_multipart


class A1CastTests(unittest.TestCase):
    def test_revised_lessons_use_the_four_voices(self):
        self.assertEqual(set(audio.VOICES), {"Sam", "Alex", "Sara", "Mia"})
        self.assertEqual(len(set(audio.VOICES.values())), 4)
        lessons = audio.ROOT / "lessons"
        for path in (lessons / "a1").glob("[0-9]*.txt"):
            text = path.read_text(encoding="utf-8-sig")
            if "Core Vocabs:" not in text:
                continue
            with self.subTest(lesson=path.name):
                number = int(path.stem.split("_")[0])
                cast = audio.read_cast(path)
                self.assertTrue(text.splitlines()[-2].startswith("Core Vocabs:"))
                self.assertEqual(text.splitlines()[-1], "Speakers: A={A}, B={B}".format(**cast))
                self.assertNotRegex(text, r"\b(Anna|Maya|Leila|Ben|(آنا|مایا|لیلا|بِن)(م|ست)?)\b")
                _, turns = audio.lesson_turns("a1", number)
                # The Persian block repeats the English labels, even if B starts.
                labels = [t["speaker"] for t in turns]
                self.assertEqual(re.findall(r"^([AB]):", text, re.M), labels + labels)
                for turn in turns:
                    character = cast[turn["speaker"]]
                    self.assertEqual(turn["voice"], audio.VOICES[character])
                    intro = re.search(r"\b(?:I’m|I'm|My name is) (\w+)", turn["text"])
                    if intro and intro[1] in audio.VOICES:
                        self.assertEqual(character, intro[1])
                    name, comma, _ = turn["text"].partition(",")
                    if comma and name in audio.VOICES:
                        listener = "B" if turn["speaker"] == "A" else "A"
                        self.assertEqual(cast[listener], name)

    def test_people_only_mentioned_do_not_speak(self):
        for lesson, name in ((10, "Sara"), (11, "Sara"), (18, "Mia"), (25, "Sara")):
            with self.subTest(lesson=lesson):
                path = audio.find_lesson(audio.ROOT / "lessons/a1", lesson)
                self.assertNotIn(name, audio.read_cast(path).values())

    def test_speaker_assignments_stay_out_of_the_import(self):
        path = audio.find_lesson(audio.ROOT / "lessons/a1", 6)
        body, _ = build_multipart(path)
        self.assertIn(path.read_bytes().split(b"Speakers:")[0], body)
        self.assertNotIn(b"Speakers:", body)
