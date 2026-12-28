# Dialogue

## Natural Dialogue Workflow

1. **Choose a scene.** Give the speakers an everyday reason to talk. Follow [Characters and voices](characters.md) to assign A and B, including unnamed roles. Check lessons at this level and below for the same problem and resolution. Reserve specialized scenarios for explicit requests.
2. **Choose the language.** Check the [grammar scope rules](grammar.md#determine-a-lessons-grammar-scope) for permitted constructions. Choose words that fit the scene using [Vocabulary Tracking](vocab_tracking.md). A1 has no minimum. For A2–C2, select **at least 10 distinct, unused lemmas** from the level’s CSV. Check the actual dialogue of earlier active lessons for prior use, including words omitted from their `Vocabulary:` lines.
3. **Set the scene in the first one or two turns.** A request, observation, or plan should make the current setting, activity, and reason for speaking clear without the title. Familiar, permitted words are enough for the opening.
4. **Follow the speakers’ needs.** Give each reply a reason and end when the speakers have a next step or a reason to stop. If a target word feels forced, leave it out or choose a word that fits.

## T1: Natural and Believable Dialogue Test

Read the whole exchange without the title or vocabulary list. Can you follow what happens and why each person responds as they do?

- Track what each speaker knows, observes, wants, and has already done. If a neighbour has just knocked to complain about music, “Just knock next time” leaves the immediate complaint unanswered.
- Check that questions seek information the listener can supply and reassurance addresses the concern just raised. An indirect answer, topic change, or misunderstanding can work when the exchange explains it.
- Check timing, prices, arrangements, and the ending against earlier turns. A delivery estimate stays an estimate unless someone has a reason to guarantee it.

Give **Pass** or **Needs revision** for plausibility.

## T2: Dialogue Stiffness and Forced Vocabulary Test

Would this speaker say it this way to this listener, given the last turn? Check the sense of each target word, the words it combines with, and the formality the situation calls for. Read adjacent turns aloud to catch repeated explanations, unnecessary emphasis, or several targets crowded into one sentence.

At a bus stop, “It says the journey will take forty minutes” fits a passenger reading a notice. “The journey duration” sounds like a timetable heading. In a council meeting, “We drafted an amendment” can be exactly what a colleague needs to hear. A simpler synonym alone is insufficient reason to flag a line.

Give one wording verdict per conversation.

| Verdict | Use when |
| --- | --- |
| **Pass** | The wording fits the speakers and task. |
| **Needs revision — local wording** | A specific mismatch can be fixed in place. Several independent fixes can qualify. |
| **Needs revision — recurring pattern** | The same mismatch recurs. Quote at least two turns and explain what the listener needed in each. |

## Reporting either test

For a pass, give a brief reason. For each issue, identify the conversation and line, quote the wording, explain the mismatch in context, and suggest the smallest effective edit. For T2, name any target word involved and label the finding **Clear concern** or **Borderline / optional**. Style preferences alone do not warrant revision. Preserve facts, certainty, timing, and tone, and state any assumption the edit requires.

When calibrating multiple reviewers, independently assess the same sample, including a formal exchange that passes. Compare reasons and verdicts and keep agreed examples.

## Before approving an edited lesson

- Count new canonical lemmas in the dialogue. The minimum of 10 applies only to A2–C2. Count inflections and B1 aliases in `vocabs/b1_word_forms.json` under their lemma (`annoy` and `annoyed` earn one credit). Check that each word’s intended sense fits the level.
- Update `Vocabulary:` and the used/missing trackers. Return a removed lemma to missing only if no active lesson still uses it.
- Run `scripts/level_check.py` for each edited lesson. Inspect flagged words and inflections, check the title separately, and verify grammar manually against the progression.
- Reread the complete exchange after all edits. Approve only when T1, T2, vocabulary, and grammar checks all pass.
