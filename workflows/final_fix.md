# Revising A1 conversations

Use this guide to review an existing English conversation and turn it into a short bilingual lesson. [A1/3](../lessons/a1/3.txt) is a complete example. [A1/4](../lessons/a1/4.txt) shows how to introduce a useful question as one expression.

## Start in a new chat

> Follow `workflows/a1_conversations.md` and update the next A1 conversation. Work on one lesson, including the Persian summary, translation, both vocabulary lists, and first-use checks. Show me the revised dialogue.

For a specific lesson, replace “the next A1 conversation” with its ID, such as **A1/6**. For feedback only, ask “Review A1/6 and suggest improvements without editing.”

## 1. Find the lesson and read the latest version

- Work in `lessons/a1/`. Read the leading digits as an integer, so `6.txt` and `06_a_cafe_near_here.txt` both mean A1/6. Ignore drafts starting with `_`. Sort numerically. Check for duplicate IDs before renaming.
- For “next,” find the lowest numbered conversation that still needs conversion. Check its contents as well as its filename. A vocabulary edit in a later lesson does not mean the whole lesson is complete.
- Read the current file, the preceding lesson if there is one, and relevant appearances of the same characters. Preserve the user’s latest edits. For a review, give an opinion and a concrete alternative. For an update, apply the requested version and revise the summary, translation, and vocabulary to match.

## 2. Keep the characters consistent

| Character | Persian | Established background |
| --- | --- | --- |
| Sam | سَم | A student from France |
| Sara | سارا | Sam’s friend and classmate |
| Alex Lee | الکس لی | A writer |
| Mia | میا | The new English teacher |

Reuse these characters when the role fits. Keep a supporting character when the scene needs one. Maya (مایا) helps look for the book in A1/5. Keep her distinct from Mia. Avoid introducing a similar spelling such as Mya by accident. Leave unnamed speakers unnamed unless the scene needs an introduction.

## 3. Revise the English

1. Identify the situation, what each person knows, and what changes by the end. Keep the original purpose. Give the speakers a reason to talk in the opening turns and a natural place to stop.
2. Look up the lesson number in the [A1 grammar map](../grammars/a1_grammar_to_lessons.csv). Follow [Grammar Progression](grammar_progression.md) for the structures learners should produce. Give the current grammar point a natural use, such as *at home* and *at nine* for place and time.
3. Keep the dialogue easy to say aloud. Use everyday American English, short turns, and natural contractions such as “I’m,” “it’s,” and “you’re.” Keep full forms where speech requires them, as in “Yes, I am.”
4. A slightly advanced expression is fine when the situation makes its meaning clear and learners can use it as a whole. “Let me help you” works early. “Let me help you find it” adds a third verb. Simplify language that needs several new explanations. An early expression does not move the formal grammar lesson forward.
5. Read the exchange aloud without the title or summary. Keep useful repetition and vary mechanical exchanges. In A1/5, “Is it on the table?” followed by “Maybe it’s in your bag” gives Maya two different ways to help. Apply the plausibility and wording checks in [Dialogue](dialog.md).

## 4. Write the Persian

Write one short, casual sentence under the English title. Set up the situation without giving away the ending when possible. Check who needs help, who offers it, and whose belongings are involved. Use spoken Iranian Persian. A1/4 sets up the misunderstanding in one line.

> سَم هنوز خونه‌ست و فکر می‌کنه کلاسش ساعت ده شروع می‌شه.

Translate the complete exchange in a second block. Match every English turn to one Persian line with the same speaker label. Preserve the meaning, names, timing, and relationship. “Maybe it’s in your bag” becomes «شاید توی کیفت باشه.» Between classmates, “Here you go” can be «بیا». Add a polite alternative in parentheses only when it helps, as in A1/3 below.

## 5. Build the two vocabulary lists

| List | What belongs here |
| --- | --- |
| `Vocabulary:` | Alphabetized A1 dictionary forms first used in this lesson’s English dialogue, including eligible function words. |
| `Core Vocabs:` | A short selection of words and reusable expressions to teach directly, in a useful learning order. |

- Follow [Vocabulary Tracking](vocab_tracking.md). Check earlier **English turns** in both filename formats against [the A1 list](../vocabs/a1.csv). Exclude titles, summaries, Persian lines, speaker labels, names, and both vocabulary lists. Normalize forms such as *books → book*, *starts → start*, and *don’t → do + not*. Count each eligible lemma once.
- The course target is at least 10 new lemmas. Choose words that fit the scene. If a user-approved version falls short, preserve it and report the actual count. Never pad the dialogue or count an absent word.
- When a first use moves, adjust the affected `Vocabulary:` lines. Introducing *maybe* in A1/5 moved its credit from A1/23. When removing a word, find its next actual use and assign credit there. Leave other conversations and their core lists intact. Check the counts of affected lessons and flag shortfalls.
- Update the [used](../lessons/a1_used_vocabs.csv) and [missing](../lessons/a1_missing_vocabs.csv) trackers only when coverage across the whole level changes. Moving a first use between lessons leaves both trackers unchanged.

### Choose core words, expressions, and opposites

1. Choose words learners can use on their own and expressions they can reuse as a whole. Keep both in `Core Vocabs:`. A word can be worth teaching separately even when it appears in an expression, as with *late* and *I’m late*.
2. Look for a common A1 opposite that makes the meaning clearer. Check the sense in the scene. A class can *start* and *finish*. A machine can *start* and *stop*. For arriving at class, teach *early* and *late* together.
3. Include a natural conversational pair when it helps learners respond, such as *thank you* and *you’re welcome*. These are complementary expressions. For words like *pencil* or *sofa*, skip the search for an opposite.
4. Put the two items next to each other, separated by a comma. If one partner is absent from the dialogue, add it only to `Core Vocabs:`. Its first actual use in English dialogue still determines its `Vocabulary:` entry and tracker status.
5. Keep the list selective. There is no quota for core items or pairs and no separate expressions section.

In A1/4, *early* and *finish* appear only in the core list.

> Core Vocabs: at home, time, what time is it?, start, finish, early, late, I’m late, call, good idea

## 6. Save and verify

Save as UTF-8 in `lessons/a1/<number>.txt`, such as `6.txt`. Rename the original in place. Keep the title on the first line. Follow the spacing in A1/3, with no extra section headings or blank line between the vocabulary lists.

```text
A Pen for Class

یکی از هم‌کلاسی‌های سارا ازش یه خودکار می‌خواد.

A: Sara, I need a pen for class. Do you have one?
B: Sorry, I don’t. I have a pencil.
A: Do you need it?
B: No. Here you go.
A: Thank you!
B: You’re welcome.

A: سارا، برای کلاس یه خودکار لازم دارم. تو داری؟
B: ببخشید، ندارم. یه مداد دارم.
A: خودت لازمش داری؟
B: نه، بیا. (بفرمایید)
A: ممنون!
B: خواهش می‌کنم.

Vocabulary: class, do, for, go, have, here, it, need, not, pen, pencil, sorry, welcome
Core Vocabs: pen, pencil, class, have, need, sorry, here you go, thank you, you’re welcome
```

Use as many turns as the scene needs. Run the level check from the project root on each edited lesson with its actual filename. This example assumes A1/6 has been converted.

```sh
python3 scripts/level_check.py lessons/a1/6.txt a1
```

- Inspect above-level and unlisted words. The checker can split contractions. Review the title, grammar, first uses, and Persian separately.
- Check added core partners manually for level and meaning. The level checker reads dialogue only. Verify that a core-only change leaves `Vocabulary:` and both trackers untouched.
- Verify that the two dialogues have the same number and order of speakers. Check the summary against the final scene and reread the conversation after any vocabulary changes.
- Confirm one active file per lesson ID. Verify every A1 lemma occurs in exactly one tracker, with the used list alphabetized and the missing list in source order. Review the changes for unintended edits.
- In the reply, link the lesson and show the revised conversation, core items, and new-word count. Mention any other files changed and unresolved checks. Leave the next lesson for the next request.
