# Writing lesson tests

Write **10 questions** per lesson. Aim for roughly half on the current lesson and half on review. Aim for a similar balance between grammar and vocabulary. Adjust both splits to fit the lesson, and always cover both skills.

1. **Choose the material.** Read the lesson’s vocabulary lists and check `grammars/<level>/<level>_grammar_to_lessons.csv`. Give more practice to a new grammar pattern or to vocabulary when the grammar is familiar. If there’s no new grammar, practice a pattern from the lesson.
2. **Choose what to review.** Mix recent and older lessons when possible. For A1 lesson 1, use only the current material.
3. **Write and check each question.** Test one skill at a time using familiar language. Give four distinct choices with one clearly correct answer. Mix the questions and vary the correct answer’s position.

## Test format

Save a JSON array in `tests/<level>/<lesson>.json`, using the lesson number within the level. See [A1 lesson 1](a1/1.json) for an example.

| `Type` | Learnup question type | `Question` | Choices |
| --- | --- | --- | --- |
| 1 | `FindTheRightWord` | Persian meaning | English words |
| 2 | `FindTheRightTranslation` | English word | Persian meanings |
| 3 | `FillInTheBlanks` | Short, natural English sentence with one `___` | English completions |

Each question has `Type`, `Question`, and an `Options` array. Each option has `Text` and a Boolean `IsCorrect`. Set exactly one to `true`. These flags serve as the answer key.

When importing, use the lesson’s database ID. Learnup maps `Type` to `TestQuestionType` and uses `TestType.Vocab` for all three formats, including grammar questions.
