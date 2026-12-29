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
- **Not checked:** the topic tags have not been compared with a person's judgement, and no talk without questions has
  had its boundaries checked by hand. Both are for the teachers' review of the starting videos the chapters produce.
