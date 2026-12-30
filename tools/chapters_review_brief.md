# Task: check the chapters of one video transcript, and tag them

`review.txt` is YouTube's automatic captions for one recording of the meditation teacher Culadasa (John Yates), author
of *The Mind Illuminated*: a talk, a question-and-answer session, an interview or a short clip. The header gives the
title, the date and the last time marker. After the `---` each line starts with the time `[h:mm:ss]` at which that
line's words begin. The captions have no punctuation and no speaker names, and they mishear words (Pāli terms
especially: "jhāna" may appear as "John A", "pīti" as "PT", "śamatha" as "shamatha" or "Samantha", and so on).

Someone has already divided the recording into numbered chapters. A line like `=== CHAPTER 7 starts 0:41:00 ===` marks
where each one starts; it ends where the next starts. You are not told what they thought each chapter is about. Your
job is to judge, independently, (1) whether each chapter starts in the right place and (2) what each chapter is about.

Read the WHOLE file, start to finish (in parts if it is long, but do not skip or sample).

## What a chapter is

A stretch during which the recording stays on one subject. A new chapter starts where the subject changes:

- a new question is asked;
- he moves on to something different, even inside one answer or one talk (an answer on unification of mind that turns
  to bodhicitta for several minutes is two chapters);
- he digresses for more than about a minute and a half, and again when he returns.

Greetings, sound checks, waiting for people and talk about logistics are chapters too (housekeeping). A subject is not
split just because it is long, and a chapter is not shorter than about a minute unless a distinct question is asked
and answered in less.

**The purpose.** A website sends a student who wants to hear him on a subject to the place where he starts on it, and
tells them how long he stays on it. So a chapter must start where the subject really begins, including the question
that prompts it, and must end when he has left that subject.

## 1. Each chapter's start

A start can only sit on a line marker. It is right if the new subject's first words (the question being read out, or
his turn to the new subject) fall in that line or within about fifteen seconds after it. Give `start`:

- `ok`: it is right;
- `move`: the subject really begins at a different marker, more than about fifteen seconds away. Give that marker in
  `start_at`;
- `none`: nothing changes here; this chapter continues the previous one's subject and should be joined to it.

Chapter 1 always starts at the beginning: give `ok`.

Also list in `splits` any place INSIDE the chapter where, by the rules above, a new chapter should start but none is
marked: the marker time and a few words on what changes there. Most chapters have none: give `[]`.

## 2. What each chapter is about

- `kind`: `housekeeping`, `question_and_answer`, `teaching` or `digression`.
- `main`: the topics from the list below that the chapter is MAINLY about: what you would say if asked "what is he
  talking about here?". Usually one, often none, at most two.
- `also`: other topics from the list that the chapter is substantially about: a student looking for that topic would
  still be well served by being sent here, though it is not the main subject. A passing mention does not count; when
  in doubt leave it out.
- `stages_main`, `stages_also`: the same two tests for the ten stages of *The Mind Illuminated* (integers 1 to 10). He
  need not say the stage's number: a chapter teaching how to overcome strong dullness and gross distraction is about
  Stage 4. Tag a stage only when the practice or obstacle discussed belongs to that stage.
- `entry`: those of the chapter's `main` topics, and of its `stages_main` written as `stage-4`, for which this chapter
  would be a good FIRST thing to hear on the subject. It is a good first thing if he explains the subject itself in
  general terms (what it is, why it matters, or how to work with it) so that someone who knows only its name could
  follow. It is not if the chapter is a narrow, personal or advanced question about one corner of the subject, a
  comparison with another teacher or tradition, or a correction of a detail. Most chapters: `[]`.
- `note`: only if something needs saying (you were unsure, or the captions are too garbled to tell); otherwise omit.

**The topics, with what each means on the website:**

| slug | topic | meaning |
|---|---|---|
| `dullness` | Dullness | Drowsiness and the loss of clarity, from strong dullness to subtle dullness. |
| `mind-wandering` | Mind-wandering | When attention drifts off the meditation object, and how to come back. |
| `distraction` | Distraction | Gross and subtle distraction, and how attention learns to stay. |
| `forgetting` | Forgetting | Forgetting the meditation object, and the skills that overcome it. |
| `attention-and-awareness` | Attention and awareness | The two ways of knowing that the whole method trains. |
| `metacognition` | Metacognitive awareness | Awareness of the state and activity of the mind itself. |
| `mindfulness` | Mindfulness | Sati: what mindfulness is, in his terms, and how it grows. |
| `mind-system` | The mind-system | His model of the mind as many sub-minds working together. |
| `unification` | Unification of mind | Sub-minds coming together behind one intention. |
| `purification` | Purification | Old material surfacing and being released as practice deepens. |
| `piti` | Pīti and meditative joy | Joy, energy currents and the calming of meditative joy. |
| `jhana` | Jhāna | The meditative absorptions, pleasure jhānas and luminous jhānas. |
| `insight` | Insight | Insight experiences and what they reveal about mind and self. |
| `awakening` | Awakening and stream entry | The stages of awakening, beginning with stream entry. |
| `dark-night` | The Dark Night | A period of distress that can follow an insight breakthrough, and how to meet it. |
| `equanimity` | Equanimity | Upekkhā: balance that is not disturbed by pleasure or pain. |
| `metta` | Loving-kindness | Mettā: loving-kindness practice and the brahmavihāras. |
| `craving` | Craving | Taṇhā: wanting and not-wanting, and the end of suffering. |
| `pain` | Pain | Physical and emotional pain in practice, and how to meet it. |
| `daily-life` | Daily life | Practice off the cushion: work, relationships, ordinary days. |

## Output

Write a JSON array to the output file named in your instructions, one object per chapter, in order, every chapter
included, and check that it parses. Example of one object:

```json
{"n": 7, "start": "ok", "splits": [], "kind": "question_and_answer", "main": ["dullness"], "also": ["mindfulness"],
 "stages_main": [4], "stages_also": [3], "entry": ["dullness"]}
```

and of a chapter that starts in the wrong place and hides a change of subject:

```json
{"n": 8, "start": "move", "start_at": "0:52:36", "splits": [{"at": "0:58:10", "why": "turns to a new question on jhāna"}],
 "kind": "question_and_answer", "main": [], "also": [], "stages_main": [], "stages_also": [], "entry": []}
```

Read no file other than this brief and the `review.txt` you are given, write no file other than your output file, and
do not use the web. Reply with one line only: the video id, the number of chapters, and how many you marked `move`,
`none` or with a split.
