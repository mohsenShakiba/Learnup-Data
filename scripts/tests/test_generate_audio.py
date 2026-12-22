"""Offline coverage for the lesson audio generator."""

import argparse
import base64
import io
import json
import os
import tempfile
import unittest
from contextlib import redirect_stdout
from importlib.util import find_spec
from pathlib import Path
from unittest.mock import patch

from scripts import generate_audio as audio


class AudioTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.path = self.root / "lessons/a1/1.txt"
        self.path.parent.mkdir(parents=True)
        self.path.write_text(
            "Greetings\n\nسلام\n\nA: Hi, I'm Sam.\nB: Hello.\n\n"
            "A: سلام.\nB: سلام.\n\nVocabulary: hello\nCore Vocabs: hi\nSpeakers: A=Sam, B=Sara\n",
            encoding="utf-8",
        )

    def test_english_only(self):
        self.assertEqual(audio.read_lesson(self.path),
                         ("Greetings", [("A", "Hi, I'm Sam."), ("B", "Hello.")]))
        self.path.write_text("Hello\nA: Hi!\nB: Hi!\nVocabulary: hi\n")
        self.assertEqual(audio.read_lesson(self.path)[1], [("A", "Hi!"), ("B", "Hi!")])

    def test_revised_lesson_requires_two_known_characters(self):
        lesson = self.path.read_text(encoding="utf-8").split("Speakers:")[0]
        with patch.object(audio, "ROOT", self.root):
            for footer in ("", "Speakers: A=Sam", "Speakers: A=Sam, B=Sam",
                           "Speakers: A=Sam, B=Unknown", "Speakers: A=Sam, A=Mia",
                           "Speakers: A=Sam, B=Sara\nSpeakers: A=Alex, B=Mia"):
                with self.subTest(footer=footer), self.assertRaises(ValueError):
                    self.path.write_text(lesson + footer, encoding="utf-8")
                    audio.lesson_turns("a1", 1)

    def test_lesson_assignments_follow_labels_when_b_starts(self):
        self.path.write_text("Greetings\nB: Hi!\nA: Hello!\nVocabulary: hello\n"
                             "Core Vocabs: hi\nSpeakers: A=Mia, B=Alex\n")
        with patch.object(audio, "ROOT", self.root):
            _, turns = audio.lesson_turns("a1", 1)
        self.assertEqual(json.loads(audio.request_body(turns))["inputs"], [
            {"text": "Hi!", "voice_id": audio.VOICES["Alex"]},
            {"text": "Hello!", "voice_id": audio.VOICES["Mia"]},
        ])

    def test_unrevised_lesson_keeps_original_voices(self):
        with patch.object(audio, "ROOT", self.root):
            self.path.write_text("Greetings\nA: Hi!\nB: Hi!\nVocabulary: hi\n")
            _, turns = audio.lesson_turns("a1", 1)
            self.assertEqual([t["voice"] for t in turns], [audio.VOICES["Sam"], audio.VOICES["Sara"]])

    def test_ranges_and_filename_variants(self):
        self.assertEqual(audio.lesson_numbers("1-3,2,5"), [1, 2, 3, 5])
        with self.assertRaises(argparse.ArgumentTypeError):
            audio.lesson_numbers("3-1")
        other = self.path.with_name("01_greetings.txt")
        other.touch()
        with self.assertRaises(ValueError):
            audio.find_lesson(self.path.parent, 1)
        self.path.unlink()
        self.assertEqual(audio.find_lesson(self.path.parent, 1), other)

    def test_segment_matching(self):
        turns = [{"voice": "a"}, {"voice": "b"}]
        segments = [
            {"dialogue_input_index": i, "voice_id": v, "start_time_seconds": start,
             "end_time_seconds": end}
            for i, v, start, end in [(0, "a", 0, .4), (0, "a", .4, 1), (1, "b", 1.1, 2)]
        ]
        bounds = audio.segment_bounds(segments, turns, 48000)
        self.assertEqual(bounds, [(0, 24000), (26400, 48000)])
        with self.assertRaises(ValueError):
            audio.segment_bounds(segments[:2], turns, 48000)
        segments[2]["start_time_seconds"] = .9
        with self.assertRaises(ValueError):
            audio.segment_bounds(segments, turns, 48000)

    def test_last_timestamp_may_include_trailing_silence(self):
        segment = {"dialogue_input_index": 0, "voice_id": "a",
                   "start_time_seconds": 0, "end_time_seconds": 9.44}
        turns = [{"voice": "a"}]
        length = round(9.36 * audio.RATE)
        self.assertEqual(audio.segment_bounds([segment], turns, length), [(0, length)])
        with self.assertRaises(ValueError):
            audio.segment_bounds([segment], turns, length - audio.RATE)

    @staticmethod
    def response(turns):
        # Two short tones with a 200 ms pause. Provider timestamps fall 70 ms
        # into the second tone, so the cut needs to move back to the silence.
        tone = b"\x00\x10" * 21600
        data = {
            "audio_base64": base64.b64encode(tone + bytes(9600) + tone).decode(),
            "voice_segments": [
                {"dialogue_input_index": 0, "voice_id": turns[0]["voice"],
                 "start_time_seconds": 0, "end_time_seconds": 1.17},
                {"dialogue_input_index": 1, "voice_id": turns[1]["voice"],
                 "start_time_seconds": 1.17, "end_time_seconds": 2.08},
            ],
        }
        return io.BytesIO(json.dumps(data).encode())

    @patch.dict(os.environ, {"ELEVENLABS_API_KEY": "test-secret"})
    @patch.object(audio, "urlopen")
    def test_elevenlabs_request_and_cache(self, api):
        turns = [{"text": "Hi.", "voice": "a"}, {"text": "Hello.", "voice": "b"}]
        api.return_value = self.response(turns)
        path = audio.source_path(self.root, turns)
        data = audio.elevenlabs_source(turns, path)
        self.assertEqual(audio.elevenlabs_source(turns, path), data)
        api.assert_called_once()
        request = api.call_args.args[0]
        self.assertEqual(json.loads(request.data)["model_id"], "eleven_v4")
        self.assertEqual(request.get_header("Xi-api-key"), "test-secret")
        self.assertEqual(json.loads(request.data)["inputs"],
                         [{"text": "Hi.", "voice_id": "a"}, {"text": "Hello.", "voice_id": "b"}])
        self.assertNotIn(b"test-secret", request.data)
        self.assertNotIn(b"test-secret", path.read_bytes())
        turns[0]["voice"] = "c"
        self.assertNotEqual(audio.source_path(self.root, turns), path)

    @unittest.skipUnless(find_spec("numpy"), "Requires NumPy")
    def test_sentence_pause_and_question(self):
        import numpy as np

        turns = [{"text": "Hi. Sam?"}, {"text": "Yes."}]
        samples = np.full(48000, 0.1)
        samples[4800:7200] = 0
        samples[21600:26400] = 0
        bounds = [(0, 28080), (28080, 48000)]
        alignment = {
            "characters": list("Hi. Sam?Yes."),
            "character_end_times_seconds": [.1, .15, .27, .3, .45, .6, .7, .96, 1.3, 1.4, 1.6, 2],
        }
        pauses = audio.find_pauses(samples, turns, bounds, alignment)
        self.assertEqual(pauses, [audio.Pause(250, 100, 460, False), audio.Pause(1000, 200, 1040, True)])
        samples[4800:7200] = 0.1
        self.assertEqual(audio.find_pauses(samples, turns, bounds, alignment), pauses[1:])
        samples[21600:26400] = 0.1
        with self.assertRaisesRegex(ValueError, "No clean break"):
            audio.find_pauses(samples, turns, bounds, alignment)

    @unittest.skipUnless(find_spec("numpy") and find_spec("imageio_ffmpeg"), "Requires audio dependencies")
    @patch.dict(os.environ, {"ELEVENLABS_API_KEY": "test-secret"})
    @patch.object(audio, "urlopen")
    def test_render_skip_reprocess_and_failed_generation(self, api):
        args = argparse.Namespace(level="a1", output=self.root / "out",
                                  force=False, dry_run=False, reprocess=False)
        folder = args.output / "a1/1"
        with patch.object(audio, "ROOT", self.root), redirect_stdout(io.StringIO()):
            _, turns = audio.lesson_turns("a1", 1)
            api.return_value = self.response(turns)
            audio.generate(args, 1)
            meta = json.loads((folder / "metadata.json").read_text())
            original = (folder / "conversation.mp3").read_bytes()
            self.assertEqual(meta["provider"], "elevenlabs")
            self.assertEqual(meta["tempo"], 0.90)
            first, second = meta["turns"]
            self.assertAlmostEqual(second["start_ms"] - first["end_ms"], 920 - 200 / 0.90, delta=1)
            self.assertEqual(meta["duration_ms"], second["end_ms"])
            for turn in meta["turns"]:
                self.assertEqual(audio.decoded_ms(folder / turn["file"]), turn["end_ms"] - turn["start_ms"])
            audio.generate(args, 1)
            (folder / "02.mp3").unlink()
            audio.generate(args, 1)
            self.assertTrue((folder / "02.mp3").exists())
            args.reprocess = True
            audio.generate(args, 1)
            self.assertEqual((folder / "conversation.mp3").read_bytes(), original)
            self.path.write_text("Greetings\nA: Hey.\nB: Hi.\n")
            with self.assertRaisesRegex(ValueError, "No cached"):
                audio.generate(args, 1)
            api.assert_called_once()
            args.reprocess = False
            api.side_effect = RuntimeError("unavailable")
            with self.assertRaises(RuntimeError):
                audio.generate(args, 1)
            self.assertEqual(json.loads((folder / "metadata.json").read_text()), meta)
            self.assertEqual((folder / "conversation.mp3").read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
