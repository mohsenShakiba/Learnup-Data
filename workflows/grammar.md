# Grammar workflow

## Determine a Lesson's Grammar Scope

**The folder sets the level. The filename sets the first lesson.** For example, [`grammars/a1/02-articles.md`](../grammars/a1/02-articles.md) introduces articles in A1 lesson 2.

- Read the conversation’s leading number (`2.txt` and `02_the_lost_phone.txt` both mean 2). Include lower-level grammar and [same-level topics](../grammars/) numbered through that lesson. A matching number introduces new grammar. A gap means review. Skip unassigned `zz-` files.
- Allow only **uses taught** in those files. *What’s your name?* can precede general question formation. *Nice to meet you too* doesn’t teach *too hot*.
- Check all learner-facing text, including titles, instructions, short answers and exercises. Rewrite untaught forms, then reread everything. For conversations, also check [dialogue](dialog.md) and [vocabulary](vocab_tracking.md).

## Writing a Grammar Lesson

Write as if one learner asked you to explain the topic in a chat. Use everyday Iranian Persian and natural American English examples suited to their level. Give them enough context to understand when and how to use the grammar on their own.

Choose the approach, order and length that best explain this topic. Use sections, tables, comparisons or a closing tip only when they help. Keep quizzes in the [separate lesson tests](../tests/README.md).

## File formats

Use one UTF-8 file per topic in `grammars/<level>/`. Prefix a short lowercase topic with the zero-padded lesson number or `zz-`. A1 allows at most one new topic per conversation. Higher levels allow multiple topics per conversation.

Each topic needs a unique `name` and library `order` within its level. Estimate duration from the finished lesson.

### A1 Markdown

The importer compiles Markdown in memory. See [Object Pronouns](../grammars/a1/15-object-pronouns.md) for examples of optional formatting. This excerpt shows the header and card syntax.

```markdown
---
version: 1
name: "Articles"
order: 2
minutes: 2
description: "کِی از a، an یا the استفاده کنی؟"
---

# حروف تعریف a، an و the

اگه طرف مقابل می‌دونه منظورت کدوم کتابه، از **the** استفاده کن.

## ۱. یه کتاب یا همون کتاب؟

> - EN: Is it a book?
> - FA: یه کتابه؟
> - EN: Is it the book?
> - FA: همون کتابه؟
```

- **Header** — All five fields are required, one per line. Use double-quoted JSON strings and positive integers. Optional `parentGrammarId` defaults to 0.
- **Sections** — Use one Persian `#` title. A `##` subheading can follow the title directly. LearnUp highlights a final subsection containing only Persian paragraphs as a reminder.
- **Prose** — Separate blocks with blank lines. Wrapped lines join with spaces. Preserve Persian half-spaces. Use `**bold**` for emphasis and «…» for meanings.
- **Important rule** — Put `:::important` on its own line, followed by one short Persian paragraph and a closing `:::` on its own line. Leave no blank lines inside the block. LearnUp displays «نکتهٔ مهم» automatically. Reserve this for a rule learners need to remember.
- **Bullets** — Start each item with `- ` and keep consecutive items together. Use `**word**` to highlight a form and ` = ` to separate an English example from its Persian meaning.
- **Common mistakes** — When a contrast helps, explain it in Persian and use a separate two-line list. Write `- ❌ She **like** tea.` followed by `- ✅ She **likes** tea.` on the next line. Mark every row, keep the English examples parallel, and highlight the part that changes. LearnUp shows Persian labels and icons. These lists stay silent.
- **Tables** — Use a separate Markdown pipe table with at least two columns. Include outer pipes, a header, a separator row with `---` in each cell, and one or more data rows. Keep cells nonempty and free of tabs and pipes. Pair an English example with its Persian meaning in the same cell using `You drink coffee. = تو قهوه می‌خوری.`. LearnUp displays the meaning underneath. Skip this when the row already includes a translation or only compares forms. The importer emits one `htmlTag: 17` block with tab-separated cells and newline-separated rows, header first.
- **Examples** — Include at least one example card or a table row with an English example and its Persian meaning.
- **Cards** — Use one blockquote per card, one line per role. Repeat `EN` and `FA` pairs even for identical translations. The importer adds «…». Put full forms before contractions with one shared translation.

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
- **Bullets and tables** — Use `htmlTag` 6 for newline-separated items without leading dashes and 17 for tab-separated cells with one row per line, header first. Use `fa` for the block language.
- **Important rule** — Use `htmlTag` 13 (Strong), `fa` and `voiceId` 0. Store only the rule text.

When migrating levels, retain originals until you verify generated payloads against them, including headings, titles and audio references.

## Review the grammar file

- Check the topic against the [grammar scope](#determine-a-lessons-grammar-scope) and the introducing conversation. Verify the examples and translations. Could the learner use the pattern in a new sentence?
- To move a topic, rename it and check affected lessons for early uses and broken links.
- After any change, run `python3 scripts/import_grammars.py grammars --check` from the repository root. This validates without publishing. Checks and imports regenerate `<level>_grammar_to_lessons.csv` from `name` and the filename prefix (`zz-` leaves `conversation_id` blank). Never edit exports manually.
- Before publishing, preview the lesson on a narrow screen. Preserve existing lesson links and verify saved updates.
