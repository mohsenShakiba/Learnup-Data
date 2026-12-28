# Vocabulary tracking

## Vocabulary selection

Each level can use its own and lower-level vocabulary. Count only **first uses** from `vocabs/<level>.csv` in that level’s English dialogue. A1 has no minimum. A2–C2 require **at least 10 distinct new lemmas per conversation**.

- Read only `lessons/<level>/*.txt` files starting with a numeric ID, in number order. Both `6.txt` and `06_title.txt` mean lesson 6. Ignore `_` drafts. Earlier dialogue counts even when its `Vocabulary:` line missed a word.
- Count each eligible dictionary form once, including listed function words. Normalize *starts → start*, *books → book* and *don’t → do + not*. Exclude titles, summaries, translations, labels, names, countries, punctuation and vocabulary lists.
- Check meaning and [grammar](grammar.md#determine-a-lessons-grammar-scope) separately. Replace unavailable words or add and classify them in the appropriate CSV. Track the 500 words in [b2_hard.csv](../vocabs/b2_hard.csv) at C1.
- Choose [natural wording](dialog.md#natural-dialogue-workflow). Drop forced targets. Expand a relevant part of the scene if needed. Never pad the dialogue or dictionary to reach a count.

### B1 word forms

Use [reviewed aliases and exceptions](../vocabs/b1_word_forms.json). The earliest form earns the credit, including participial adjectives.

| Case | Rule |
| --- | --- |
| Inflections | Count *annoy*, *annoyed* and *annoying* once. Credit *qualified* to *qualify*. |
| Earlier or later base | *Fixed → fix* and *relaxed → relax* earn no new B1 credit. For a higher-level base, retain the B1 representative (*disappointed → disappointing*). |
| Distinct words | Keep *breath/breathe*, *responsible/responsibility*, adjectives and their *-ly* adverbs separate. Distinguish *goods/good*, *indoors/indoor* and *IT/it*. |
| Irregular forms | Use reviewed mappings like *frozen → freeze*. Review others manually. Never infer by stripping letters or automatically credit *bought* to *buy*. |

## After editing lessons

1. Verify first uses in dialogue. Record A1’s actual count and check the A2–C2 minimum. List only new lemmas in `Vocabulary:`. If credit moves or forms merge, correct all affected lessons, including earlier ones. Keep valid dialogue forms. Replace lost credits where needed for the A2–C2 minimum.
2. Update [trackers](#tracker-rules) only if level coverage changes. Add unresolved words to [need_attention.csv](../lessons/need_attention.csv) and remove resolved ones.
3. From the project root, check each edited file with all allowed levels from A1 through the target, comma-separated. For example, run `python3 scripts/level_check.py lessons/b1/01_water_under_the_sink.txt a1,a2,b1`.
4. Inspect above-level and unlisted words, inflections and split contractions. Check titles, first uses, counts, [grammar](grammar.md#determine-a-lessons-grammar-scope) and [dialogue](dialog.md) separately.

## Tracker rules

Each canonical lemma belongs in exactly one of its level’s two trackers under `lessons/`.

- `<level>_used_vocabs.csv` lists lemmas used anywhere in active dialogue at that level, alphabetically.
- `<level>_missing_vocabs.csv` keeps the remaining lemmas in source order. Return a removed word only after its last active use disappears.

Validate coverage, uniqueness and order from the project root. Verify first uses against dialogue separately.

```sh
python3 - <<'PY'
import csv
def lemmas(path):
    with open(path, encoding="utf-8-sig") as source:
        return [row["lemma"] for row in csv.DictReader(source)]

for level in "a1 a2 b1 b2 c1 c2".split():
    source = lemmas(f"vocabs/{level}.csv")
    used = lemmas(f"lessons/{level}_used_vocabs.csv")
    missing = lemmas(f"lessons/{level}_missing_vocabs.csv")
    assert len(source) == len(set(source)), (level, "duplicate source lemma")
    seen = set(used)
    assert used == sorted(seen) and seen <= set(source), (level, "used")
    assert missing == [word for word in source if word not in seen], (level, "missing")
PY
```

## Lesson vocabulary order

LearnUp displays comma-separated `Core Vocabs:` in file order, falling back to `Vocabulary:`. Keep expressions together. Each lesson’s `LessonVocab.Order` starts at 1.

After reordering existing lessons, preview the [sync](../scripts/sync_lesson_vocab_order.py), then apply. Use Python 3, psycopg 3, the `AddLessonVocabOrder` migration and either `DATABASE_URL` or standard PostgreSQL variables with `~/.pgpass`.

```sh
python3 scripts/sync_lesson_vocab_order.py a1 1-5
python3 scripts/sync_lesson_vocab_order.py a1 1-5 --apply
```

Sync verifies all selected titles and vocabulary lists before writing. It changes only positions and rolls back the batch on verification failure.
