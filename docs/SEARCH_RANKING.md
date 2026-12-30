# How the site search ranks results

Decided by the owner on 29 Nov 2026, replacing the rule of 24 Nov ("rank by how often a source mentions the word, no other rules"). Code: `rank()` in `redesign/assets/topics.js`.

## In plain words

Results stay grouped by kind: videos, AMA videos, writings, audio, then the book. Within each kind, the most relevant and useful come first:

1. **Mentions count, but each further one counts for less.** The 2nd mention adds a lot, the 20th very little, so a source that keeps repeating a word does not run away with the top place.
2. **Long sources are counted down a little.** A two-hour recording is compared with the average length of its kind, so it does not win just by being long. The adjustment is gentle (b = 0.4) so that a short clip with one passing mention does not jump ahead of talks that discuss the subject.
3. **Title or question matches count three times.** If the searched words are in the source's title, or in a question someone asked in an AMA video, its score is multiplied by 3: the source is about the subject, or someone asked about it directly.
4. **Pinned results first.** Results the teachers pin (`window.CULADASA_PINS`, by link or title) go to the top. None are pinned yet.

The displayed count is still the number of mentions.

## The formula

For each result, with n = its mentions, len = its length in characters, avg = the average length of the results of its kind in this search:

```
score = n × (k + 1) / (n + k × (1 − b + b × len / avg))      k = 1.2, b = 0.4
score = score × 3        if the words are in the title or in an AMA question
score = score × (1 + min(m, 10) / 10)     for a video, if m ≥ 2 (from 29 Dec 2026, below)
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
