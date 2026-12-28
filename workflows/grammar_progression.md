# Grammar Progression Workflow

## Purpose

Every lesson may use only grammar inherited from lower levels or introduced in that lesson or an earlier lesson at the same level. This applies to all learner-facing text, including dialogue, titles, instructions, examples, and exercises.

`grammars/<level>/<level>_grammar_to_lessons.csv` is the source of truth for when a grammar point becomes available at that level. A grammar point with no `conversation_id` is **not available** in that level's lessons until the CSV assigns it an introduction lesson. A2 lessons may also use grammar already available by the end of A1. B1 lessons inherit the grammar available by the end of A1 and A2. B2 lessons inherit the grammar available by the end of A1, A2, and B1. C1 lessons inherit the grammar available by the end of A1, A2, B1, and B2.

A lesson after the latest mapped introduction is a review lesson unless the mapping is extended first. A higher lesson number does not unlock additional grammar by itself.

## Determine a Lesson's Grammar Scope

1. Get the level and lesson number from its path and filename. For example, `lessons/a1/14.txt` is A1 lesson 14 and `lessons/a2/02_the_lost_phone.txt` is A2 lesson 2.
2. Read the mapping for the lesson's level, such as `grammars/a1/a1_grammar_to_lessons.csv`, `grammars/a2/a2_grammar_to_lessons.csv`, `grammars/b1/b1_grammar_to_lessons.csv`, `grammars/b2/b2_grammar_to_lessons.csv`, or `grammars/c1/c1_grammar_to_lessons.csv`.
3. Include every row whose numeric `conversation_id` is less than or equal to the lesson number.
4. Treat the resulting grammar points as the lesson's permitted grammar inventory.
5. Do not use a grammar point whose introduction lesson is later than the lesson being written or edited. Rewrite the relevant wording so it uses only the permitted inventory.

Grammar that is not listed in the CSV is also out of scope unless its use is explicitly added to the mapping first.

## Writing a Grammar Lesson

Keep each course in its own folder under `grammars/`. Use the CSV's
`conversation_id` for the zero-padded number at both ends of the filename,
such as `02-articles-02.md`. Topics introduced in the same lesson share the
number and sort by topic. Use `zz-<topic>` for topics without an assigned
lesson so they appear last. The importer processes courses and lessons in
number order.

Use the compact LearnUp format for new and revised grammar lessons at every level. [Check the lesson's grammar scope](#determine-a-lessons-grammar-scope) and read the conversation that introduces the topic.

### Choose what to teach

1. **Give each topic its own file.** In A1, link at most one new grammar topic to each conversation. A1/5 introduces [Present simple](../grammars/a1/05-present-simple-05.md) and A1/6 introduces [Basic sentence order](../grammars/a1/06-basic-sentence-order-06.md). Keep the situation, such as meeting someone, as context for the examples.
2. **Start A1 lessons with a short rule in Persian, then show examples.** At higher levels, a useful example can also open the lesson. Reuse a line from the conversation when it illustrates the point. In [Articles](../grammars/a1/02-articles-02.md), comparing “Is it a book?” with “Is it the book?” shows how the listener’s knowledge changes the article.
3. **Cover the essential forms.** Give each use a short, descriptive Persian heading. Show what changes with the subject, word order, or meaning. Include important exceptions and short answers where relevant. For example, show all three subjects in the *he is / she is / it is* group. Cut repeated explanations, extra reviews, and examples that add no new information.
4. **Keep it brief.** Aim for 2–3 minutes at A1. Use simple Persian explanations, natural American English examples, and Persian translations that match the speaker and situation. Leave exercises, quizzes, and practice prompts out of grammar files.

### Tone and closing reminders for A1 grammar

Write the Persian explanation as if you’re helping one learner in a friendly conversation. Use everyday Iranian Persian, short sentences and familiar words. For example, «اگه می‌خوای بپرسی کجاست، از where استفاده کن» gives the learner a reason to use the word. Keep the same voice in the short description, headings, rules, examples and reminders. In translations, let the relationship guide the choice between «تو» and «شما». A guest can make a warm, polite request at a hotel.

Give each English example a situation when it helps explain the choice. Keep the form being taught visible. If the lesson compares full forms and contractions, keep both forms and give their shared meaning once.

End with a brief reminder only when it helps learners make a tricky choice or takes pressure off memorizing exceptions. Reuse a familiar example and give one specific takeaway. In [Past simple](../grammars/a1/20-past-simple-20.md), *made* and *didn’t make* give learners a manageable starting point for irregular verbs.

Skip the recap when the last example already makes the point. Avoid a repeated sign-off, a new rule or a promise that everything will be easy. These reminders belong in A1 grammar lessons only.

### Write A1 in Markdown

Use [the Markdown contract](grammar_markdown.md) for every A1 topic. Save one UTF-8 file in `grammars/a1/<lesson>-<topic>-<lesson>.md`. See the [A1 index](../grammars/a1/README.md) and [Present simple](../grammars/a1/05-present-simple-05.md). The importer builds the LearnUp payload in memory. Keep only the Markdown source for each A1 lesson.

Put a blank line between cards. Write each example and translation together. This single card from [Articles](../grammars/a1/02-articles-02.md) illustrates the format.

```markdown
> - EN: Is it a book?
> - FA: یه کتابه؟
```

### Build the JSON for A2 and higher

Save UTF-8 JSON in `grammars/<level>/<lesson>-<topic>-<lesson>.json`. The following rules also describe the generated payload for A1.

- In the top-level `grammar` object, match `name` to the CSV, set `levelId` and `order` for the grammar library, and write a short Persian `description`. Estimate `estimatedTimeMinutes` from the finished text. Use `parentGrammarId: 0` for a standalone topic. The CSV's `conversation_id` determines when the topic is introduced.
- In `grammar.lessons`, number `order` consecutively from 1 across the whole file. Each entry needs `title`, `htmlTag`, `content`, `order`, `language`, and `voiceId`. Use `voiceId: 0` for entries without audio.
- Use one Persian heading with `htmlTag: 1` at the start. Start each later section with `htmlTag: 2`. Set the heading's `content` and `title` to the same text and repeat that exact `title` on every entry in the section.
- Use `htmlTag: 0` for paragraphs. Set `language` to `fa` for headings, explanations, and translations, and `en` for example cards. Keep the content plain text. LearnUp handles styling and reading direction.

### Group examples into cards in JSON

| Content | How to write it |
| --- | --- |
| One example | Follow one English paragraph with its Persian translation in «…». A brief note can follow the translation. |
| Related forms or a useful contrast | Put the English sentences in one paragraph separated by `\n`. Follow it immediately with **one** Persian paragraph under the same title. Use one translation per line in the same sequence. LearnUp pairs the lines when the counts match. |
| Full form and contraction | Put both forms in one English paragraph, full form first. In `I am from France.\nI’m from France.` only the verb form changes. Give the shared Persian meaning once on one line. LearnUp highlights matching *am*, *is*, and *are* pairs automatically. |
| Dialogue or unrelated examples | Give each turn or independent example its own card and translation. Alternative replies to the same question can share a card, as in [Basic negatives and questions](../grammars/a1/10-basic-negatives-and-questions-10.md). |

### Review the grammar file

- Check the examples against the mapped lesson, the level vocabulary, and the conversation. Read each English line alongside its Persian translation.
- Run `python3 scripts/import_grammars.py grammars --check` to prepare all payloads locally without publishing. Check the section titles, entry order, and language tags. Check for blank lines or an explanation inserted between a grouped example and its translations.
- Check the cards in LearnUp when previewing or publishing. Verify the translation order, full and short forms, and separate dialogue turns on a narrow screen. When updating a published topic, preserve its existing lesson links and verify the saved content against the file.

## Current A1 Introduction Order

| Introduced in lesson | Grammar available from that lesson onward |
| --- | --- |
| 1 | To be (am, is, are) |
| 2 | Articles |
| 3 | Basic adjectives |
| 4 | Singular and plural nouns |
| 5 | Present simple |
| 6 | Basic sentence order |
| 7 | Prepositions of place and time |
| 8 | [شکل‌های کوتاه در گفت‌وگو](../grammars/a1/08-contractions-08.md) (contractions) |
| 9 | Want to and need to |
| 10 | Basic negatives and questions |
| 11 | Let me and let's |
| 12 | There is / There are |
| 13 | [Very, really and too](../grammars/a1/13-very-really-and-too-13.md) |
| 14 | Adverbs of frequency |
| 15 | Object pronouns |
| 16 | Question words (wh-) |
| 17 | Countable and uncountable nouns |
| 18 | Should for advice |
| 19 | Basic conjunctions |
| 20 | Past simple |
| 21 | Past simple of be |
| 22 | Possessive adjectives |
| 23 | Demonstratives |
| 24 | Future will |
| 25 | Possessive 's |
| 26 | Can / cannot |
| 28 | Present continuous |
| 29 | Imperatives |
| 30 | Some and any |
| 32 | I'd like |
| 35 | Basic comparisons |
| 37 | Could and couldn't |
| 38 | How much, how many, and a lot of |
| 43 | Going to for plans |
| 44 | Like, love, and hate + -ing |

*Have got* is optional and has no assigned lesson.

### A1 topics introduced in stages

A topic in the map includes the uses taught in its grammar file. When two topics overlap, the earlier lesson covers only the forms it explains.

| First lesson and topic | Available from that lesson | Later development |
| --- | --- | --- |
| 1 · To be | Full and short forms of *be* in conversation, positive short answers with the full verb, *my/your* before a noun, *What’s your name?*, *Where are you from?* and *And you?* | 8 teaches how to form contractions, 16 builds new questions and 22 covers the other possessive adjectives. |
| 3 · Basic adjectives | Adjectives before a noun and after *be* | 13 introduces degree and 35 introduces comparisons. |
| 4 · Singular and plural nouns | Counting with *one adult and two kids* and asking for tickets with *Three tickets, please.* | 19 covers joining actions and clauses. |
| 5 · Present simple | *Do you …?*, *one* for an item of the same kind and *it* for an identified object | 10 contrasts *do/does* and 15 covers the full object pronoun set. |
| 6 · Basic sentence order | Subject and verb, with the object after the verb in *I love tennis* and *I need a partner* | 15 covers object pronouns. |
| 7 · Prepositions of place and time | *What time is it?* and location with *Where is …?* | 16 compares questions with *be* and ordinary verbs. |
| 8 · Contractions | *’m*, *’s*, *’re*, *aren’t*, and replies to *Aren’t you cold?* and *You’re not cold?*. *You’re the best!* expresses thanks. | 10 expands negatives and questions. |
| 11 · Let me and let's | *Let me make dinner*, *Let’s go* | 29 contrasts a joint suggestion with a command. |
| 13 · [Very, really and too](../grammars/a1/13-very-really-and-too-13.md) | *very* and *really* before adjectives, *really like* and *really want*, and *too* for excess. Earlier *too* in “Nice to meet you too” means “also.” | A2 covers *too … to* and *enough*. |
| 17 · Countable and uncountable nouns | *a lot of water*, *How much is …?* for prices | 38 compares prices, amounts and numbers, including *a lot of* with plurals. |
| 18 · Should for advice | *You should stay home and rest* and a short answer to *Why …?* with *Because …* | 19 teaches how to use *and*, *or*, *but* and *because* to connect ideas. |
| 24 · Future will | Decisions, offers, predictions, requests with *Will you …?* and promises with *won’t*. *Ask Dad* appears as a short quote. | 29 teaches imperatives and 43 introduces *going to* for plans. |
| 32 · I'd like | Polite requests with *I’d like* followed by a noun or *to* and a verb, plus offers with *Would you like …?* and short replies | Other uses of *would* remain outside A1. |
| 43 · Going to for plans | Personal plans | A2 adds predictions based on evidence. |

## Current A2 Introduction Order

| Introduced in lesson | Grammar available from that lesson onward |
| --- | --- |
| 1 | Present continuous |
| 2 | Past simple |
| 3 | Used to |
| 4 | Future with will |
| 5 | Going to |
| 6 | Object pronouns |
| 7 | Possessive pronouns |
| 8 | Reflexive pronouns |
| 9 | Countable and uncountable nouns |
| 10 | Some, any, much, many, a lot of |
| 11 | Some, any and no compounds |
| 12 | Comparatives and superlatives |
| 13 | -ed and -ing adjectives |
| 14 | Adjective order |
| 15 | So, such, too, enough |
| 16 | Prepositions of movement |
| 17 | Basic modal verbs |
| 18 | Must, have to and should |
| 19 | Tag questions |
| 20 | First conditional basics |

All current A2 grammar rows now have an introduction lesson. Any additional grammar must be mapped before it becomes available in lessons.

## Current B1 Introduction Order

| Introduced in lesson | Grammar available from that lesson onward |
| --- | --- |
| 1 | Past continuous |
| 2 | Present perfect |
| 3 | Present perfect vs past simple |
| 4 | Future time clauses |
| 5 | Zero and first conditional |
| 6 | Adverbs and comparative adverbs |
| 7 | Gerunds and infinitives |
| 8 | Verb patterns |
| 9 | Phrasal verbs |
| 10 | Dependent prepositions |
| 11 | Defining relative clauses |
| 12 | Basic passive voice |
| 13 | Reported speech basics |
| 14 | Indirect questions |
| 15 | Modals for possibility and advice |
| 16 | Linkers for speaking and writing |

This order follows the `order` values in the B1 grammar JSON files. All current B1 grammar rows now have an introduction lesson. Conversations 17 onward review the available grammar unless additional topics are mapped first.

Basic forms of these constructions already introduced at A1 or A2 remain available through inheritance; their additional B1 uses need a mapped introduction.

## Current B2 Introduction Order

| Introduced in lesson | Grammar available from that lesson onward |
| --- | --- |
| 1 | Past perfect |
| 2 | Present perfect continuous |
| 3 | Future continuous and future perfect |
| 4 | Second conditional |
| 5 | Third conditional |
| 6 | Passive across tenses |
| 7 | Non-defining relative clauses |
| 8 | Reported speech in full |
| 9 | Modal perfects |
| 10 | Wish, if only, and causatives |

This order follows the `order` values in the B2 grammar JSON files. All current B2 grammar rows now have an introduction lesson. Conversations 11 onward review the available grammar unless additional topics are mapped first.

Basic forms of these constructions already introduced at A1, A2, or B1 remain available through inheritance; their additional B2 uses need a mapped introduction.

## Current C1 Introduction Order

| Introduced in lesson | Grammar available from that lesson onward |
| --- | --- |
| 1 | Word formation |

Lesson 1 illustrates word formation with the prefix `mis-` in `misleading` and the suffix `-ly` in `frankly`. The remaining C1 topics have no introduction lesson assigned in `grammars/c1/c1_grammar_to_lessons.csv`.

Basic forms of these constructions already introduced at A1, A2, B1, or B2 remain available through inheritance; their additional C1 uses need a mapped introduction.

## Authoring and Review Checklist

For grammar files, follow [Writing a Grammar Lesson](#writing-a-grammar-lesson). For conversations, use this checklist together with [Natural Dialogue](dialog.md#natural-dialogue-workflow) and [Vocabulary Tracking](vocab_tracking.md). A1 conversations have no minimum number of new words. A2–C2 conversations must each introduce at least 10 new lemmas. Grammar compliance alone does not establish that an exchange sounds natural.

Before finalizing a lesson:

1. Calculate its permitted grammar inventory from the CSV.
2. Identify every grammar construction in the learner-facing text, including short answers and question forms.
3. Confirm that each construction belongs to the inventory for that lesson.
4. Check that the lesson's new grammar, if any, is the grammar mapped to that lesson number; do not introduce an unmapped or future point incidentally.
5. Replace or remove every future, unmapped, or unassigned grammar construction.
6. Recheck the complete lesson after revisions, since a rewrite can introduce a different out-of-scope construction.
7. Review the exchange for natural wording, connected replies, and plausible actions. If a grammar repair sounds stiff, rephrase the thought within the permitted inventory and recheck both grammar and vocabulary.

## Maintaining the Mapping

When introducing a new grammar point, first add or update its row in the appropriate level mapping with the intended `conversation_id`. Then review that lesson and all earlier lessons at that level against the updated order. Keep grammar names consistent with the corresponding files in `grammars/` so the curriculum can be audited easily.

## Quick Scope Check

Run this from the repository root to see the grammar permitted for a lesson. Change `$lessonNumber` as needed.

```powershell
$lessonNumber = 9
$level = 'a2'

Import-Csv "grammars/${level}/${level}_grammar_to_lessons.csv" |
    Where-Object {
        $_.conversation_id -match '^\d+(\.\d+)?$' -and
        [decimal] $_.conversation_id -le $lessonNumber
    } |
    Sort-Object { [decimal] $_.conversation_id } |
    Select-Object conversation_id, grammar_name
```

This command establishes the permitted scope; the author or reviewer must still inspect the lesson text to confirm that it contains no other grammar.
