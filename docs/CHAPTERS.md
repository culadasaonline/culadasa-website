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
- how confident the reader was in the boundaries, and a note where unsure.

The chapters are used behind the scenes to choose where a video starts and to say how long he stays on the subject.
**The labels and summaries are not his words and are not shown on the site.** If they are ever shown, they need the
teachers' check first, like the rest of the site's new text.

## How they were made

- `tools/build_chapters.py prepare <folder>` writes each transcript with the time at the start of every caption line.
- A model read each transcript whole, one transcript per reader, following `tools/chapters_brief.md` exactly, and wrote
  `tools/data/chapters/<video id>.json`. Transcripts under 1,500 words were read five to a reader.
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

Before and after, for the thirty pages: with the old rule half the starts left the topic within 54 seconds by the word
measure above; the first choices now are chapters of 10 minutes at the median (4 to 15), in which the topic is named in
6 of the minutes at the median. Measured to the end of the run of chapters on the topic (30 Dec), he stays 11 minutes at
the median (4 to 58).

## Where else the chapters are used (29 Dec 2026)

- **Search.** Which three places a video result shows, the note "Said in m of the next n minutes", and a higher place
  for videos in which he keeps to the searched words. The rule is in `docs/SEARCH_RANKING.md`. The published
  `data/transcripts.json` carries only the start and end of each part (`ch`), never the labels or summaries.
- **The full lists on stage and topic pages** ("Where he talks about …"). Beside the first moment inside each chapter
  tagged with that stage or topic, the page says "He stays on this for about N minutes", N being the minutes from that
  moment to the end of the run of chapters on it (as for the video to start with), shown when at least two remain. 798 of the 5,297 moments on the thirty pages carry
  it. The lists themselves, their order and their counts are unchanged. Code: `stay_marks()` in
  `tools/build_redesign.py`. Chosen by Claude, 29 Dec 2026.
- **Start here.** Two of the six videos changed after reading their chapters. Step 2, "Prepare for each sit", showed a
  71-minute talk that opens on nāma and rūpa and never reaches the six preparations; it now shows his answer on
  motivation, the first of the preparations, in the May 2020 Q&A from 40:31 (seven and a half minutes). No video
  teaches all six preparations; the handout beside it does. Step 7, "Ask your question", started the April 2018
  catch-up at 0:00, with seven minutes of greetings; it now starts at 7:19, the first question. The other four are
  short talks on one subject and start at the beginning. Chosen by Claude; the teachers approve Start here.

## Known limits

- The source is YouTube's automatic captions: no punctuation, no speaker names, misheard Pāli.
- Times are the caption markers, about 11 seconds apart, so a start can be a few seconds early.
- The tags are a model's judgement, not the teachers'. The checks made on them are listed below.

## The run (29 Dec 2026)

- All 99 transcripts (about 835,000 words, 113 hours) were read by the largest model: 74 by one reader each, the 25 under 1,500
  words five to a reader. About 9 million tokens as usage is reported.
- Result: 1,450 chapters. 1,114 are a question and its answer, 157 teaching, 19 digressions, 160 housekeeping (3.8 of
  the 113 hours). A chapter that is not housekeeping lasts 4 minutes 20 seconds at the median.
- The readers marked 1,120 chapters as high confidence in the boundaries, 330 as medium, none as low; 374 carry a note.
- Every topic has chapters (from 176 for insight to 12 for unification of mind) and every stage does (45 for Stage 4,
  7 for Stage 10). The longest chapter on a topic runs from 7.6 minutes (mind-wandering) to 17.6 (daily life).

## Checks

- **Format:** `tools/build_chapters.py check` passes for all 99: every time is a caption marker, and the chapters cover
  each recording with no gaps or overlaps.
- **Against the known question times:** 61 Q&A videos have the 440 question times listed by the person who compiled
  them. A chapter starts within 60 seconds of 439 of them and within 30 seconds of 419 (95%); the median chapter starts
  8 seconds before the listed time. The readers did not see the list.
- **Stage tags:** of 273 stage tags, 175 are on chapters whose transcript names that stage by number and 98 are on
  chapters that teach the stage without naming it (the four-step transition for Stage 1, for example), which the word
  count could not find. The 21 chapters tagged Stage 1 or Stage 10 were read through by label and summary and fit.
- **Boundaries in the talks, read by hand (30 Dec 2026):** the 38 talks have no list of times to check against. Claude
  read the transcript either side of 20 of their 256 boundaries, drawn at random. All 20 fall where he, or the
  interviewer, changes subject. About half land a few words to fifteen seconds before the new subject's first
  sentence, since a boundary can only sit on a caption marker and the readers tended to place it at the marker before.
  None was in the wrong place. The five chosen chapters that come from talks were read at both ends too: each starts
  within about twenty seconds of where he takes the subject up (see "How the video to start with is chosen").
- **Not checked, and only a person can:** whether the topic tags match a teacher's judgement, and whether each chosen
  chapter is the best way into its subject. The other 236 boundaries in the talks have not been read.
