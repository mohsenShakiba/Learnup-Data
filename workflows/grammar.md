# Grammar workflow

## Determine a Lesson's Grammar Scope

**The folder sets the level. The filename sets the first lesson.** For example, [`grammars/a1/02-articles.md`](../grammars/a1/02-articles.md) introduces articles in A1 lesson 2.

- Read the conversation’s leading number (`2.txt` and `02_the_lost_phone.txt` both mean 2). Include lower-level grammar and [same-level topics](../grammars/) numbered through that lesson. A matching number introduces new grammar. A gap means review. Skip unassigned `zz-` files.
- Allow only **uses taught** in those files. *What’s your name?* can precede general question formation. *Nice to meet you too* doesn’t teach *too hot*.
- Check all learner-facing text, including titles, instructions, short answers and exercises. Rewrite untaught forms, then reread everything. For conversations, also check [dialogue](dialog.md) and [vocabulary](vocab_tracking.md).

## Writing a Grammar Lesson

Use one UTF-8 file per topic in `grammars/<level>/`. Prefix a short lowercase topic with the zero-padded lesson number or `zz-`. A1 allows at most one new topic per conversation. Higher levels allow multiple topics per conversation.

Apply these five rules when writing or revising a lesson.

1. **Avoid overlap.** Give each use of a pattern one main lesson. Later lessons can reuse it or contrast it with a new use. Explain only what changes.
2. **Check for gaps.** Compare the conversations with the level’s [grammar scope](#determine-a-lessons-grammar-scope). Make sure every pattern learners need to produce is taught by its first required use. Cover essential forms, exceptions and short answers where relevant.
3. **Match the conversation.** For each assigned topic, find a line in the introducing conversation that naturally uses the pattern in the meaning taught. If none fits, revise the dialogue or the assignment.
4. **Make the lesson stand alone.** Explain when and how to use the pattern in everyday situations. Learners should understand the rule and examples without reading the conversation or knowing its characters. Supply any needed context in the lesson. For example, write *Does the plant need a lot of water?* if the reader has no way to know what *it* refers to.
5. **Keep it concise.** Use enough examples to show changes in form, word order or meaning. Cut sections and examples that add nothing new. Leave out quizzes and practice prompts.

Start [A1 lessons](#a1-markdown) with a short Persian rule. [A2 and higher](#learnup-json) may start with an example. Give each use a short Persian heading. Pair natural American English examples with contextual Persian translations. Group useful contrasts. Give unrelated examples and each dialogue turn separate cards.

### Tone and closing reminders for A1 grammar

Aim for 2–3 minutes. Speak to one learner. Use short sentences and everyday Iranian Persian, including in descriptions and headings. Try «اگه می‌خوای بپرسی کجاست، از where استفاده کن». Match «تو» or «شما» to the relationship.

Closing reminders are optional and A1-only. Reuse a familiar example to clarify one choice like *made* versus *didn’t make*. Skip it if the last example makes the point. Avoid new rules, stock sign-offs and promises that learning will be easy.

## File formats

Each topic needs a unique `name` and library `order` within its level. Estimate duration from the finished lesson.

### A1 Markdown

The importer compiles Markdown in memory. See [Articles](../grammars/a1/02-articles.md) for the complete lesson.

```markdown
---
version: 1
name: "Articles"
order: 4
minutes: 2
description: "کِی از a، an یا the استفاده کنی؟"
---

# حروف تعریف a، an و the

اگه طرف مقابل می‌دونه منظورت کدوم کتابه، از **the** استفاده کن.

## یه کتاب یا همون کتاب؟

> - EN: Is it a book?
> - FA: یه کتابه؟
> - EN: Is it the book?
> - FA: همون کتابه؟
```

- **Header** — All five fields are required, one per line. Use double-quoted JSON strings and positive integers. Optional `parentGrammarId` defaults to 0.
- **Sections** — Use one Persian `#` title, then `##` headings. LearnUp highlights a final section of Persian paragraphs alone as a [reminder](#tone-and-closing-reminders-for-a1-grammar).
- **Prose** — Separate blocks with blank lines. Wrapped lines join with spaces. Preserve Persian half-spaces. Use `**bold**` for emphasis and «…» for meanings.
- **Bullets** — Start each item with `- ` and keep consecutive items together. Use `**word**` to highlight a form and ` = ` to separate an English example from its Persian meaning.
- **Optional inline practice** — Only use this when requested. Start with `:::practice` followed by a space and the title. Number prompts from 1, put `____` in each blank and separate choices with pipes, as in `1. I saw ____. | he | **him** | his`. Mark exactly one answer in bold. End with `:::` on its own line. Keep the block free of blank lines. Answers stay in the reader and do not affect lesson tests.
- **Tables** — Use a separate Markdown pipe table with at least two columns. Include outer pipes, a header, a separator row with `---` in each cell, and one or more data rows. Keep cells nonempty and free of tabs and pipes. The importer emits one `htmlTag: 17` block with tab-separated cells and newline-separated rows, header first.
- **Cards** — One blockquote per card, one line per role. Repeat `EN` and `FA` pairs even for identical translations. The importer adds «…». Put full forms before contractions with one shared translation.

```markdown
> - EN: I am Sara.
> - EN: I’m Sara.
> - FA-BOTH: من سارام.
```

Legacy cards may pair one `EN` with one Persian explanation (`NOTE`). For new cards, translate first and put notes in a paragraph below.

### LearnUp JSON

Write A2 and higher in JSON. The A1 importer generates the same structure.

- **Topic** — Wrap in `{"grammar": …}` with `name`, `levelId` (A1–C1 map to 1–5), `order`, short Persian `description`, `estimatedTimeMinutes`, `parentGrammarId` (0 if standalone) and `lessons`.
- **Entries** — In `lessons`, assign consecutive `order` values starting at 1. Include plain-text `content`, `title`, `htmlTag`, `language` and `voiceId` (0 if silent).
- **Sections** — Set `htmlTag` to 1 for the opening heading, 2 for later headings and 0 for paragraphs. Copy heading `content` exactly into every section entry’s `title`, including the heading. Use `fa` for headings, explanations and translations.
- **Cards** — Follow each `en` paragraph immediately with `fa` under the same title. Separate examples with `\n`. Quote each matching translation separately on its own line. Full forms and contractions share one quoted translation. Legacy `NOTE` stays unquoted.

When migrating levels, retain originals until you verify generated payloads against them, including headings, titles and audio references.

## Review the grammar file

- Check the [five writing rules](#writing-a-grammar-lesson) against the surrounding lessons and the introducing conversation. Then set the conversation aside. Can learners tell when and how to use the pattern in a different situation?
- Check each example against its translation and the level vocabulary.
- To move a topic, rename it and check affected lessons for early uses and broken links.
- After any change, run `python3 scripts/import_grammars.py grammars --check` from the repository root. This validates without publishing. Checks and imports regenerate `<level>_grammar_to_lessons.csv` from `name` and the filename prefix (`zz-` leaves `conversation_id` blank). Never edit exports manually.
- Before publishing, preview translation order, full and short forms, and separate turns on a narrow screen. Preserve existing lesson links and verify saved updates.
