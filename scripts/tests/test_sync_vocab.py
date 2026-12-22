import unittest
from unittest.mock import Mock, patch

from scripts import sync_vocab
from scripts.translate_vocab import PARTS_OF_SPEECH


class VocabSyncTests(unittest.TestCase):
    def test_each_part_of_speech_has_a_distinct_database_type(self):
        self.assertEqual(set(sync_vocab.TYPES), set(PARTS_OF_SPEECH))
        self.assertEqual(set(sync_vocab.TYPES.values()), set(range(1, len(PARTS_OF_SPEECH) + 1)))
        self.assertEqual([sync_vocab.TYPES[key] for key in ("noun", "verb", "adjective", "adverb")],
                         [1, 2, 3, 4])

    def test_existing_senses_keep_their_ids_and_drop_the_old_type_prefix(self):
        sense = {
            "part_of_speech": "interjection", "definition_en": "a greeting",
            "translation_fa": "سلام", "example_en": "Hi!", "example_fa": "سلام!",
        }
        source = {("hi", "A1"): {"senses": [sense]}}
        with patch.object(sync_vocab, "load_vocabulary", return_value=[{"lemma": "hi", "level": "A1"}]), \
             patch.object(sync_vocab, "load_completed", return_value=source):
            entries = sync_vocab.read_entries()

        words = [("hi", 42, 1, "سلام", 1)]
        old = (42, 85, "سلام", "(interjection) a greeting", "Hi!", "سلام!", 0)
        updated = ("سلام", "a greeting", "Hi!", "سلام!", 10)
        db = Mock()
        db.execute.side_effect = [words, [old], words, [(42, 85, *updated)]]
        self.assertEqual(sync_vocab.plan(db, entries), ([], [], [], [(*updated, 85)], 0))
        self.assertEqual(sync_vocab.plan(db, entries), ([], [], [], [], 0))
