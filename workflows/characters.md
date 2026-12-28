# Characters and voices

Keep names, Persian spellings and [ElevenLabs voices](../scripts/generate_audio.py) fixed across lessons. Jobs, relationships and hometowns can change between scenes. Keep them consistent within each scene.

| Character | Persian | Voice in `VOICES` | Replaces in A1 drafts |
| --- | --- | --- | --- |
| Sam | سَم | Will | — |
| Alex | الکس | Eric | Ben (بِن) |
| Sara | سارا | Jessica | Anna (آنا) and Maya (مایا) |
| Mia | میا | Sarah | Leila (لیلا) |

## Choose the speakers

1. Read the English turns and Persian summary. Distinguish speakers, listeners and people only mentioned. In [A1/10](../lessons/a1/10.txt), A asks Sara about coffee, so Sara is B. Neither speaker is Mia.
2. Choose two different characters from the table, even for unnamed roles. Vary pairings when either role is open. Use names in speech only when natural.
3. Keep `A:` and `B:` in both languages. End revised lessons with one line like `Speakers: A=Mia, B=Sam` directly below `Core Vocabs:` ([A1/7](../lessons/a1/7.txt)). Use English names in A–B order, even when [B opens](../lessons/a1/35.txt).
4. Check introductions, direct address, cards, gifts, Persian text and linked grammar and tests. Update affected names. Name changes alone leave vocabulary lists and trackers unchanged.

## Check the result

The generator reads `Speakers:`. The importer omits it. From the project root, preview the actual level and IDs for free. Compare printed assignments with the dialogue.

```sh
python3 scripts/generate_audio.py --level a1 --lessons 1-25 --dry-run
python3 -m unittest scripts.tests.test_a1_cast
```

If English or voices change, update the [audio](audio.md) before publishing.
