"""Choose the video to start with for a topic or a stage from the chapters (D, 29 Dec 2026). See docs/CHAPTERS.md.

Used by tools/build_topic_pages.py and tools/build_stages.py. The rule, in plain words: of the chapters tagged with the
topic (or stage) that last at least two minutes and are not housekeeping, prefer the one where he names the topic in the
most minutes; a chapter whose label names the topic, a video whose title names it, and a chapter about nothing else each
count extra. A tie goes to the longer chapter. The first choice starts the page; the next two, from other videos, are
offered as other places to start. The teachers choose in the end.
"""
import json, html, pathlib, unicodedata

D = pathlib.Path(__file__).resolve().parent.parent / 'redesign' / 'data'
MIN_SECONDS = 120    # a chapter shorter than this is not offered as a place to start
LABEL_BONUS = 2      # the chapter's label names the topic
TITLE_BONUS = 2      # the video's title names the topic
ONLY_BONUS = 1       # the topic is the chapter's only topic tag (or the stage its only stage tag)
CHOICES = 3


def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFD', html.unescape(s).lower()) if not unicodedata.combining(c))


_CH = None


def chapters():
    global _CH
    if _CH is None:
        f = D / 'chapters.json'
        _CH = json.loads(f.read_text())['videos'] if f.exists() else {}
    return _CH


def run(chs, c, key, val):
    """The first and last chapters of the unbroken run of chapters on the topic (or stage) that c is part of."""
    i = a = b = chs.index(c)
    on = lambda x: x['kind'] != 'housekeeping' and val in x[key]
    while a > 0 and on(chs[a - 1]):
        a -= 1
    while b < len(chs) - 1 and on(chs[b + 1]):
        b += 1
    return chs[a], chs[b]


def pick(key, val, times, names, title_of):
    """key: 'topics' or 'stages'; val: the slug or stage number; times: video id -> the seconds at which the topic is
    named; names: a compiled pattern that finds the topic's name in folded text; title_of: video id -> title.
    Returns up to CHOICES places to start, best first, each from a different video."""
    cands = []
    for vid, chs in chapters().items():
        ts = times.get(vid, [])
        for c in chs:
            if c['kind'] == 'housekeeping' or val not in c[key] or c['e'] - c['s'] < MIN_SECONDS:
                continue
            named = len({(t - c['s']) // 60 for t in ts if c['s'] <= t < c['e']})    # minutes in which it is named
            score = (named + (LABEL_BONUS if names.search(fold(c['label'])) else 0)
                     + (TITLE_BONUS if names.search(fold(title_of(vid))) else 0) + (ONLY_BONUS if len(c[key]) == 1 else 0))
            cands.append((score, c['e'] - c['s'], vid, c, named))
    cands.sort(key=lambda x: (x[0], x[1]), reverse=True)
    out, seen = [], set()
    for score, secs, vid, c, named in cands:
        if vid in seen:
            continue
        seen.add(vid)
        # He often goes on with the subject in the chapters either side (30 Dec 2026, found by reading the transcripts
        # round the chosen chapters). How long he stays is measured to the end of that run of chapters. A video whose
        # title names the topic is about it throughout, so it starts where the run starts, not at a chapter in its middle.
        first, last = run(chapters()[vid], c, key, val)
        start = first['s'] if names.search(fold(title_of(vid))) else c['s']
        out.append({'id': vid, 'title': title_of(vid), 'start': start, 'end': last['e'], 'mins': max(1, round((last['e'] - start) / 60)),
                    'named': named, 'score': score})
        if len(out) == CHOICES:
            break
    return out
