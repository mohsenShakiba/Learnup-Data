# Grammar Markdown contract v1

A1 uses Markdown as the editable source. Browse the [A1 index](../grammars/a1/README.md) or read the [complete Articles example](../grammars/a1/02-articles-02.md). The [importer](../scripts/import_grammars.py) converts Markdown to JSON in memory and continues to accept the existing JSON files for A2 and higher.

Run this local check from the repository root after editing. It prepares the entire batch without sending any requests.

```sh
python3 scripts/import_grammars.py grammars --check
```

## Writing a lesson

Use one UTF-8 file per topic. Save the lesson as `grammars/a1/<lesson>-<topic>-<lesson>.md` alongside `a1_grammar_to_lessons.csv`. Put the library details at the top, then write the lesson in reading order.

```markdown
---
version: 1
name: "Articles"
order: 4
minutes: 2
description: "کِی از a، an یا the استفاده کنی؟"
---

# حروف تعریف a، an و the

وقتی از یه نفر یا یه چیز قابل‌شمارش حرف می‌زنی، اگه طرف مقابل می‌دونه منظورت کدومه، از **the** استفاده کن.

اگه نمی‌دونه، با توجه به صدای اول کلمهٔ بعدی **a** یا **an** رو انتخاب کن.

## یه کتاب یا همون کتاب؟

فرض کن معلمت یه هدیهٔ کادوپیچ‌شده بهت می‌ده.

از روی شکل هدیه حدس می‌زنی کتاب باشه. هنوز کتاب خاصی توی ذهنت نیست.

> - EN: Is it a book?
> - FA: یه کتابه؟

حالا فرض کن دیروز با معلمت دربارهٔ یه کتاب حرف زدی و اون قول داده امروز همون کتاب رو برات بیاره. این دفعه هر دوتون می‌دونین منظور کدوم کتابه.

> - EN: Is it the book?
> - FA: همون کتابه؟
```

- Start with one Persian `#` title. State the rule in one or two short Persian paragraphs before the first example. Use `##` for each later section.
- Follow the [A1 tone and closing reminder guidance](grammar_progression.md#tone-and-closing-reminders-for-a1-grammar). LearnUp highlights a final `##` section containing only Persian paragraphs as a reminder. Reserve that layout for the optional recap. Keep any earlier examples in their original sections and refer back to them in the recap.
- Write explanations as ordinary paragraphs. Separate blocks with a blank line. Inside a paragraph, wrapped lines join with a space. Use `**bold**` for emphasis if helpful. No language tags are needed for Persian prose containing English words.
- One blockquote is one example card. Each line starts with `> - ` and a role. Write the translation immediately below its example. The exporter adds «…» around translations.
- LearnUp colors inline English terms and Persian meanings in «…». Put the Persian meaning in «…» when defining a term in the explanation. Omit those outer quotes on tagged translation lines. The importer adds them so the UI can keep single and shared translations inside their example cards.
- Leave a blank line between cards. Use a separate card for each speaker's turn. Keep related forms together when seeing the change helps the learner.

## Card types

**Examples with individual translations.** Repeat the `EN`, `FA` pair within one card. Pair by position, even when two translations happen to be identical.

```markdown
> - EN: I’m a teacher.
> - FA: من معلمم.
> - EN: I’m an English teacher.
> - FA: من معلم زبان انگلیسی‌ام.
```

**Two forms with one meaning.** For a full form and its contraction, put the full form first and use one `FA-BOTH` line. This keeps the shared translation intentional.

```markdown
> - EN: I am Sara.
> - EN: I’m Sara.
> - FA-BOTH: من سارام.
```

**An example with an explanation only.** Some existing higher-level lessons explain an example in Persian without translating it. Use `NOTE` for this case. For new lessons, supply the translation and put any extra explanation in a normal paragraph below the card.

```markdown
> - EN: I used to play football every weekend.
> - NOTE: این جمله نشان می‌دهد که این کار در گذشته عادت بوده اما اکنون دیگر انجام نمی‌شود.
```

## Mapping to LearnUp

The header is a small subset of YAML between two lines containing only `---`. Use one field per line. Text values are double-quoted strings with JSON escapes. Numeric values are integers. The five fields in the example are required. The optional `parentGrammarId` defaults to zero.

| Markdown input | Generated field or behavior |
| --- | --- |
| `version` | Select the v1 parser. Omit from the API payload. |
| Filename prefix | Set `levelId` from the first segment. A1, A2, B1, B2 and C1 map to 1–5. Existing `c1-c2-` files use 5. |
| `name` | Match `grammar_name` exactly in the level CSV. The CSV owns the conversation link, including blank assignments. |
| `order`, `minutes`, `description`, `parentGrammarId` | Map to `grammar.order`, `estimatedTimeMinutes`, `description` and `parentGrammarId`. Library order is independent of conversation number. |
| `#` and `##` | Emit Persian entries with `htmlTag` 1 and 2. The heading text becomes both `content` and the active section `title`. |
| Ordinary paragraph | Emit one Persian entry with `htmlTag` 0. |
| Card | Emit two consecutive entries with `htmlTag` 0. Join the English lines with a newline in one `en` entry. Then join the individually quoted translations in one `fa` entry. For `FA-BOTH`, emit one quoted line. For `NOTE`, emit a single unquoted Persian paragraph. |

Wrap the result in `{"grammar": …}`. Number all `lessons` entries consecutively from 1, repeat the active title on each entry, and use `voiceId: 0` for silent content. Remove emphasis markers and card labels from the plain text. Preserve spelling, punctuation, apostrophes and Persian half-spaces. Never infer a translation from the script, punctuation or bold styling of a line.

## Validation and review

- Report the file and line for a missing, duplicate or unknown field, a version other than 1, invalid metadata, an empty section, an empty role, or unsupported markup. Require positive library order and duration, nonnegative parent ID, a unique topic and library order within the level, and a matching CSV entry.
- Accept only `(EN FA)+`, `EN EN FA-BOTH`, or `EN NOTE` within a card. Each value occupies one physical line. Reject missing translations, mixed card types and extra lines. Check the full and short forms for equivalent meaning during review.
- Keep the [grammar progression checks](grammar_progression.md#review-the-grammar-file). Check the scope, naturalness and translation of each example. Preview the cards in LearnUp before publishing.
- Keep only one source per topic. Never put a generated JSON file next to its Markdown source. Import stops on duplicate names or library orders within a level.
- Before migrating another level, compare its generated payloads with the originals. Review multiple top-level headings, mismatched section titles and audio references separately. Keep the original source until the lesson can be represented safely.
