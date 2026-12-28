# Writing lesson tests

Write **10 questions** per lesson. Aim for half current material and half review, balancing grammar and vocabulary. Adjust both splits as needed and always cover both skills.

1. Read the vocabulary lists and check [grammar scope](../workflows/grammar.md#determine-a-lessons-grammar-scope). Emphasize new grammar. If grammar is familiar, favor vocabulary and practice a pattern from the lesson.
2. Mix recent and older review material when possible. A1 lesson 1 uses only current material.
3. Test one skill per question in familiar language. Give four distinct choices with one clear answer. Mix questions and vary the answer position.

## A1 explanations

Only A1 requires a nonempty `Explanation` beside `Question`. Omit it elsewhere. Write one or two short plain-text sentences in conversational Persian. Learners see them after any answer and during review. Avoid references to the learner’s choice or option positions.

- **Grammar** — Connect a clue to the correct form. For “Let’s ___ together!” write “بعد از Let’s شکل سادهٔ فعل میاد. «Let’s cook together!» یعنی «بیا با هم آشپزی کنیم!»”
- **Vocabulary** — Show the intended meaning in context. For “busy” in lesson 40, write “وقتی دربارهٔ یه مکان حرف می‌زنیم، busy یعنی «شلوغ». «The gym is busy» یعنی «باشگاه شلوغه».”

## Test format

Save a JSON array in `tests/<level>/<lesson>.json` using the lesson number, as in [A1/1](a1/1.json). Each question needs `Type`, `Question` and an `Options` array. Each option has `Text` and a Boolean `IsCorrect`. Exactly one `true` identifies the answer.

| `Type` | `TestQuestionType` | `Question` | Choices |
| --- | --- | --- | --- |
| 1 | `FindTheRightWord` | Persian meaning | English words |
| 2 | `FindTheRightTranslation` | English word | Persian meanings |
| 3 | `FillInTheBlanks` | Short, natural English sentence with one `___` | English completions |

Import using the lesson’s database ID. LearnUp uses `TestType.Vocab` for all three formats, including grammar.

## Updating existing A1 tests

Apply the server’s `AddTestExplanation` migration first. Set `DATABASE_URL` for the target PostgreSQL database. From the project root, preview with Python and psycopg, then apply.

```sh
python3 scripts/sync_test_explanations.py
python3 scripts/sync_test_explanations.py --apply
```

The [sync script](../scripts/sync_test_explanations.py) matches published English A1 tests by lesson order, type, prompt, choices and answer key. Choice order can vary. Any mismatch stops the update. Only `Test.Explanation` changes, preserving answers and scores.
