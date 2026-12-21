# A1 conversation tests

Each file contains 20 Learnup questions for one A1 lesson. The filename gives the lesson order within A1. Use the corresponding lesson’s database ID when associating the questions with a lesson.

| Type | Learnup question type | Question | Choices | Count per lesson |
| --- | --- | --- | --- | ---: |
| 1 | `FindTheRightWord` | Persian meaning | English words | 6 |
| 2 | `FindTheRightTranslation` | English word | Persian meanings | 6 |
| 3 | `FillInTheBlanks` | English sentence with one `___` | English completions | 8 |

## Lessons and answer keys

Each letter is the position of the correct option in the file, from A to D. If the choices are shuffled, use `IsCorrect` to score each answer.

| Conversation | Test | 1–5 | 6–10 | 11–15 | 16–20 |
| --- | --- | --- | --- | --- | --- |
| [Meeting Someone New](../../lessons/a1/1.txt) | [1.json](1.json) | B D C A A | C B B D C | C A C B D | A A B D D |
| [Meeting Alex and Mia](../../lessons/a1/2.txt) | [2.json](2.json) | C B D C B | C A B A C | A D C D A | B A B D D |
| [A Pen for Class](../../lessons/a1/3.txt) | [3.json](3.json) | B A A D C | C A C B D | C D B D A | A B B C D |
| [The Wrong Time](../../lessons/a1/4.txt) | [4.json](4.json) | D A B A B | C B A D A | D C B C C | D D C A B |
| [A Book at Home](../../lessons/a1/5.txt) | [5.json](5.json) | D D C D A | A B C B A | D A B C C | A D C B B |

## Learnup format

Each JSON array matches `TestPipeline.TestGenerationResult[]`. One entry represents one question. Each entry has `Type`, `Question`, and four `Options`. Each option has `Text` and a Boolean `IsCorrect`. Exactly one option is correct.

The pipeline passes the numeric `Type` to `Test.Publish` as the question’s `TestQuestionType`. It supplies the lesson ID and the separate `TestType.Vocab` category when constructing the test. This also applies to fill-in-the-blank questions that practice grammar.
