# A1 grammar lessons to improve

The [A1 grammar map](a1_grammar_to_lessons.csv) now assigns **29 core grammar lessons across 40 conversations**. All [12 additions](missing_grammar.md) are in place. The checkboxes below track revisions to the original files. *Have got* stays optional and unassigned.

## Remaining work

1. Review [early uses of grammar](#when-to-teach-and-test-a-form) in conversations and tests.
2. Finish the [foundational revisions](#fix-foundational-gaps), then work through the remaining files below.
3. [Review A2](missing_grammar.md#review-a2-after-the-a1-revisions) and replace repeated explanations with new uses of familiar forms.

## A1 sequence

The CSV determines when learners can use each form. Conversations omitted from the table review earlier grammar.

| Conversation | Original topics | Added topics |
| --- | --- | --- |
| 1 | To be, Contractions | — |
| 2 | Articles, Singular and plural nouns | Basic adjectives |
| 3 | Basic sentence order, Present simple | — |
| 4 | Prepositions of place and time | Want to and need to |
| 5 | Basic negatives and questions | — |
| 6 | There is / There are | — |
| 7 | Adverbs of frequency | Object pronouns |
| 8 | Question words (wh-) | — |
| 9 | — | Countable and uncountable nouns |
| 10 | Should for advice | Basic conjunctions |
| 11 | Past simple (ordinary verbs) | — |
| 12 | — | Past simple of *be* |
| 13 | Possessive adjectives | — |
| 14 | Demonstratives | Future will |
| 15 | Possessive 's | — |
| 16 | — | Can / cannot |
| 18 | — | Present continuous |
| 19 | Imperatives | — |
| 20 | — | Some and any |
| 28 | — | How much, how many, and a lot of |
| 34 | — | Like, love, and hate + -ing |

## When to teach and test a form

| Stage | What learners do | Example |
| --- | --- | --- |
| Exposure | Understand a familiar line from context. | In [A1/1](../lessons/a1/1.txt), recognize “Where are you from?” during an introduction. |
| Formal teaching | Learn how to build the pattern and when to use it. | In [A1/8](../lessons/a1/8.txt), compare *Where are you from?* with *When do you need it?* |
| Mastery | Choose the form in a test and use it independently in a later conversation. | Ask about a plant’s origin in [A1/9](../lessons/a1/9.txt) or when someone last saw a phone in [A1/16](../lessons/a1/16.txt). |

The [conversation guide](../workflows/final_fix.md#3-revise-the-english) allows a clear line ahead of formal teaching. The [grammar workflow](../workflows/grammar_progression.md#determine-a-lessons-grammar-scope) requires mapped coverage even in dialogue. Align the guides before allowing early exposure. Until then, resolve gaps by mapping the form earlier or rephrasing the line.

Under the proposal, learners may hear a familiar question early. Only formally taught forms should be required in answers. For example, the [A1/1 test](../tests/a1/1.json) asks for *are* in *Where ___ you from?* Wait until A1/8 to ask learners to choose the question word themselves.

The current dialogues still have early uses to review. For example, [A1/3](../lessons/a1/3.txt) uses *it* as an object before A1/7, [A1/9](../lessons/a1/9.txt) uses *a lot of water* before A1/28, and [A1/17](../lessons/a1/17.txt) uses *some hot tea* before A1/20.

## Fix foundational gaps

Follow the [grammar writing guide](../workflows/grammar_progression.md#writing-a-grammar-lesson) for every revision. Aim for 2–3 minutes per file. Start with a familiar situation, change one part of the example at a time, and pair each English example with a natural Persian translation. Put exercises in the [lesson tests](../tests/README.md).

- [ ] **[To be](a1-verb-be.json) · [A1/1](../lessons/a1/1.txt)**\
  Teach subject pronouns here. Replace *Sam* with *he* and *Mia* with *she*, then group all seven pronouns by *am/is/are*. Compare «اهل فرانسه‌ام» with *I’m from France* to show why English needs a subject. Use *It’s cold* for weather and revisit *it* for time in A1/4.
- [x] **[Singular and plural nouns](a1-singular-and-plural-nouns.json) · Moved from [A1/17](../lessons/a1/17.txt) to [A1/2](../lessons/a1/2.txt)**\
  Use the same book as the articles and adjectives lessons. Start with *a book / two books*, then compare *The book is good* and *The books are good*. Review *a key / two keys* in A1/17. Revisit *boxes*, *babies / boys*, and *children* in later reviews.
- [x] **[Basic sentence order](a1-basic-sentence-order.json) · Moved from [A1/9](../lessons/a1/9.txt) to [A1/3](../lessons/a1/3.txt)**\
  Compare *I need a pen* with «من یه خودکار لازم دارم» to show where the verb goes. Build *Sara has a pencil* in the same order. In A1/9, revisit the pattern with *I water the plant* and add *once a week*. Teach adjective placement in Basic adjectives.
- [ ] **[Present simple](a1-present-simple.json) · [A1/3](../lessons/a1/3.txt)**\
  Teach *have/has* here with *I have a pencil / Sara has a pencil*. Explain how *do* starts *Do you have a pen?* and how to answer *Yes, I do / No, I don’t*. Include this specific pattern in the scope of A1/3 before the [test](../tests/a1/3.json) asks learners to choose *Do*. Teach the full *do/does* contrast in A1/5. Save longer spelling lists, including *goes* and *does*, for review.
- [ ] **[Basic negatives and questions](a1-basic-negatives-and-questions.json) · [A1/5](../lessons/a1/5.txt)**\
  Teach the choice between *be* and ordinary verbs here. Show *The book is here → Is the book here?* beside *Maya has the book → Does Maya have the book?* Give the negative and short answers for each. Explain why *does* takes the third-person ending and *have* stays in its base form.
- [ ] **[There is / There are](a1-there-is-there-are.json) · [A1/6](../lessons/a1/6.txt)**\
  Use the two cafés from the conversation. Compare *There’s a cafe near here* with *There are two cafes near here*. Pair each question with both matching answers, including *Yes, there is / No, there isn’t* and *Yes, there are / No, there aren’t*. Contrast introducing a café with describing it in *It’s open*. Save *any* for A1/20.
- [x] **[Past simple](a1-past-simple.json) · [A1/11](../lessons/a1/11.txt)**\
  Keep this file for ordinary verbs. Compare *We missed the bus*, *We didn’t miss the bus*, and *Did we miss the bus?* Include *Yes, we did / No, we didn’t* and show why *miss* returns after *did*. Pair *leave → left* and *make → made* with the conversation. After the separate [A1/12 lesson on *was/were*](a1-past-simple-be.json), revisit both patterns in [A1/13](../lessons/a1/13.txt) with “Did you see my umbrella?” and “Where was it?”
- [ ] **[Possessive adjectives](a1-possessive-adjectives.json) · [A1/13](../lessons/a1/13.txt)**\
  Check early uses of *my* and *your* against the exposure rule above. Use the bag and umbrella to compare *my/your* as speakers change. Show how Persian «کیفش» can mean *his bag* or *her bag*. Build on A1/7 by contrasting *call her* with *her bag*. Include *its / it’s*.

## Rework the longer or incomplete lessons

- [ ] **[Adverbs of frequency](a1-adverbs-of-frequency.json) · [A1/7](../lessons/a1/7.txt)**\
  Use Maya’s routine to compare *She usually gets up early* and *She’s usually late*. Put *always, usually, often, sometimes,* and *never* in order. Explain why *never* already makes the meaning negative. Revisit frequency with *How often?* and *once a week* after question words.
- [ ] **[Question words (wh-)](a1-question-words.json) · [A1/8](../lessons/a1/8.txt)**\
  Use the cake order to pair *What kind?*, *When do you need it?*, and *How long does it take?* with meaningful answers. Replace the abstract formula with two examples showing *be* and *do/does*. Add *what time* and revisit *which, whose, how old,* and *how often* in suitable later contexts.
- [ ] **[Should for advice](a1-should-for-advice.json) · [A1/10](../lessons/a1/10.txt)**\
  Use “Should I go to school today?” and “You should stay home and rest.” Add *You shouldn’t go to school today* and both short answers. Show that *should* takes the base verb with every subject. Translate each example.
- [ ] **[Demonstratives](a1-demonstratives.json) · [A1/14](../lessons/a1/14.txt)**\
  Keep the box from the dialogue and vary only distance and number. Group *this box / that box* and *these boxes / those boxes*. Show *Is this box for you?* beside *Is this for you?* Include a plural question with *are*.
- [ ] **[Possessive 's](a1-possessive-s.json) · [A1/15](../lessons/a1/15.txt)**\
  Compare *Mia’s house* with *Mia’s at home*. Show how replacing *’s* with *is* helps identify the contraction. Establish singular ownership first. Cover *the students’ room* and *the children’s toys* once learners know the plural forms.
- [ ] **[Imperatives](a1-imperatives.json) · [A1/19](../lessons/a1/19.txt)**\
  Use “Please take this bill to table two” and “Bring them to the kitchen.” Show how *please* changes the tone and *don’t* makes a negative command, including *Don’t be late*. Contrast an instruction with an invitation that includes the speaker, such as *Let’s go home*.

## Refine the compact lessons

- [ ] **[Contractions](a1-contractions.json) · [A1/1](../lessons/a1/1.txt)**\
  Put «من اهل فرانسه‌ام.» directly after the opening *I am / I’m* pair. Give “Are you from France?” its own translation before the replies. Preserve the contrast between *Yes, I am* and *No, I’m not*. Leave *isn’t* and *aren’t* in A1/5.
- [ ] **[Articles](a1-articles.json) · [A1/2](../lessons/a1/2.txt)**\
  Keep the teacher dialogue. Isolate the article change with *a book / the book*. Pair *an hour* with *a university* if the vocabulary fits. Leave adjective placement and plural endings to their companion lessons. Keep the full explanation of *water / the water* in the [A1/9 countability lesson](a1-countable-and-uncountable-nouns.json).
- [ ] **[Prepositions of place and time](a1-prepositions-of-place-and-time.json) · [A1/4](../lessons/a1/4.txt)**\
  Compare *at nine*, *on Monday*, and *in the morning* using one routine. Keep the spatial examples simple. Introduce *near / next to* with the cafés in A1/6, *under* with the umbrella in A1/13, and *from … to / until* with schedules.

## Keep unassigned

- [ ] **[Have got](a1-have-got.json) · No conversation assigned**\
  Keep this out of the core A1 sequence while the map is blank. If retained as optional material, shorten it to a comparison of *I have a pen* and *I’ve got a pen*. Keep *Do you have a pen?* as the main American English question.
