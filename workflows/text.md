# C2 Standalone Texts

Write one self-contained piece of prose in American English. Aim for **200–300 words** in the body and **10–15 distinct new C2 lemmas**. The minimum is **10**. Give readers a reason to keep reading even if they never see the vocabulary list.

## Lesson format

Save active lessons as numbered plain-text files such as `lessons/c2/01_the_coffee_boom.txt`. Start a draft filename with `_` to exclude it from tracking.

```text
[Title]

[Opening paragraph]

[One or more paragraphs developing the subject]

[Closing paragraph]

Vocabulary: [lemma], [lemma], ...
```

Separate paragraphs with blank lines. Omit speaker labels, alternating turns, and vocabulary highlighting. Exclude the title and the `Vocabulary:` line from the word count and vocabulary credits.

## Plan and write

1. **Choose a subject and an angle.** Check earlier lessons for similar treatments. Narrow a broad topic to a question a short piece can answer. For example, “Why did some growers miss out when coffee prices soared?”
2. **Choose a writer, audience, and purpose.** Vary genres across lessons. Let the purpose determine the tone, degree of formality, and structure.

   | Genre | What the writer might do |
   | --- | --- |
   | Economic news analysis | Trace how a price increase affected growers, merchants, and consumers differently. |
   | Policy brief | Explain a sanction, its intended effect, and a possible unintended consequence. |
   | Historical account or biography | Reconstruct a decision using what was known at the time. |
   | Scientific report | Explain a finding and what the evidence leaves unresolved. |
   | Formal letter or ruling | Apply a rule to a disputed case and explain the decision. |
   | Editorial or essay | Address the strongest objection to the writer's position. |
   | Memoir or literary nonfiction | Let a concrete detail change how the reader understands an earlier event. |

3. **Select vocabulary that fits.** Follow [Vocabulary Tracking](vocab_tracking.md), treating the prose body as the dialogue for counting purposes. For a new lesson, look for candidates in the C2 missing tracker or in `vocabs/c2.csv` if this is the first lesson. Check earlier active C2 texts in numeric order. A word used in an earlier lesson's body is already taught even if its vocabulary line omitted it. A1–C1 words and familiar C2 words remain available throughout.
4. **Develop one idea.** Establish the situation early. Give each paragraph a job, such as explaining a cause, introducing an exception, or weighing evidence. End with the consequence, decision, or insight the piece has earned.
5. **Make the difficulty meaningful.** Use precise distinctions, implied motives, and qualified claims. Vary sentence length and use advanced grammar where it clarifies relationships. Follow [Grammar Progression](grammar_progression.md) for the title and body. Until a C2 mapping exists, use grammar already introduced through C1. Map new constructions before introducing them.
6. **Check the facts.** Verify real events, dates, figures, and quotations against reliable sources. Anchor changing claims to a date and distinguish findings from predictions. Identify fictional reports or documents as fictional when readers could mistake them for real ones.

## Review the prose

**T1. Coherence and credibility.** Read the body without the title or vocabulary list. Can a reader follow the central idea, explain how the paragraphs connect, and see why the ending follows? Check the timeline, figures, and logic. In the coffee example, show when growers agreed to sell and when prices rose. The order of those events explains why growers missed the increase.

**T2. Register and vocabulary.** Would this writer use these words for this audience? Check each target's meaning, typical word combinations, and context. For example, “The advance gave growers a financial buffer until harvest” shows what the money did. If a target feels forced, develop a relevant detail or choose another unused lemma. Keep at least 10.

Give **Pass** or **Needs revision** for each test, with a brief reason. For each issue, quote the wording, identify the paragraph, and suggest the smallest effective edit.

## Before approving a lesson

- Recheck first uses in the final body. Count inflections once (`soared` → `soar`). List every newly introduced canonical C2 lemma on the `Vocabulary:` line, including any beyond the target range. If an edit changes where a word first appears, recheck affected later lessons and their minimum counts.
- Apply the existing [tracker rules](vocab_tracking.md#tracker-rules). For the first C2 lesson, initialize any absent trackers with the `lemma` header, starting with all of `vocabs/c2.csv` in missing and none in used. Move first uses to `lessons/c2_used_vocabs.csv` in alphabetical order. Keep `lessons/c2_missing_vocabs.csv` in canonical order. Return a word to missing only when no active C2 body uses it. [Validate](vocab_tracking.md#validation) that every C2 lemma occurs in exactly one tracker.
- Check the body with the command below. Review unlisted words and inflections manually, update `lessons/need_attention.csv` as needed, and check the title separately. Repeat the grammar and prose reviews after revisions.

### Check a prose lesson

The current [level checker](../scripts/level_check.py) reads only lines labeled `A:` or `B:`. Running it directly on prose silently skips the body. From the repository root in zsh or Bash, set the lesson path below. The command adds temporary labels only to the input stream.

```sh
lesson=lessons/c2/01_the_coffee_boom.txt
awk 'NR == 1 {next} /^Vocabulary:/ {exit} NF {print "A: " $0}' "$lesson" |
  python3 scripts/level_check.py /dev/stdin a1,a2,b1,b2,c1,c2
```
