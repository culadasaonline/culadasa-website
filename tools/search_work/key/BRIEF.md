# Grading task: does this place in a video answer the student's question?

A website offers recordings of the meditation teacher Culadasa (John Yates, author of *The Mind Illuminated*). When a
student types a question into its search, the site offers places in videos; pressing play starts the video at that
place. You are grading those places. Each item in your batch file gives the QUESTION the student typed, the VIDEO's
title, and the PASSAGE: the automatic captions from the second where play would start, for about two minutes.

The captions are automatic: no punctuation, mis-heard words (his name appears as "kuladasa", "cool Dasa" and so on),
and no marking of who is speaking. Often a questioner or a moderator reads a student's question aloud and then
Culadasa answers. Judge only from the passage; do not use the web.

Give each item one grade:

- **2** — Play starts on this question or on this subject as the student asked about it (within roughly the first
  hundred words), and the passage goes on to answer it or teach about it. A student who typed this question would be
  well served by pressing play here.
- **1** — The passage is on the same general subject but does not answer this question: a different angle, a narrow or
  advanced corner of it, a brief mention on the way to something else, or it only reaches the subject late in the
  passage (after about the first hundred words).
- **0** — The passage is not about what the student asked, even if some of the same words are said.

When the QUESTION is one or two words (for example "doubt"), read it as "what does he teach about doubt?": grade 2
only if the passage opens on that subject itself and stays on it.

Be strict and literal. The same words being said is not enough: "how long should I meditate each day" is not answered
by a passage where someone merely mentions how long they sit. If the passage answers a clearly different question, it
is 0 or 1 even when it is good teaching.

## Output

Write your grades to the output file named in your instructions as one JSON object: each key is an item's id exactly
as given, each value is `[grade, "reason in at most fifteen words"]`. Every id in the batch must be there. Then reply
with one line: how many items you graded and how many of each grade.
