# How the site search ranks results

Decided by the owner on 29 Nov 2026, replacing the rule of 24 Nov ("rank by how often a source mentions the word, no other rules"). Code: `rank()` in `redesign/assets/topics.js`.

## In plain words

Results stay grouped by kind: videos, AMA videos, writings, audio, then the book. Within each kind, the most relevant and useful come first:

1. **Mentions count, but each further one counts for less.** The 2nd mention adds a lot, the 20th very little, so a source that keeps repeating a word does not run away with the top place.
2. **Long sources are counted down a little.** A two-hour recording is compared with the average length of its kind, so it does not win just by being long. The adjustment is gentle (b = 0.4) so that a short clip with one passing mention does not jump ahead of talks that discuss the subject.
3. **Title or question matches count three times.** If the searched words are in the source's title, or in a question someone asked in an AMA video, its score is multiplied by 3: the source is about the subject, or someone asked about it directly.
4. **A video with a part on the subject of the question is added and moved up** (from 30 Dec 2026, "Search by subject" below), even where he never says the searched words.
5. **Pinned results first.** Results the teachers pin (`window.CULADASA_PINS`, by link or title) go to the top. None are pinned yet.

The displayed count is still the number of mentions.

## The formula

For each result, with n = its mentions, len = its length in characters, avg = the average length of the results of its kind in this search:

```
score = n × (k + 1) / (n + k × (1 − b + b × len / avg))      k = 1.2, b = 0.4
score = score × 3        if the words are in the title or in an AMA question
score = score × (1 + min(m, 10) / 10)     for a video, if m ≥ 2 (from 29 Dec 2026, below)
score = score × (1 + 10 × s)    for a video, if a part of it matches the question by subject with s ≥ 0.4 (from 30 Dec 2026, below)
score = score + 1000     if pinned
```

This is the term-frequency part of BM25, the standard ranking used by search engines such as Lucene and Elasticsearch, with their usual k = 1.2; b is lowered from the usual 0.75 to 0.4 after testing (below). BM25's other part, the rarity of the searched words, is left out: every result of one search contains the same words, so it would not change the order.

## How it was tested

Six searches (dullness, jhāna, nimitta, mind wandering, dark night, stream entry), top three of each kind before and after, on 29 Nov 2026. With b = 0.75 a one-minute introduction with one mention of "stream entry" came first among the videos; with b = 0.4 the two talks that discuss it come first. "Mind wandering" now puts the talk titled "Mind-Wandering in Meditation" first. Chosen by Claude; for the group to adjust.

## Videos in which he keeps to the searched words (29 Dec 2026)

Volunteers found that a video result often began on the searched subject and left it within a few sentences. Each
video is now divided into parts by subject (`docs/CHAPTERS.md`); the search uses only where each part starts and ends,
which the build adds to the published `data/transcripts.json` as `ch`. Greetings and other housekeeping are left out.

- **Which places a video result shows.** Before: the first three places the words are said. Now: the three parts of
  the video in which the words are said in the most minutes, best first, each opening at the first time they are said
  in that part. Words said during housekeeping are a place of their own, as before. Code: `places()` in
  `redesign/assets/topics.js`.
- **What it says beside each place.** "Said in m of the next n minutes", where n is the minutes from that moment to the
  end of the part and m is how many of those minutes contain the words. Shown when m is 2 or more.
- **The order of the videos.** A video's score is multiplied by 1 + min(m, 10) / 10, m being the largest m of its
  parts: nothing for a passing mention, up to twice for ten minutes or more. It changes the order only among videos
  and among AMA videos, since results are grouped by kind first. "Open the video page" opens at the best place.
- **Chosen by** Claude on 29 Dec 2026 (the owner's go for the change the same day): the three places, the threshold of
  2, the cap of 10 and the weight of 1. A match in the title still counts for more (× 3) than staying on the words (× 2
  at most).
- **Tested** on ten searches (dullness, jhana, stream entry, walking meditation, pain, purification, metta, dark night,
  intention, and one whole question), top four videos and AMA videos before and after. Eight new videos entered the
  top fours, each with a part in which the words are said in 5 to 8 minutes; for "dullness" the first place shown in
  the April 2018 catch-up moved from 35:37 (a passing remark) to 1:23:34, his eleven-minute answer on dullness.
  Not tested: searches of several words that fall back to "close together", beyond the one question.

## Several-word searches, tested (30 Dec 2026)

After the chapters were rebuilt from three readings (`docs/CHAPTERS.md`), Claude ran thirty questions of the kind a
student types, and read the transcript at the first place of the top video and the top AMA video for each. The
questions and the test are in `tools/search_test_questions.js`, from "how do I deal with sleepiness" to "do I need a
teacher".

| Result | Questions |
|---|---|
| No video or AMA video at all | 13 of 30 |
| A video, opening on the subject asked | 10 of 30 |
| A video, matched on the words but not on the question | 7 of 30 |

- **Why thirteen find no video.** The search is literal. When the exact words are not said, every word of the question
  that is not a common word must be said within about 200 characters. "Pain in my knees while sitting" needs "pain",
  "knees", "while" and "sitting" together. "What should I do when my mind wanders" fails because he says "wandering":
  the words "mind wanders" are in no video transcript. Other forms of a word (wanders, wandering) do not match each
  other.
- **Why seven miss.** The words are there but in another sense: "what is the witness" finds "be a witness" to someone's
  pain in a talk on compassion; "do I need a teacher" finds a passing "if your teacher knows what it is".
- Where a video is found, the place shown is the part of it in which the words are said in the most minutes, as
  designed; the chapters changed where those parts begin and end (1,445 parts, 19 starts moved, 9 joined, 4 split).
- No script errors in the thirty searches.

The search rule was not changed for that test. Two changes would address the thirteen: matching the other forms of a
word, and, when no video has every word, showing those with most of them. The owner asked for both the same day; see
the next section.

## Other forms of a word, and videos with most of the words (30 Dec 2026)

Asked for by the owner on 30 Dec 2026 ("Build search fix") after the test above; the rules and numbers below were chosen
by Claude the same day. Code: `redesign/assets/topics.js` (`forms`, `nearMatcher`, and the block in `search` marked
30 Dec 2026). Test: `tools/search_test_questions.js`.

**1. Other forms of a word find each other.** A searched word of five letters or more that carries a regular ending is
cut back to its base, and the base is matched with any of the regular endings:

```
endings matched:   (none)  s  es  d  ed  ing  ings  's
wanders, wandering, wandered   ->  wander + ending        (so "mind wanders" finds "mind wandering")
emotions -> emotion;  stages -> stage;  bodies -> body or bodie + ending
sitting, forgetting            ->  sit, forget (the doubled letter optional) + ending
meditating                     ->  meditat + optional e + ending
a word ending in consonant + e (meditate)  ->  as before, plus its -ing form
a word with no such ending (dullness, breath)  ->  as before: the word and whatever follows it in the same word
not treated: words under five letters; during, morning, evening, nothing, something, anything, everything, always,
             perhaps, besides, sometimes, towards, series, species, means, news; words ending -ss, -us, -is
```

- "-ion" is not an ending: "meditate" does not find "meditation", which is another word and is said about 1,500 times in the videos.
- The Pāli and Sanskrit spellings still find each other, now with endings ("jhanas" finds jhāna, dhyāna).
  "practice" and "practise" find each other.
- Effect on one-word searches, counted in the video transcripts: "stages" 345 mentions before, 1,304 now (it finds
  "stage"); "bodies" 12, now 778 ("body"); "emotions" 188, now 297; "meditate" 145, now 288; "craving" 575, now 588; "dullness", "dark night" and
  "stage 4" unchanged.

**2. More common words are ignored in a question:** while, during, each, every, between, also, much, many, them, us,
keep, get, got, really (added to the list from 25 Nov).

**3. Videos with most of the words.** Until now a question of several words either had its exact words somewhere on the
site, or fell back, for everything at once, to "all the words close together" (within about 200 characters). Now, when
that leaves no video and no AMA video:

```
a. the video transcripts are searched for all the words close together (when the rest of the site matched the exact words)
b. if no video has them all, and there are three words or more: for all but one of the words close together.
   The word left out is never the rarest one (the word said least often in the video transcripts).
```

- Why the rarest word must be there: in "pain in my knees while sitting" it is "knees". Without that rule the search
  returned 12 videos, most of them with only "pain" and "sitting"; with it, 3, all with "knees".
- These videos are ranked by the same formula as the rest. The line above the results says which rule found them, for
  example: "Videos: none has all the words close together, so these are the 3 where “knees” is said close to “pain” or
  “sitting”."
- Writings, audio and the book are not widened this way.

**Tested** with the same thirty questions, reading the transcript at the first place of the top video and the top AMA
video:

| | Before | After |
|---|---|---|
| No video or AMA video at all | 13 | 0 |
| Every top place opens on the subject asked | 10 | 18 |
| A top place matches the words but not the question | 7 | 12 |

- The twelve: "how long should I meditate each day" (a questioner mentions his hour and a quarter a day), "how do I
  know which stage I am in", "strong emotions coming up during meditation", "what is stream entry", "what is the
  witness", "how to bring mindfulness into daily life", "dealing with fear during meditation", "should I use a mantra
  or the breath", "can I meditate lying down", "what happens after awakening", "sexual desire and practice", "do I
  need a teacher". In six of them the other of the two top places is on the subject.
- These judgements are Claude's, from about forty seconds of transcript at each place.
- Eight searches on desktop and iPhone 13 widths: no sideways scrolling, no script errors.

**Known limits.** The search still matches words, not meaning: a question whose words he does not use ("which stage am
I in") finds places where the words happen to sit together. Irregular forms (sat, felt, taught) are not matched.
"practising" does not find "practicing".

## Where a place in a video starts (30 Dec 2026)

A place a video result offers used to start at the caption time where the searched words are first said in that part.
It now starts at the part's play point, the words at which he begins the question or the subject, when the searched
words are first said from 10 seconds before it to 90 seconds after it; otherwise it starts where the words are said,
as before. The count of minutes ("Said in m of the next n minutes") runs from the new start. The play points and how
they were found are in `docs/CHAPTERS.md`, "Where to press play in each chapter". Code: `places()` and `SNAP` in
`redesign/assets/topics.js`. 90 and 10 seconds were chosen by Claude, 30 Dec 2026; the 10 allows for the caption
times being about ten seconds apart.

## Search by subject (30 Dec 2026)

**The problem.** A student types a question in their own words ("how do I deal with sleepiness", "do I need a
teacher"). The search above looks for those words in what he said. He often answers such a question without saying
them (he says "dullness", not "sleepiness"), and says them in passing where he is talking about something else. So the
first results were often off the subject: of 52 test questions, a place that starts on the question and answers it came
first for 13.

**What the search does now.** Every video is already divided into parts (`docs/CHAPTERS.md`), 1,283 of them not
counting housekeeping. As well as looking for the words in his speech, the search matches the question against what
each part is *about*. The videos with the best-matching parts are added to the results if they were not there, moved
up, and open at that part's play point, showing his own words from there. Nothing new is shown to the visitor: no
labels, no summaries, no switch, no extra wording, except one sentence when no source has the words at all ("This video
is the closest in subject.").

**What a part is matched on.** Two lists of words for each part, published in `data/transcripts.json` as the fifth
and sixth values of a part (`ch`):

1. *Describing words*: the part's label (counted twice), its one-sentence summary and its subjects, as single words in
   alphabetical order with the common words left out. Code: `chapter_words()` in `tools/build_redesign.py`.
2. *Written searches*: up to five searches a student might type to which this part is the right answer, written for
   each part by a reader (a language model) given the part's label, summary, subjects and the first 220 words of
   captions from its play point. 3,866 searches for the 1,283 parts (none for 47 parts, one for 80, two for 221, three
   for 473, four for 385, five for 77). They are in `tools/data/chapters_questions.json`; the brief the readers were
   given is `tools/search_work/q2/GEN_BRIEF.md`. Each is published as its words in alphabetical order, the searches of
   a part separated by `|`. Code: `question_words()`.

The labels, summaries and written searches are not his words. They are published only as these word lists, never as
sentences, and are not shown on any page. The file grew from 4,982,333 to 5,564,558 bytes.

**The formula.** Code: `bySubject()`, `addBySubject()` and `rank()` in `redesign/assets/topics.js`. For a question,
after the common words are left out, each word *w* has a weight

```
idf(w) = ln(1 + (N − n + 0.5) / (n + 0.5))      N = number of parts, n = parts whose describing words or written searches have w
idf(w) = idf(w) × 0.3                           if w is a general word (deal, need, know, help, work, feel, way, good, best …: the LIGHT list in the code)
```

A word is found in a list when the word itself or one of its regular endings is there (sit: sits, sitting; body:
bodies), not when it merely begins a longer word ("count" does not find "counterpart"). For each part:

```
match with one written search  = (sum of idf of the question's words found in it / sum of idf of all the question's words)
                                 × (number of the question's words found in it / number of words in the search, at most 1) ^ 0.25
s = 1 × (the best match among the part's written searches)
  + 0.3 × (sum of idf of the question's words found in its describing words / sum of idf of all the question's words)
```

Parts with s ≥ 0.4 count. Of those, the parts with s at least 0.5 of the best part's s are kept, from at most 5
videos and at most 2 parts a video. Each becomes the first place shown for its video (from its play point), a video
not already in the results is added, and the video's score is multiplied by (1 + 10 × s) with s of its best part.
Subject matching runs only on videos and AMA videos, and needs at least one word left in the question.

| Setting | Value | In the code |
| --- | --- | --- |
| weight of the best written search | 1 | `SUBJ_WQ` |
| weight of the describing words | 0.3 | `SUBJ_WS` |
| power on the share of a search's words the question has | 0.25 | `SUBJ_PREC` |
| weight of a general word | 0.3 | `SUBJ_LIGHT` |
| lowest s that counts | 0.4 | `SUBJ_TAU` |
| kept if s is at least this share of the best | 0.5 | `SUBJ_FRAC` |
| most videos, and parts a video | 5, 2 | `SUBJ_MAX` |
| how much a match moves a video up | 10 | `SUBJ_BOOST` |

Chosen by Claude on 30 Dec 2026 from the scores below; the owner asked for the search to be built with no switches
and nothing technical shown to visitors.

**How it is scored.** `tools/data/search_key.json` holds 52 test questions and the answer key. Thirty of the
questions are the ones used for the several-word tests above (set "first"; the settings were chosen on these); 22 more
were written before any result was seen, in more casual words (set "added"; used to confirm). For every place the
search offered under sixteen settings, and for the parts four more readers chose for each question from the full list
of parts, two readers working separately (two different language models) read the question and about 330 words of
captions from the second where play would start, and nothing else, and gave a grade (brief:
`tools/search_work/key/BRIEF.md`):

- 2: play starts on the question and he answers it;
- 1: the same general subject, but not this question;
- 0: not about it.

A place's grade is the lower of the two. A place within 15 seconds of a graded one takes its grade. 791 places were
graded; the two readers gave the same grade to 686 (kappa 0.80, weighted 0.84), and never one a 2 and the other a 0.

`node tools/search_score.js score [settings.json]` opens the built search page (served at `localhost:8765`), types
each question, and reads the first three cards of Videos and of AMA videos. `window.CULADASA_TUNE`, which only this
script sets, overrides a setting; `{"boost": -1}` turns subject matching off, which is the search as it was.

| | Before | Now |
| --- | --- | --- |
| Questions where a place that answers it comes first in Videos or AMA videos, of 52 | 13 | 28 |
| … of the 30 "first" questions | 6 | 18 |
| … of the 22 "added" questions | 7 | 10 |
| Questions with such a place in the first three, of 52 | 21 | 38 |
| First results that are not about the question at all | 33 of 79 | 24 of 88 |
| Questions with no video result | 2 | 0 |
| Average grade of the first results (0 to 2) | 0.77 | 1.05 |

Question by question, the best first result got a better grade for 23 and a worse one for 6 (how to practise loving
kindness, dealing with fear during meditation, should I use a mantra or the breath, feeling anxious after meditating,
how to meditate with chronic pain, dullness); for all of those but the two on anxiety and chronic pain, a place that
answers the question is in the first three.

**Tried and not kept.** Matching on the describing words alone (the same as weight 1 for them and 0.5 for the
searches): 21 of 52. No allowance for the share of a search's words (power 0): 26. Counting the first 700 characters of
his speech in each part as a third list: 27. Requiring two words in the question: 27. Full weight for general words: 26. A boost of 3: 26; of 100: 28.
None of the other settings tried changed the count by more than one (`tools/search_work/key/sweep.py`).

**Limits.**

- For 13 of the 52 questions no place in the videos got a 2 from both readers, so 39 is the most the first row could
  reach: pain in my knees while sitting, how do I know which stage I am in, walking meditation instructions, can I
  meditate lying down, my legs fall asleep when I sit, I get bored when I meditate, how do I count breaths, feeling
  anxious after meditating, difference between samatha and vipassana, how do I know if I am making progress, what is
  the nimitta, how to meditate with chronic pain, doubt. Some of these he answers in the book or the writings, not in a
  video.
- The test questions, the written searches and the grades were all written by language models, not by students or
  teachers. Real visitors may word things differently, and the site does not record what visitors search for. The
  teachers' judgement of a handful of searches would be a better check than any of this.
- The gain is much larger on the thirty questions the settings were chosen on (6 to 18) than on the 22 held back (7 to
  10), so expect something nearer the second on new questions.
- One-word searches gain least: a single word matches many parts' descriptions.
- An earlier set of written searches and an earlier key were lost before they were saved; every figure here is from
  the second run, whose working files are all in `tools/search_work/`.

**To repeat it.** `tools/search_work/README.md` lists the working files: the batches and briefs the readers were
given, what they returned, and the scripts that merge and score.
