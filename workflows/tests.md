# Writing lesson tests

Keep the **lesson quiz** and **review quiz** separate. Each quiz covers both vocabulary and grammar. Let the material determine the number of questions and the balance between skills. There’s no fixed count or required split.

Save each lesson quiz using the [test file format](#test-format).

## Lesson quiz

1. Read the conversation, vocabulary lists and relevant grammar lessons. Check [grammar scope](grammar.md#determine-a-lessons-grammar-scope). Identify what learners need to understand or say in this situation.
2. Prioritize new words and expressions that carry the main meaning or are useful in similar conversations. Test the meaning used in the lesson.
3. Cover the main uses of new grammar, especially forms learners could easily confuse. If the lesson introduces no new grammar, choose a familiar pattern central to the conversation.
4. Check that each priority has a question. Add another question when it tests a different use or distinction. Remove questions that only swap names or repeat the same point.

For example, [A1 lesson 40](../lessons/a1/40.txt) introduces no new grammar. Focus on words like *gym*, *twice* and *busy* and practice time expressions like *on Saturday* and *at six*.

## Review quiz

Select questions from earlier lesson quizzes. Mix recent and older material when possible, giving priority to useful words and patterns learners will need again. Skip the review quiz for A1 lesson 1. Keep review questions out of the current lesson’s JSON file.

## Question quality

Test one skill per question in familiar language. Use natural American English. Give four distinct, plausible choices with one clear answer. Mix vocabulary and grammar questions and vary the correct answer position.

## A1 explanations

Only A1 requires a nonempty `Explanation` beside `Question`. Omit it elsewhere. Write one or two short plain-text sentences in conversational Persian. Learners see them after any answer and during review. Avoid references to the learner’s choice or option positions.

- **Grammar** — Connect a clue to the correct form. For “Let’s ___ together!” write “بعد از Let’s شکل سادهٔ فعل میاد. «Let’s cook together!» یعنی «بیا با هم آشپزی کنیم!»”
- **Vocabulary** — Show the intended meaning in context. For “busy” in lesson 40, write “وقتی دربارهٔ یه مکان حرف می‌زنیم، busy یعنی «شلوغ». «The gym is busy» یعنی «باشگاه شلوغه».”

## Test format

Save a JSON array in `tests/<level>/<lesson>.json` using the lesson number, as in [A1/1](../tests/a1/1.json). Each question needs `Type`, `Question` and an `Options` array. For A1 only, include a nonempty [`Explanation`](#a1-explanations) beside `Question`. Each option has `Text` and a Boolean `IsCorrect`. Exactly one `true` identifies the answer.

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
