# Revising A1 conversations

Work on one lesson per request. Use [A1/5](../lessons/a1/5.txt) as the complete bilingual example and [A1/7](../lessons/a1/7.txt) for a lesson with individual core words.

> Follow `workflows/revision.md` and update the next A1 conversation. Show me the revised dialogue.

Substitute an ID such as A1/10 for a specific lesson. For review only, give an opinion and a concrete alternative without editing.

## Find the lesson

- Sort [active A1 files](../lessons/a1/) by leading number. Both `6.txt` and `06_a_tennis_partner.txt` mean A1/6. Ignore `_` drafts and check for duplicate IDs before renaming.
- For “next,” inspect contents and choose the earliest incomplete conversion. A vocabulary edit alone doesn’t complete a lesson.
- Read the latest version and the preceding lesson if available. Preserve the user’s edits and the scene’s purpose. Apply requested changes across both languages, vocabulary lists and [speaker assignments](characters.md).

## Revise the English

1. Follow [Dialogue](dialog.md) for the opening, motivation, ending and both review tests. Track what each speaker knows and what changes. Use as many short turns as needed.
2. Check [grammar scope](grammar.md#determine-a-lessons-grammar-scope). Use the lesson’s new pattern naturally, like *at home* and *at nine*. A gap means review.
3. Use spoken American English. Contract naturally (*I’m*, *it’s*, *you’re*) and retain required full forms (*Yes, I am*).
4. Context can clarify a slightly advanced line. Simplify anything needing several explanations. *Let me help you* works early. *Let me help you find it* adds a third verb. Hearing a phrase neither advances the grammar sequence nor qualifies it as a core expression.
5. Read aloud without the title or summary. Vary mechanical repetition and keep meaningful echoes. In [A1/10](../lessons/a1/10.txt), *With milk?* asks about Mia’s coffee. *With milk!* specifies Sara’s tea.

## Write the Persian

Under the English title, set up the scene in one casual Iranian Persian sentence. Avoid spoilers when possible. Check who needs or offers help and whose belongings are involved.

> سَم هنوز خونه‌ست و فکر می‌کنه کلاسش ساعت ده شروع می‌شه.

Translate the dialogue into spoken Iranian Persian in a separate block. Write one line per English turn, preserving labels, meaning, names, timing and relationships. *Maybe it’s in your bag* becomes «شاید توی کیفت باشه.» Between classmates, *Here you go* can be «بیا». Add a polite alternative in parentheses only when useful.

## Build the vocabulary lists

**`Vocabulary:`** lists [A1 lemmas](../vocabs/a1.csv) alphabetically at their first use in English dialogue. Follow [vocabulary tracking](vocab_tracking.md) for eligible words and normalization. A1 has no minimum.

- When first use shifts, correct affected lists only. For example, *coffee* moved from A1/12 to A1/10. After a removal, find the next actual use. Preserve other dialogues and core lists.
- Verify every affected lesson. Update trackers only if coverage across A1 changes.

**`Core Vocabs:`** lists useful words and qualifying expressions in learning order. Choose selectively, without quotas or a separate expressions section. Individual words alone are fine.

### Test expressions in context

**Would a Persian speaker who knows the words and grammar understand the intended meaning?** If yes, teach individual words as needed. Keep the whole expression only when a direct reading misses the meaning. Allow natural Persian word order, omitted pronouns and different wording. Apply the same test to greetings, polite replies and complete sentences.

| Phrase | Decision in this scene |
| --- | --- |
| *Here you go* | Keep for handing something over. «اینجا می‌ری» misses «بفرما». |
| *You're welcome* | Keep after thanks. «خوش اومدی» misses «خواهش می‌کنم». |
| *I can't wait* ([A1/29](../lessons/a1/29.txt)) | Keep for eagerness («دلم می‌خواد هرچی زودتر برم خونه»). «نمی‌تونم صبر کنم» can imply inability. |
| *Thank you* | Omit. «ازت تشکر می‌کنم» conveys «ممنون». |
| *With milk?* | Omit. «با شیر؟» asks the same question. |
| *What about you?* and *You know what?* ([A1/21](../lessons/a1/21.txt)) | Omit. «تو چطور؟» returns the question and «می‌دونی چیه؟» signals a change of mind. |

In [A1/22](../lessons/a1/22.txt), *a piece of cake* means «یه تیکه کیک». The idiom *It’s a piece of cake* describes an easy task.

- Read both sides before checking [expressions.csv](../expressions/expressions.csv). Tests verify membership only. Copy the `expression` wording and punctuation for every multiword core entry. Check spelling and apostrophe variants before adding a missing expression with a new ID and category.
- Keep *next to* and *get up* only in `Vocabulary:` when first introduced. Exclude both from the catalog and core list.
- Expression-only edits leave dialogue, translation, first uses and trackers unchanged.

### Choose pairs

Pair common A1 opposites when they clarify the intended sense. Classes *start* and *finish*. Machines *start* and *stop*. For arrival, pair *early* and *late*.

Test each half of a conversational pair independently. In A1/5, keep both *Thank you* and *You're welcome* in the dialogue. Only the reply qualifies as a core expression.

Place partners together, separated by a comma. Add absent partners only to the core list, like *early* and *finish* in A1/7. Only actual dialogue earns first-use credit.

## Save and verify

Rename the original in place to `lessons/a1/<number>.txt` in UTF-8. Follow [A1/5](../lessons/a1/5.txt) for spacing. Start with the title, summary, English turns and Persian turns. End with three consecutive lines in this order.

```text
Vocabulary: …
Core Vocabs: …
Speakers: A=Sam, B=Sara
```

From the project root, check each edited file using its actual path.

```sh
python3 scripts/level_check.py lessons/a1/10.txt a1
python3 -m unittest scripts.tests.test_a1_expressions scripts.tests.test_a1_cast
```

- Complete [vocabulary and tracker checks](vocab_tracking.md#after-editing-lessons). Check core partners manually for level and meaning. Core-only changes leave first uses and trackers untouched.
- Reread after vocabulary edits. Verify the summary, translation, matching speaker labels and order, final cast, one active file per ID and intended changes only.
- Link the lesson and show the revised conversation, core items and new-word count. Report other files changed and unresolved checks. Leave the next lesson for the next request.
