# Characters and voices

Use these four characters for course conversations. Each keeps the same English name, Persian spelling, and ElevenLabs voice in every lesson. Jobs, relationships, hometowns, and other background details can change between lessons. Keep them consistent within each scene.

| Character | Persian | ElevenLabs voice | Replaces in earlier A1 drafts |
| --- | --- | --- | --- |
| Sam | سَم | Will | — |
| Alex | الکس | Eric | Ben (بِن) |
| Sara | سارا | Jessica | Anna (آنا) and Maya (مایا) |
| Mia | میا | Sarah | Leila (لیلا) |

The [audio generator](../scripts/generate_audio.py) stores the voice IDs in `VOICES`. Sara uses **Jessica**. The voice called **Sarah** belongs to Mia.

## Choose the speakers

1. Read the English turns and Persian summary. Identify who speaks, who is being addressed, and who is only mentioned. In [A1/9](../lessons/a1/9.txt), A asks “Sara, where’s my book?” so Sara is B. In [A1/11](../lessons/a1/11.txt), both speakers talk about Sara. Choose two other speakers.
2. Assign two different characters to A and B. Use the same four for unnamed roles such as a doctor, customer, or coworker. Leave the names out of the dialogue when people would naturally speak without them. Vary the pairings when either role is open.
3. End each revised lesson with one `Speakers:` line immediately below `Core Vocabs:`. Use the characters’ English names in A then B order, even when B speaks first, as in [A1/29](../lessons/a1/29.txt). [A1/6](../lessons/a1/6.txt) ends with these lines.

   ```text
   Vocabulary: at, first, Friday, home, late, Monday, nine, on, start, time
   Core Vocabs: home, time, start, finish, early, late, Monday, Friday
   Speakers: A=Mia, B=Sam
   ```

4. Keep `A:` and `B:` in both language blocks. Check introductions, direct address, names on cards and gifts, and the Persian summary and translation. Update linked grammar examples and test questions that refer to the same people. A name change alone leaves both vocabulary lists and trackers unchanged.

## Check the result

The audio generator reads the assignments directly from each lesson. The importer omits the `Speakers:` line. From the project root, preview the edited lessons and compare the printed A/B assignments with the conversation. Use the actual level and lesson numbers.

```sh
python3 scripts/generate_audio.py --level a1 --lessons 1-25 --dry-run
python3 -m unittest scripts.tests.test_a1_cast
```

The preview uses no credits. A lesson with changed English or voices needs matching audio before publication. Follow the [audio workflow](audio.md) for recording and review.
