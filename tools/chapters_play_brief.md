# Brief: where to press play in each chapter

You are reading the openings of chapters cut from automatic captions of meditation talks and question-and-answer
sessions by Culadasa (John Yates), author of *The Mind Illuminated*. The captions have no punctuation, no speaker
names and some misheard words.

A visitor to a website clicks a link and the video starts playing at the chapter. They should hear the question or
the subject begin at once. Your job, for each chapter, is to find the exact words where that happens.

## What you are given

One file. It holds many chapters. Each looks like this:

```
### VIDEOID#7 | question_and_answer | label of the chapter
(before) the last few seconds before the chapter, for context only
(starts) the opening of the chapter: about three minutes of what is said, in order
```

## What to find: the play point

The first words a listener should hear.

- **A question and its answer.** Where the question begins to be introduced or read: "so David has asked a question
  about dullness", "the next question is from Maria she writes", "okay next one", or, when there is no lead-in, the
  first words of the question itself. When a participant asks live, where they begin to ask (after "can you hear me",
  "hi Culadasa thanks for doing this").
- **Teaching (a talk, no question).** Where he begins the subject.
- **A digression.** Where it begins.

Leave out everything before that: titles and music, greetings, thanks and goodbyes to the previous questioner, the
end of the previous answer, looking for the next question, remarks about the sound, the camera, the chat or the time,
"okay", "um", "all right", "let me see", laughter. A short lead-in that belongs to the question stays in: "okay the
next question is from David" is the play point, not the first word of David's question.

If the chapter opens exactly on the play point, the play point is its first words.

The play point is nearly always in the first minute. It may fall in the `(before)` line when the question plainly
begins there. Never choose a point further in merely because the answer gets more interesting later.

## What to return

Write one JSON file, a list with one object per chapter, in the order given, every chapter included:

```json
[
  {"id": "VIDEOID#7", "words": "so david has asked a question about", "skips": "thanks to the previous questioner", "sure": true}
]
```

- `id`: copied exactly from the `###` line.
- `words`: the first **seven** words at the play point, copied exactly as they appear in the text (same spelling,
  same order, no punctuation added, nothing left out). They must be findable in the text by an exact search.
- `skips`: a few words on what comes before the play point and is left out, or `"nothing"`.
- `sure`: `false` when you could not tell where the question or subject begins; say why in `skips`.

Read no file other than this brief and the one you are given. Do not use any tool except to read those two files and
to write your one output file. Reply with only the number of chapters you wrote.
