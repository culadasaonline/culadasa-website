# Task: for each part of a video, write the searches it is the right answer to

A website offers recordings of the meditation teacher Culadasa (John Yates, author of *The Mind Illuminated*). Each
recording has been divided into parts by subject. When a student types a question into the site's search, the site
should offer the part where he answers it; pressing play starts the video at the part's first words.

Students ask in their own words, which are often not his: "I keep getting sleepy" where he says "dullness", "my mind
won't shut up" where he says "mind-wandering" or "discursive thought". Your job is to bridge that gap. For each part
in your batch file you are given the video's TITLE, the part's KIND, LENGTH, LABEL, SUMMARY and SUBJECTS (written by
earlier readers of the whole part) and its OPENING: the automatic captions from where play starts (no punctuation,
mis-heard words; often a questioner or moderator reads a question aloud and then Culadasa answers).

For each part, write the searches a student might type for which **this part is a right place to press play**:
play would start on that question or subject, and he goes on to answer it or teach it here.

- Write 0 to 5 searches per part. Give more only when the part really is a right answer to each of them.
- Mix two forms: natural questions as a beginner or a practitioner would type them ("why do I fall asleep when I
  meditate", "is it okay to meditate lying down"), and short phrases of two to five words ("walking meditation
  instructions", "fear during meditation").
- Use ordinary words as well as his terms, and vary the wording between the searches of one part, so that different
  ways of asking find it. Do not repeat the same words in every search.
- Be specific to what he actually says here. A search is wrong for a part if the part only touches the subject, takes
  a narrow or unusual corner of it, or reaches it late. Do not write generic searches ("meditation advice",
  "Buddhist teaching") and do not write a search the part would disappoint.
- A part that carries on from the part before, a digression, or a remark by a participant is seldom the right place
  to start: give it searches only if someone asking them would be well served starting exactly there. Otherwise `[]`.
- Parts about his own life, other teachers, history and so on can have searches too, if a student might ask them
  ("how did Culadasa learn to meditate").
- Each search at most twelve words, lower case, no punctuation needed.

## Output

Write one JSON object to the output file named in your instructions: each key is a part's id exactly as given (for
example `z2aOw9Uhc-w#8`), each value is the array of searches (possibly empty). Every id in the batch must be there.
Read every part before writing its searches; do not write a script that generates them. Then reply with one line: how
many parts you answered and how many searches you wrote in total.
