# A1 grammar lesson revisions

The [A1 map](a1_grammar_to_lessons.csv) assigns 34 topics across 40 conversations. *Have got* stays optional. Each explanation takes an estimated 2–3 minutes. [Lesson tests](../tests/a1) cover all 40 conversations.

## A1 sequence

The CSV determines when learners can use each form. Conversations omitted from the table review earlier grammar.

| Conversation | Original topics | Added topics |
| --- | --- | --- |
| 1 | To be, Contractions | — |
| 2 | Articles, Singular and plural nouns | Basic adjectives |
| 3 | Basic sentence order, Present simple | — |
| 4 | Prepositions of place and time | Want to and need to |
| 5 | Basic negatives and questions | [Let me and let’s](a1-let-me-and-lets.json) |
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
| 22 | — | [I’d like](a1-id-like.json) |
| 25 | — | [Basic comparisons](a1-basic-comparisons.json) |
| 27 | — | [Could and couldn’t](a1-could-couldnt.json) |
| 28 | — | How much, how many, and a lot of |
| 33 | — | [Going to for plans](a1-going-to-for-plans.json) |
| 34 | — | Like, love, and hate + -ing |

## When to teach and test a form

Use the [staged introductions](../workflows/grammar_progression.md#a1-topics-introduced-in-stages) when checking what a learner can produce. The [first test](../tests/a1/1.json) asks for *are* in *Where ___ you from?* The [lesson 8 test](../tests/a1/8.json) asks learners to choose a question word themselves.

The [present simple lesson](a1-present-simple.json) explains *Do you have one?* and *Do you need it?* in the pen conversation. The [lesson 5 test](../tests/a1/5.json) checks the choice between *be* and *do/does*.

## Fix foundational gaps

Follow the [grammar writing guide](../workflows/grammar_progression.md#writing-a-grammar-lesson) for every revision. Aim for 2–3 minutes per file. Start with a familiar situation, change one part of the example at a time, and pair each English example with a natural Persian translation. Put exercises in the [lesson tests](../tests/README.md).

- [x] **[To be](a1-verb-be.json) · [A1/1](../lessons/a1/1.txt)**\
  Teach subject pronouns here. Replace *Sam* with *he* and *Mia* with *she*, then group all seven pronouns by *am/is/are*. Compare «اهل فرانسه‌ام» with *I’m from France* to show why English needs a subject. Use *It’s cold* for weather and revisit *it* for time in A1/4.
- [x] **[Singular and plural nouns](a1-singular-and-plural-nouns.json) · Moved from [A1/17](../lessons/a1/17.txt) to [A1/2](../lessons/a1/2.txt)**\
  Use the same book as the articles and adjectives lessons. Start with *a book / two books*, then compare *The book is good* and *The books are good*. Review *a key / two keys* in A1/17. Revisit *boxes*, *babies / boys*, and *children* in later reviews.
- [x] **[Basic sentence order](a1-basic-sentence-order.json) · Moved from [A1/9](../lessons/a1/9.txt) to [A1/3](../lessons/a1/3.txt)**\
  Compare *I need a pen* with «من یه خودکار لازم دارم» to show where the verb goes. Build *Sara has a pencil* in the same order. In A1/9, revisit the pattern with *I water the plant* and add *once a week*. Teach adjective placement in Basic adjectives.
- [x] **[Present simple](a1-present-simple.json) · [A1/3](../lessons/a1/3.txt)**\
  Use *I have a pencil / Sara has a pencil* for the change of subject. Show how *Do you have a pen?* becomes *Do you have one?* once both speakers know what *one* means. Keep spelling examples brief and teach the full *do/does* contrast in A1/5.
- [x] **[Basic negatives and questions](a1-basic-negatives-and-questions.json) · [A1/5](../lessons/a1/5.txt)**\
  Teach the choice between *be* and ordinary verbs here. Show *The book is here → Is the book here?* beside *Maya has the book → Does Maya have the book?* Give the negative and short answers for each. Explain why *does* takes the third-person ending and *have* stays in its base form.
- [x] **[There is / There are](a1-there-is-there-are.json) · [A1/6](../lessons/a1/6.txt)**\
  Use the two cafés from the conversation. Compare *There’s a cafe near here* with *There are two cafes near here*. Pair each question with both matching answers, including *Yes, there is / No, there isn’t* and *Yes, there are / No, there aren’t*. Contrast introducing a café with describing it in *It’s open*. Save *any* for A1/20.
- [x] **[Past simple](a1-past-simple.json) · [A1/11](../lessons/a1/11.txt)**\
  Keep this file for ordinary verbs. Compare *We missed the bus*, *We didn’t miss the bus*, and *Did we miss the bus?* Include *Yes, we did / No, we didn’t* and show why *miss* returns after *did*. Pair *leave → left* and *make → made* with the conversation. After the separate [A1/12 lesson on *was/were*](a1-past-simple-be.json), revisit both patterns in [A1/13](../lessons/a1/13.txt) with “Did you see my umbrella?” and “Where was it?”
- [x] **[Possessive adjectives](a1-possessive-adjectives.json) · [A1/13](../lessons/a1/13.txt)**\
  Build on *my name* and *your name* from A1/1. Use the bag and umbrella to compare *my/your* as speakers change. Show how Persian «کیفش» can mean *his bag* or *her bag*. Build on A1/7 by contrasting *call her* with *her bag*. Include *its / it’s*.

## Rework the longer or incomplete lessons

- [x] **[Adverbs of frequency](a1-adverbs-of-frequency.json) · [A1/7](../lessons/a1/7.txt)**\
  Use Maya’s routine to compare *She usually gets up early* and *She’s usually late*. Put *always, usually, often, sometimes,* and *never* in order. Explain why *never* already makes the meaning negative. Revisit frequency with *How often?* and *once a week* after question words.
- [x] **[Question words (wh-)](a1-question-words.json) · [A1/8](../lessons/a1/8.txt)**\
  Use the cake order to pair *What kind?*, *When do you need it?*, and *How long does it take?* with meaningful answers. Replace the abstract formula with two examples showing *be* and *do/does*. Compare *what time*, *how long*, and *how often*. Revisit *which* with the boxes in A1/14 and *how old* with the art class in A1/31. Save *whose* for A2, where the vocabulary list introduces it.
- [x] **[Should for advice](a1-should-for-advice.json) · [A1/10](../lessons/a1/10.txt)**\
  Use “Should I go to school today?” and “You should stay home and rest.” Add *You shouldn’t go to school today* and both short answers. Show that *should* takes the base verb with every subject. Translate each example.
- [x] **[Demonstratives](a1-demonstratives.json) · [A1/14](../lessons/a1/14.txt)**\
  Keep the box from the dialogue and vary only distance and number. Group *this box / that box* and *these boxes / those boxes*. Show *Is this box for you?* beside *Is this for you?* Include a plural question with *are*.
- [x] **[Possessive 's](a1-possessive-s.json) · [A1/15](../lessons/a1/15.txt)**\
  Compare *Mia’s house* with *Mia’s at home*. Show how replacing *’s* with *is* helps identify the contraction. Establish singular ownership first. Compare *the student’s room*, *the students’ room*, and *the children’s books*. The word *toy* is in the A2 vocabulary list.
- [x] **[Imperatives](a1-imperatives.json) · [A1/19](../lessons/a1/19.txt)**\
  Use “Please take this bill to table two” and “Bring them to the kitchen.” Show how *please* changes the tone and *don’t* makes a negative command, including *Don’t be late*. Contrast an instruction with an invitation that includes the speaker, such as *Let’s go home*.

## Refine the compact lessons

- [x] **[Contractions](a1-contractions.json) · [A1/1](../lessons/a1/1.txt)**\
  Use *I am Anna / I’m Anna* and *What is your name? / What’s your name?* from the introduction. Give “Are you from France?” its own translation before the replies. Preserve the contrast between *Yes, I am* and *No, I’m not*. Leave *isn’t* and *aren’t* in A1/5.
- [x] **[Articles](a1-articles.json) · [A1/2](../lessons/a1/2.txt)**\
  Keep the teacher dialogue. Isolate the article change with *a book / the book*. Compare *an hour* with *a one-hour class*. This keeps the sound contrast within A1 vocabulary. The word *university* is in the A2 list. Leave adjective placement and plural endings to their companion lessons. Keep the full explanation of *water / the water* in the [A1/9 countability lesson](a1-countable-and-uncountable-nouns.json).
- [x] **[Prepositions of place and time](a1-prepositions-of-place-and-time.json) · [A1/4](../lessons/a1/4.txt)**\
  Compare *at nine*, *on Monday*, and *in the morning* using one routine. Keep the spatial examples simple. Introduce *near / next to* with the cafés in A1/6, *under* with the umbrella in A1/13, and *from … to / until* with schedules.

## Keep unassigned

- [x] **[Have got](a1-have-got.json) · No conversation assigned**\
  This optional file compares *I have a pen* with *I’ve got a pen*. The main American English question remains *Do you have a pen?* Keep the CSV assignment blank.

## Review in conversations 21 through 40

Six new topics appear after lesson 20. The entries for conversations 26–40 are suggestions for a future review of the original drafts.

| First use | Later practice |
| --- | --- |
| [8 · Question words](a1-question-words.json) | [15](../lessons/a1/15.txt) asks where someone lives. Use [31](../lessons/a1/31_the_art_class.txt) to ask about age and [40](../lessons/a1/40_talking_about_hobbies.txt) to ask how often someone watches movies. |
| [11 · Ordinary past verbs](a1-past-simple.json) and [12 · Was and were](a1-past-simple-be.json) | [23](../lessons/a1/23.txt) pairs *I was hungry* with *Were you that hungry?* [24](../lessons/a1/24.txt) reviews *left* and *ate*. |
| [16 · Requests](a1-can-cannot.json) | [18](../lessons/a1/18.txt) reviews *Can you bring them in?* In [27](../lessons/a1/27_a_photo_or_a_video.txt) and [39](../lessons/a1/39_a_spider_in_the_bathroom.txt), practice *Could you…?* |
| [20 · Some and any](a1-some-and-any.json) | [22](../lessons/a1/22.txt) requests some flowers. Use [28](../lessons/a1/28_twenty_tomatoes.txt) to ask about quantities. |
| [22 · I’d like](a1-id-like.json) | In [23](../lessons/a1/23.txt), Sara asks for more chocolate with *I’d like some, too!* Try a dinner order in [36](../lessons/a1/36_a_hot_dish.txt). |
| [25 · Comparisons](a1-basic-comparisons.json) | Try *the best* in [33](../lessons/a1/33_a_city_holiday_plan.txt) and compare water temperatures in [37](../lessons/a1/37_first_day_on_vacation.txt). |
| [33 · Plans](a1-going-to-for-plans.json) and [34 · Interests](a1-like-love-hate-ing.json) | [34](../lessons/a1/34_a_school_game.txt) contrasts building a town now with visiting a show later. Revisit activities people enjoy in [40](../lessons/a1/40_talking_about_hobbies.txt). |

See the [A2 review notes](missing_grammar.md#review-a2-after-the-a1-revisions) for how to build on these topics.
