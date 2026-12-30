# Chapters: where each subject starts in a video, and how long he stays on it

Added 29 Dec 2026 at the owner's request, after volunteers reviewing Start here and Learn reported that the suggested
videos often start on the topic and then move to other material within a few sentences.

## The problem, measured

The first rule for "the video to start with" (`docs/STAGES.md`, `docs/TOPICS.md`) chose the video with the most
mentions of the topic's words within any ten minutes, and started at the first of them. A burst of mentions, or one
passing mention, scored the same as a long discussion.

On 29 Dec 2026, counting him as still on a topic while its words come up again within 90 seconds:

- 20 of the 30 provisional starting videos (10 stages, 20 topics) left the topic within two minutes;
- half left it within 54 seconds;
- a longer stretch existed elsewhere for nearly all of them (typically about 4 minutes, up to 15).

Word matching also cannot see a discussion that does not use the words: he rarely says "stage four" while teaching
Stage 4.

## What the chapters are

Every video transcript is divided into chapters. A chapter is a stretch during which the recording stays on one
subject; a new one starts where the subject changes (a new question, a move to something different inside an answer, a
digression of more than about a minute and a half). Each chapter has:

- its start and end time;
- a kind: housekeeping, question and answer, teaching, or digression;
- a short label and a one-sentence summary;
- the topics (of the twenty in `docs/TOPICS.md`) and the stages (1 to 10) it is substantially about, so a passing
  mention is not tagged;
- up to five other key terms;
- how confident the reader was in the boundaries, and a note where unsure;
- from 30 Dec 2026, what two more readers judged (see "Three readings"): which of its topics and stages are a main
  subject of the chapter (`main`, `stages_main`), for which of them it is a good first thing to hear (`entry`), and
  whether it only continues the chapter before it (`cont`).

The chapters are used behind the scenes to choose where a video starts and to say how long he stays on the subject.
**The labels and summaries are not his words and are not shown on the site.** If they are ever shown, they need the
teachers' check first, like the rest of the site's new text. From 30 Dec 2026 the search uses their words, published
only as alphabetical word lists ("Search by subject" below), which shows a visitor nothing.

## How they were made

- `tools/build_chapters.py prepare <folder>` writes each transcript with the time at the start of every caption line.
- A model read each transcript whole, one transcript per reader, following `tools/chapters_brief.md` exactly, and wrote
  `tools/data/chapters_r1/<video id>.json` (the first reading). Transcripts under 1,500 words were read five to a reader.
- Two more readers, one of them a different model, then checked every chapter's start and tagged every chapter without
  seeing the first reading's labels or tags (`tools/data/chapters_r2/`, `tools/data/chapters_r3/`; see "Three readings").
- `tools/chapters_merge.py` combines the three into `tools/data/chapters/<video id>.json`, which the site uses.
- `tools/build_chapters.py check` confirms every file: times are real caption markers, chapters cover the recording
  with no gaps or overlaps, and the tags are from the lists.
- `tools/build_chapters.py collect` writes `redesign/data/chapters.json`.

**Which size of model, and why.** One two-hour Q&A (April 2018 catch-up, 17 questions with known start times) was read
on 29 Dec 2026 by three Claude models of different sizes, with the same brief:

| Model | Question starts found within 60 s | Changes of subject found inside answers | Topic tagging |
|---|---|---|---|
| Smallest of the three | 17 of 17 | 2 | loosest |
| Middle | 17 of 17 | 6 | loose on "insight" |
| Largest | 17 of 17 | 4 | strictest; marked more boundaries as uncertain |

The smallest kept "unification of mind" running for 8 minutes where he moves to bodhicitta after 4: the fault the
volunteers reported. The owner chose the full run on the largest. The test was one transcript, and a Q&A, where the
questions mark most boundaries; two of the disputed boundaries were checked against the transcript by hand.

## How the video to start with is chosen from the chapters

Applied on 29 Dec 2026 to the ten stage pages and the twenty topic pages (owner's go the same day). Code:
`tools/chapter_pick.py`, called by `tools/build_stages.py` and `tools/build_topic_pages.py`; the result is the `pin` in
`redesign/data/stages.json` and `redesign/data/topic_pages.json`.

In plain words: of the chapters tagged with the topic (or stage) that last at least two minutes and are not
housekeeping, the one in which he names it in the most minutes. A chapter whose label names the topic, a video whose
title names it, and a chapter about nothing else each count extra. The exact rule:

```
score = minutes of the chapter in which the topic is named      (each minute counted once)
      + 2   if the chapter's label names the topic
      + 2   if the video's title names the topic
      + 1   if it is the chapter's only topic tag (for a stage: its only stage tag)
a tie goes to the longer chapter; only chapters of 120 seconds or more; no housekeeping chapters
```

- "Named" means the same words as the mention counts: a topic's words in `tools/build_topic_pages.py`, a stage by
  number as in `docs/STAGES.md`.
- The video starts at the chapter's start. The page says how long he stays on it, to the minute: from the start to the
  end of the unbroken run of chapters tagged with the topic that the chosen chapter is part of (30 Dec 2026; before,
  the chosen chapter's own length). A video whose title names the topic starts at the start of that run, not at a
  chapter in its middle. Why: on 30 Dec Claude read the transcript round the start and end of the five chosen chapters
  that come from talks. All five begin within about twenty seconds of where he takes the subject up, and three of the
  ten boundaries fall mid-sentence. The reading showed that the talk "Culadasa discusses meditation and the 'Dark
  Night'" is on the subject from 0:00 to 58:19 (15 of its 18 chapters), yet the page started at 26:09 and said he
  stays on it for five minutes. It now starts at 0:00. Nineteen of the ninety choices changed their minutes; two
  changed their start (the Dark Night talk, and "What is Equanimity?" from 1:15 to 0:00).
- The next two chapters by score, each from a different video, are listed as "Other places to start".
- The weights (2, 2, 1) and the two-minute floor were chosen by Claude on 29 Dec 2026 after reading the thirty first
  choices each version produced. Length alone was tried first and rejected: it chose narrow questions as the way in
  (for Mindfulness, a chapter on the remembrance of death). Without the title bonus, the talk "Mind-Wandering in
  Meditation" lost to a Q&A answer.
- A teacher's choice, when recorded, replaces all of this (`CHOSEN` in `tools/build_stages.py`).

### Changed on 30 Dec 2026, after the three readings

The second and third readings said, for every chapter, which topics are its main subject and for which it is a good
first thing to hear. Claude read all thirty pages' choices under each version below before settling it, and read the
transcript at every one of the ninety places finally chosen. The rule now, in full:

```
considered:  chapters tagged with the topic (or stage) by at least two of the three readings,
             of 120 seconds or more, not housekeeping, not a continuation of the chapter before (cont),
             and called a main subject of the chapter by both later readings
             (if fewer than three videos have one: also those so called by one reading; then any tagged chapter)
score = minutes in which the topic is named, from the chapter's start to the end of the stretch on it   (each minute once)
      + 2   if the chapter's label names the topic
      + 2   if the video's title names the topic
      + 1   if it is the chapter's only topic tag (for a stage: its only stage tag)
      + 2   for each of the two later readings that judged the chapter a good first thing to hear on it
a tie goes to the longer chapter
the stretch on a topic = the unbroken run of chapters tagged with it, not housekeeping, cut back at each end to a
             chapter of which it is a main subject for at least one later reading
two places whose first 90 seconds share 60% of their words are the same recording; only the first is offered
```

What changed and why:

- **Main subject.** A chapter that only touches a topic is no longer offered as the place to start on it, and no
  longer counts at the end of a stretch. Before, the Craving page's second choice said he stays on craving for 21
  minutes when the last five of them are on the pressures of modern life.
- **Good first thing to hear.** Each later reading's judgement counts 2. Chosen by Claude: the same weight as the label
  or the title naming the topic.
- **Named minutes counted over the whole stretch**, the same stretch the page gives as how long he stays. Counted over
  the one chapter, the Awakening page opened on an interviewer's minute-long preamble to "is awakening worth the
  effort?"; counted over the stretch it opens on "What actually is awakening, and how does it feel?" and stays 33
  minutes. The Insight page now opens on the talk "The 5 ultimate insights that lead to direct awakening" (42 minutes).
- **Continuations.** Sixteen chapters start where a participant takes over or a long answer takes a new turn. They
  still count towards how long he stays, but nobody is sent to start at one.
- **The same recording twice.** Reading the choices showed that some videos are excerpts of others: "Culadasa
  discusses meditation and the 'Dark Night'" is part of the December 2020 Q&A, and the short "Buddhist Wisdom meets
  Brain Science" clips overlap one another. Two such places were being offered as different places to start.

Result for the thirty pages: 12 first choices changed (Attention and awareness, Metacognition, Pīti, Insight,
Awakening, Equanimity, Loving-kindness, Craving, Pain, and Stages 1, 3 and 8), and 34 of the 90 places offered were not
offered before. From the first choices he stays 10 minutes at the median (4 to 52).

Before and after the first use of the chapters (29 Dec), for the thirty pages: with the old rule half the starts left the topic within 54 seconds by the word
measure above; the first choices now are chapters of 10 minutes at the median (4 to 15), in which the topic is named in
6 of the minutes at the median. Measured to the end of the run of chapters on the topic (30 Dec), he stays 11 minutes at
the median (4 to 58).

## Where else the chapters are used (29 Dec 2026)

- **Search.** Which three places a video result shows, the note "Said in m of the next n minutes", and a higher place
  for videos in which he keeps to the searched words. The rule is in `docs/SEARCH_RANKING.md`. Until 30 Dec 2026 the
  published `data/transcripts.json` carried only the start and end of each part (`ch`).
- **Search by subject (30 Dec 2026).** The search also matches a question against what each part is about, so a
  video comes up where he answers it in other words. For this each part's label, summary and subjects, and up to five
  searches written for it (`tools/data/chapters_questions.json`), are published in `data/transcripts.json` as lists
  of single words in alphabetical order. They are never published as sentences and never shown on a page. The rule,
  the settings and the scores are in `docs/SEARCH_RANKING.md`, "Search by subject".
- **The full lists on stage and topic pages** ("Where he talks about …"). Beside the first moment inside each chapter
  tagged with that stage or topic, the page says "He stays on this for about N minutes", N being the minutes from that
  moment to the end of the stretch on it (as for the video to start with), shown when at least two remain and the
  stretch ends in a chapter of which it is a main subject. 633 of the 5,297 moments on the thirty pages carry it (798
  before 30 Dec, when a chapter that only touched the topic counted). The lists themselves, their order and their counts are unchanged. Code: `stay_marks()` in
  `tools/build_redesign.py`. Chosen by Claude, 29 Dec 2026.
- **Start here.** Two of the six videos changed after reading their chapters. Step 2, "Prepare for each sit", showed a
  71-minute talk that opens on nāma and rūpa and never reaches the six preparations; it now shows his answer on
  motivation, the first of the preparations, in the May 2020 Q&A from 40:31 (seven and a half minutes; 40:50 since the play points). No video
  teaches all six preparations; the handout beside it does. Step 7, "Ask your question", started the April 2018
  catch-up at 0:00, with seven minutes of greetings; it now starts at 7:19, the first question. The other four are
  short talks on one subject and start at the beginning. Chosen by Claude; the teachers approve Start here.

## Where to press play in each chapter (30 Dec 2026)

Asked for by D on 30 Dec 2026: when someone presses play, he should be starting on the question or the subject, not
on a title sequence, greetings, a remark to the audience or the end of the previous answer. D's example of a good
start: "so David has asked a question about dullness…".

A chapter starts on a caption marker, and the readers tended to put it at the marker before the change of subject, so
a chapter often opens with a few seconds of something else. Each chapter that is not housekeeping (1,283 of the 1,445)
now also has a **play point**: the exact words at which he begins to introduce or read the question, or begins the
subject.

**How the play points were found.**

1. `tools/chapters_play.py prepare` cut, for every such chapter, the transcript from one caption marker before the
   chapter's start to three minutes after it, with the caption times left in.
2. Two readers, different models, each read all 1,283 and gave the first seven words of the play point, copied
   exactly. Neither saw the other's answers. Their instructions are `tools/chapters_play_brief.md`: a lead-in that
   names the questioner stays in ("okay, the next question is from David"); titles, music, greetings, thanks, the
   close of the previous answer, looking for the next question, and remarks on sound, camera, chat or time are left
   out.
3. `tools/chapters_play.py check` confirmed every answer for both readings: 1,283 answered, 0 missing, 0 whose words
   are not in the transcript at that place.
4. `tools/chapters_play.py merge` compared them by the number of words between the two points:

   | Words apart | Chapters |
   |---|---|
   | 0 (the same words) | 665 |
   | 1 to 5 | 317 |
   | 6 to 12 | 132 |
   | 13 to 30 | 106 |
   | 31 to 80 | 57 |
   | over 80 | 6 |

   **Rule:** two points within 12 words of each other name the same start, and the later one is taken (1,114
   chapters). Chosen by Claude after reading 30 of the 6-to-12 group: the earlier point was a transitional word or two
   ("okay, all right, um") before the same sentence.
5. Claude read the transcript at all 169 chapters where the readings were more than 12 words apart and chose one for
   each: the second reader's in 156, the first reader's in 13. The first reader, the smaller model, tended to start on
   greetings, on checking who was present or on the tail of the previous answer; the second on the question itself.
   Each choice and its reason is in `tools/data/chapters_play_decisions.json`.
6. Claude then read the play point of each of the 90 places the thirty pages offer and moved two that the readers
   had agreed on, where an exchange of good mornings came between naming the questioner and the question (recorded in
   the same file). Total: 1,112 from both readings, 171 by hand.

The result is `tools/data/chapters_play.json`: for each chapter the words, their position in the transcript and the
estimated second.

**The second is exact (30 Dec 2026, later the same day).** The transcripts in this repository have a time about
every 11 seconds, so the second was first estimated from where the words fall between two of those times. D then asked
for it to be checked against the original caption files, which carry a time for every word (`docs/TRANSCRIPTS.md`;
the maintainers keep them outside this repository). `tools/chapters_play_times.py` reads the same file per video that
made the transcript, rebuilds the transcript word by word with each word's time, and records for every play point the
second at which its first word is said (`at`) and the silence before it (`after`).

- All 99 files were read; each matched its recorded size to the byte. The rebuilt words are the transcript's words in
  every video: 18 words differ, the "John"s corrected to jhāna by hand. A sample of the transcript's own time stamps
  in every video agrees with the word times to within 2 seconds, or the script stops.
- All 1,283 play points were timed. Each falls inside its chapter and after the play point before it.
- **The estimates against the exact times:** median 0.8 seconds early; within 1 second in 727, within 2 in 1,072,
  within 3 in 1,207; over 5 seconds out in 15, the largest 7.0. As published for a few hours with the estimates, 8
  chapters started after his first word and 116 started 5 seconds or more before it.
- **Rule now:** play starts 1 second before the first word, on the whole second below (`PLAY_EARLY` in
  `tools/build_chapters.py`), so between 1 and 2 seconds before he begins. Chosen by Claude: a player starts on
  whole seconds, and the first word after a pause is timed by YouTube to the start of its caption line, which can be
  a little before the sound.
- Before the first word there is a second or more of silence in 618 chapters and 3 seconds or more in 147.

**What it changed.** The play point is later than the chapter's start in most chapters; with the exact times, 1,169
of the 1,283 starts moved later than the estimate had them, 324 by 3 seconds or more, and 27 moved earlier.

- **The video to start with, and the two other places to start**, on the thirty stage and topic pages, start at the
  play point (`pick()` in `tools/chapter_pick.py`). Against the chapter starts used before, the largest move is 32
  seconds (Dullness: past the end of the previous answer to "a question by …"). All 90 start 1 to 2 seconds before
  his first word.
- **Start here.** Step 2 starts at 40:50 instead of 40:31, step 7 at 7:26 instead of 7:19.
- **Search.** A place in a video starts at the part's play point when the searched words are first said within 90
  seconds after it, so the listener hears the question from its first words (`places()` in
  `redesign/assets/topics.js`; `ch` in the published transcripts now carries start, end and play point).
- **The full lists on stage and topic pages.** The first moment inside a chapter tagged with that stage or topic
  starts at the chapter's play point when that is at most 90 seconds before it (`SNAP` in `tools/build_redesign.py`).
- **Every video played from its beginning** starts at the play point of its first chapter that is not housekeeping
  (`first_play()`). The latest is the May 2021 Q&A, 11:34,
  after his update on his health and how questions will be taken. Where ten seconds or more are passed over, the
  video's own page says "Play starts at …, where he begins the first question or subject" and offers "Play from the
  very beginning" (57 pages).

90 seconds, 12 words and the 1-second lead were chosen by Claude, 30 Dec 2026.

**Not changed.** The other moments in the full lists (they start where the words are said), the 441 question times
in the AMA videos (made by a person; 282 are within 5 seconds of a play point), and the chapter boundaries themselves.

**Checks.** Format as above. Claude read the words at all 90 offered places: each opens on the question's lead-in,
the question or the subject. Ten pages and four searches were opened at desktop width and on an iPhone 13: no
sideways scroll, no script errors, the players carry the new starts, and "Play from the very beginning" starts at
0:00. D listened to the estimated starts and said they land right; the exact times were then applied. **Not
checked by Claude:** the sound itself, since this workspace cannot reach YouTube; the word times are YouTube's own.

## Known limits

- The source is YouTube's automatic captions: no punctuation, no speaker names, misheard Pāli.
- Chapter boundaries are caption markers, about 11 seconds apart. Play points are timed to the word from the caption files (see "Where to press play in each chapter"). Other links into a video (a mention in the full lists, a search result that is not at a play point) still start at the caption marker before the words, up to about 11 seconds before them.
- The tags are three readers' judgement, all of them models, not the teachers'. The checks made on them are listed below.

## The run (29 Dec 2026)

- All 99 transcripts (about 835,000 words, 113 hours) were read by the largest model: 74 by one reader each, the 25 under 1,500
  words five to a reader. About 9 million tokens as usage is reported.
- Result: 1,450 chapters. 1,114 are a question and its answer, 157 teaching, 19 digressions, 160 housekeeping (3.8 of
  the 113 hours). A chapter that is not housekeeping lasts 4 minutes 20 seconds at the median.
- The readers marked 1,120 chapters as high confidence in the boundaries, 330 as medium, none as low; 374 carry a note.
- Every topic has chapters (from 176 for insight to 12 for unification of mind) and every stage does (45 for Stage 4,
  7 for Stage 10). The longest chapter on a topic runs from 7.6 minutes (mind-wandering) to 17.6 (daily life).

## Three readings (30 Dec 2026)

Asked for by the owner: a second reader that never saw the first tags, a third on a different model, every chapter
start checked against the transcript, and the three compared.

**How.** `tools/build_chapters.py review-prepare` writes each transcript with a line at each chapter's start and
nothing else of the first reading. Each reader followed `tools/chapters_review_brief.md`: for every chapter, say
whether its start is right (ok, move it to a given time, or not a new subject), mark any change of subject missed
inside it, and tag it afresh: kind, main topics, topics also discussed, stages the same way, and the main topics and
stages for which the chapter is a good first thing to hear. All 99 transcripts were read twice more, one transcript
per reader (the 25 shortest five to a reader), about 8 million tokens each as usage is reported.
`tools/build_chapters.py review-check` passes for both. `tools/chapters_compare.py` prints the comparison below.

**The tags.** Counting a tag once per chapter, whoever gave it:

| | Given by all three | By two | By one only | Agreement beyond chance (Fleiss' kappa) |
|---|---|---|---|---|
| Topics | 939 | 253 | 289 | 0.71 (loving-kindness) to 0.92 (dark night) |
| Stages | 232 | 62 | 86 | 0.72 (Stage 1) to 0.95 (Stage 2) |

- The three agree on the kind of chapter for 1,312 of 1,450. The two later readings name the same main topics for
  1,299 of 1,450.
- **The first reading was strict.** Of the 253 topic tags two readings gave, 191 are ones it left out. The largest
  groups: 44 chapters on insight, 32 on loving-kindness, 17 on craving, 14 on awakening, 13 on jhāna, 10 on pīti. It
  had read "loving-kindness" as the practice only; the site's own description includes the brahmavihāras, and both
  later readers tagged his answers on compassion.
- **The third reading, on the different model, was loose.** 223 of the 289 tags only one reader gave are its.
- Least agreed: loving-kindness, unification of mind, pain, forgetting, Stage 1 and Stage 8.

**What the site uses now** (`tools/chapters_merge.py`): a chapter keeps a topic or stage tag when at least two of the
three gave it, and takes the kind two of the three gave. Topic tags went from 1,035 to 1,188, stage tags from 273 to
294. A topic is a chapter's main subject when both later readings said so (700 such), and the chapter is a good first
thing to hear on it when both said so (135).

**The chapter starts.** Of 1,351 starts after each recording's first, both later readings accepted 1,306. Claude read
the transcript round each of the other 45, and round the 13 chapters in which a reader marked a missed change of
subject, and decided each one. Every decision and its reason is in `tools/data/chapters_boundaries.json`.

| Decision | Number | Typical reason |
|---|---|---|
| Start moved later | 19 | greetings or looking for the questioner before the question is read (19 to 81 seconds) |
| Joined to the chapter before | 9 | the question was one chapter and its answer the next, or the same answer restated |
| Kept, marked as a continuation | 16 | a participant takes over, or a long answer takes a new turn |
| Kept as it was | 1 | one reader would have moved it 40 seconds; this is where he starts replying |
| Chapter split in two | 4 | two subjects, each over two minutes; once, a dropped connection |
| Proposed split not made | 9 | parts under two minutes, or the same subject throughout |

The result is 1,445 chapters: 1,106 a question and its answer, 156 teaching, 21 digressions, 162 housekeeping.

**Not yet done.** A fourth reading by a model from another company (the owner is running it) will be added to the
comparison when it comes back.

## Checks

- **Format:** `tools/build_chapters.py check` passes for all 99: every time is a caption marker, and the chapters cover
  each recording with no gaps or overlaps.
- **Against the known question times:** 61 Q&A videos have the 440 question times listed by the person who compiled
  them. A chapter starts within 60 seconds of 439 of them and within 30 seconds of 419 (95%); the median chapter starts
  8 seconds before the listed time. The readers did not see the list.
- **Stage tags (first reading):** of 273 stage tags, 175 are on chapters whose transcript names that stage by number and 98 are on
  chapters that teach the stage without naming it (the four-step transition for Stage 1, for example), which the word
  count could not find. The 21 chapters tagged Stage 1 or Stage 10 were read through by label and summary and fit.
- **Boundaries in the talks, read by hand (30 Dec 2026):** the 38 talks have no list of times to check against. Claude
  read the transcript either side of 20 of their 256 boundaries, drawn at random. All 20 fall where he, or the
  interviewer, changes subject. About half land a few words to fifteen seconds before the new subject's first
  sentence, since a boundary can only sit on a caption marker and the readers tended to place it at the marker before.
  None was in the wrong place. The five chosen chapters that come from talks were read at both ends too: each starts
  within about twenty seconds of where he takes the subject up (see "How the video to start with is chosen").
- **Every boundary, by two more readers (30 Dec 2026):** all 1,351 chapter starts, the talks' 256 among them, were
  checked against the transcript by the second and third readers; the 45 either questioned were then read by hand
  (see "Three readings").
- **Every chosen place, read by hand (30 Dec 2026):** Claude read the transcript at each of the 90 places the thirty
  pages offer. All open on the question or the passage the page is about. The weakest: three alternates open on a
  participant's remark of up to a minute before he answers (Unification of mind, second; Pain, second; Attention and
  awareness, third), and the Stage Ten first choice opens mid-sentence.
- **Several-word searches (30 Dec 2026):** see `docs/SEARCH_RANKING.md`.
- **Not checked, and only a person can:** whether the tags match a teacher's judgement, and whether each chosen chapter
  is the best way into its subject. Three readers agreeing is evidence, not a teacher's word.
