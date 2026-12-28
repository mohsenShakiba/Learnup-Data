# Writing lesson tests

Write **10 questions** per lesson. Aim for roughly half on the current lesson and half on review. Aim for a similar balance between grammar and vocabulary. Adjust both splits to fit the lesson, and always cover both skills.

1. **Choose the material.** Read the lesson’s vocabulary lists and look for its lesson prefix in `grammars/<level>/` using the [grammar scope rules](../workflows/grammar.md#determine-a-lessons-grammar-scope). Give more practice to a new grammar pattern or to vocabulary when the grammar is familiar. If there’s no new grammar, practice a pattern from the lesson.
2. **Choose what to review.** Mix recent and older lessons when possible. For A1 lesson 1, use only the current material.
3. **Write and check each question.** Test one skill at a time using familiar language. Give four distinct choices with one clearly correct answer. Mix the questions and vary the correct answer’s position.
4. **Explain each A1 answer.** Write one or two short sentences in conversational Persian. Learners see the explanation after submitting either a correct or an incorrect answer and when reviewing their answers.

## A1 explanations

Add a nonempty `Explanation` string to each A1 question, alongside `Question`. Leave it out for other levels. Use plain text and avoid references to option positions or the learner’s choice.

- **Grammar.** Point out the clue in the sentence and explain how it determines the correct form. For “Let’s ___ together!” you could write “بعد از Let’s شکل سادهٔ فعل میاد. «Let’s cook together!» یعنی «بیا با هم آشپزی کنیم!»”
- **Vocabulary.** Show the intended meaning in a familiar phrase or example. For “busy” in lesson 40, write “وقتی دربارهٔ یه مکان حرف می‌زنیم، busy یعنی «شلوغ». «The gym is busy» یعنی «باشگاه شلوغه».”

## Test format

Save a JSON array in `tests/<level>/<lesson>.json`, using the lesson number within the level. See [A1 lesson 1](a1/1.json) for an example.

| `Type` | Learnup question type | `Question` | Choices |
| --- | --- | --- | --- |
| 1 | `FindTheRightWord` | Persian meaning | English words |
| 2 | `FindTheRightTranslation` | English word | Persian meanings |
| 3 | `FillInTheBlanks` | Short, natural English sentence with one `___` | English completions |

Each question has `Type`, `Question`, and an `Options` array. Each option has `Text` and a Boolean `IsCorrect`. Set exactly one to `true`. These flags serve as the answer key.

When importing, use the lesson’s database ID. Learnup maps `Type` to `TestQuestionType` and uses `TestType.Vocab` for all three formats, including grammar questions.

## Updating existing A1 tests

Apply the Learnup server’s `AddTestExplanation` migration first. From the Language repository root, use Python with `psycopg` installed and set `DATABASE_URL` to the target PostgreSQL database. Preview the changes, then save them with `--apply`.

```sh
python scripts/sync_test_explanations.py
python scripts/sync_test_explanations.py --apply
```

The script matches published English A1 tests by lesson order, question type, prompt, and choices including the answer key. Choice order can vary. A mismatch stops the update. Only `Test.Explanation` changes, so existing answers and scores stay intact.
