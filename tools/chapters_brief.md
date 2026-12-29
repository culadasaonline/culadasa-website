# Task: divide one video transcript into chapters by subject

`transcript.txt` is YouTube's automatic captions for one recording of the meditation teacher Culadasa (John Yates),
author of *The Mind Illuminated*: a talk, a question-and-answer session, an interview or a short clip. The header gives
the title, the date, and the first and last time markers. After the `---` each line starts with the time `[h:mm:ss]` at
which that line's words begin. The captions have no punctuation and no speaker names, and they mishear words (Pāli terms
especially: "jhāna" may appear as "John A", "pīti" as "PT", "śamatha" as "shamatha" or "Samantha", and so on).

Read the WHOLE transcript, start to finish (read it in parts if it is long, but do not skip or sample). Then divide it
into chapters.

**What a chapter is.** A stretch during which the recording stays on one subject. A new chapter starts where the subject
changes:

- a new question is asked;
- he moves on to something different, even inside one answer or one talk (for example an answer on unification of mind
  that turns to bodhicitta for several minutes is two chapters);
- he digresses for more than about a minute and a half (kind `digression`), and again when he returns.

Greetings, sound checks, waiting for people and talk about logistics are chapters too (kind `housekeeping`). A short
clip that stays on one subject is one chapter. Do not split a subject just because it is long, and do not make chapters
shorter than about a minute unless a distinct question is asked and answered in less.

**The purpose.** A website will send a student who wants to hear him on a subject to the place where he starts on it,
and tell them how long he stays on it. So what matters is:

1. the start is where the subject really begins, including the question that prompts it;
2. the chapter ends when he has left that subject, not later;
3. the tags say only what a student would be well served to be sent there for.

**Times.** Use only times that are line markers in the file. A chapter starts at the marker of the line in which the
new subject's first words fall (if they fall in the last few words of a line, still use that line's marker: starting a
few seconds early is better than cutting off the question). Each chapter ends at the marker where the next one starts.
The first chapter starts at `0:00:00` whatever the first marker is. The last chapter ends at the LAST MARKER given in
the header. The chapters cover the whole recording with no gaps and no overlaps.

**For each chapter give:**

- `start`, `end`: as `h:mm:ss`;
- `kind`: one of `housekeeping`, `question_and_answer`, `teaching`, `digression`;
- `label`: up to 10 words saying what it is about, in his own terms where possible;
- `summary`: one sentence on what he actually says;
- `topics`: those of the topic slugs below that the chapter is SUBSTANTIALLY about, or `[]`. A topic belongs only if a
  student looking for that topic would be well served by being sent to this chapter; a passing mention does not count,
  and when in doubt leave it out:
  `dullness`, `mind-wandering`, `distraction`, `forgetting`, `attention-and-awareness`, `metacognition`, `mindfulness`,
  `mind-system`, `unification`, `purification`, `piti`, `jhana`, `insight`, `awakening`, `dark-night`, `equanimity`,
  `metta`, `craving`, `pain`, `daily-life`;
- `stages`: those of the ten stages of *The Mind Illuminated* (integers 1 to 10) that the chapter is substantially about,
  by the same test, or `[]`. He need not say the stage's number: a chapter teaching how to overcome strong dullness and
  gross distraction is about Stage 4. Tag a stage only when the practice or obstacle discussed belongs to that stage;
- `subjects`: up to five other key terms or names the chapter is really about, as he would write them, correcting the
  captions (for example `bodhicitta`, `clear light`, `default mode network`, `dependent arising`), or `[]`;
- `confidence`: `high`, `medium` or `low` that the start and end are right, with the captions as they are;
- `note`: only where you were unsure where a boundary lies, one short sentence saying why; otherwise leave it out.

**Output.** Write a JSON array of chapter objects to the output file named in your instructions, and check that it
parses. Read no file other than this brief and the transcript, and do not use the web. Reply with one line only: the
video id and the number of chapters.
