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
