"""Choose the video to start with for a topic or a stage from the chapters (D, 29 Dec 2026). See docs/CHAPTERS.md.

Used by tools/build_topic_pages.py and tools/build_stages.py. The rule, in plain words: of the chapters tagged with the
topic (or stage) that last at least two minutes and are not housekeeping, prefer the one where he names the topic in the
most minutes; a chapter whose label names the topic, a video whose title names it, and a chapter about nothing else each
count extra. A tie goes to the longer chapter. The first choice starts the page; the next two, from other videos, are
offered as other places to start. The teachers choose in the end.

From 30 Dec 2026 the chapters carry three readings (tools/chapters_merge.py). Two of them tagged every chapter without
seeing the first, and said for each chapter which topics are its main subject and for which it is a good first thing
to hear. The rule uses both: only chapters that both of those readings call mainly about the topic are considered, and
each reading that judged the chapter a good first thing to hear counts extra. When fewer than three videos have such a
chapter, chapters that one reading calls mainly about the topic are added, and then any chapter tagged with it.
The minutes in which he names the topic are counted from the chapter's start to the end of the unbroken run of chapters
on the topic, the same stretch the page gives as how long he stays. A chapter that continues the one before it (cont) is
never where someone is sent to start. Where two videos hold the same recording, only the first is offered.
"""
import os, json, html, pathlib, unicodedata

D = pathlib.Path(__file__).resolve().parent.parent / 'redesign' / 'data'
MIN_SECONDS = 120    # a chapter shorter than this is not offered as a place to start
LABEL_BONUS = 2      # the chapter's label names the topic
TITLE_BONUS = 2      # the video's title names the topic
ONLY_BONUS = 1       # the topic is the chapter's only topic tag (or the stage its only stage tag)
ENTRY_BONUS = 2      # for each of the two later readings that judged the chapter a good first thing to hear on it
CHOICES = 3
SAME = 0.6           # two openings sharing this share of their words are the same recording; only the first is offered


def fold(s):
    return ''.join(c for c in unicodedata.normalize('NFD', html.unescape(s).lower()) if not unicodedata.combining(c))


_CH = None


def chapters():
    global _CH
    if _CH is None:
        f = D / 'chapters.json'
        _CH = json.loads(f.read_text())['videos'] if f.exists() else {}
    return _CH


_WORDS = None


def opening(vid, start):
    """The words he says in the first minute and a half from start, to tell when two videos hold the same recording."""
    global _WORDS
    if _WORDS is None:
        import build_chapters as bc
        _WORDS = {v['id']: bc.lines_of(v) for v in bc.videos()}
    return set(' '.join(w for s, w in _WORDS.get(vid, []) if start <= s < start + 90).lower().split())


def touches(c, key, val):
    """The chapter is tagged with the topic (or stage) and is not housekeeping."""
    return c['kind'] != 'housekeeping' and val in c[key]


def stays_on(c, key, val):
    """The chapter is tagged with the topic (or stage), and at least one of the two later readings called it a main
    subject of the chapter (30 Dec 2026)."""
    mk = 'main' if key == 'topics' else 'stages_main'
    return touches(c, key, val) and (val in c.get(mk, []) or val in c.get(mk + '_one', []))


def run(chs, c, key, val):
    """The first and last chapters of the stretch on the topic (or stage) that c is part of: the unbroken run of
    chapters tagged with it, cut back at each end to a chapter of which it is a main subject. A chapter in the middle
    that only touches the topic does not end the stretch; one at either end is left off (30 Dec 2026)."""
    i = a = b = chs.index(c)
    while a > 0 and touches(chs[a - 1], key, val):
        a -= 1
    while b < len(chs) - 1 and touches(chs[b + 1], key, val):
        b += 1
    while a < i and not stays_on(chs[a], key, val):
        a += 1
    while b > i and not stays_on(chs[b], key, val):
        b -= 1
    return chs[a], chs[b]


def pick(key, val, times, names, title_of):
    """key: 'topics' or 'stages'; val: the slug or stage number; times: video id -> the seconds at which the topic is
    named; names: a compiled pattern that finds the topic's name in folded text; title_of: video id -> title.
    Returns up to CHOICES places to start, best first, each from a different video."""
    cands = []
    mk, name = ('main', val) if key == 'topics' else ('stages_main', f'stage-{val}')
    for vid, chs in chapters().items():
        ts = times.get(vid, [])
        for c in chs:
            if c['kind'] == 'housekeeping' or val not in c[key] or c['e'] - c['s'] < MIN_SECONDS or c.get('cont'):
                continue
            end = run(chs, c, key, val)[1]['e']                                    # he may go on with it in the next chapters
            named = len({(t - c['s']) // 60 for t in ts if c['s'] <= t < end})       # minutes in which it is named, to the end of that run
            entry = 2 if name in c.get('entry', []) else 1 if name in c.get('entry_one', []) else 0
            score = (named + (LABEL_BONUS if names.search(fold(c['label'])) else 0)
                     + (TITLE_BONUS if names.search(fold(title_of(vid))) else 0) + (ONLY_BONUS if len(c[key]) == 1 else 0)
                     + ENTRY_BONUS * entry)
            tier = 2 if val in c.get(mk, []) else 1 if val in c.get(mk + '_one', []) else 0     # how many call it the main subject
            cands.append((score, c['e'] - c['s'], vid, c, named, tier))
    for least in (2, 1, 0):
        pool = [x for x in cands if x[5] >= least]
        if len({x[2] for x in pool}) >= CHOICES:
            break
    pool.sort(key=lambda x: (x[0], x[1]), reverse=True)
    if os.environ.get('PICK_SHOW'):          # PICK_SHOW=1 python3 tools/build_topic_pages.py prints the leading candidates
        print(f'{val}: chapters considered {len(pool)} (called the main subject by at least {least} of the two later readings)')
        for score, secs, vid, c, named, tier in pool[:7]:
            print(f"   {score:3} = named {named} min, label {names.search(fold(c['label'])) is not None}, title "
                  f"{names.search(fold(title_of(vid))) is not None}, only {len(c[key]) == 1}, first-thing {name in c.get('entry', [])}/"
                  f"{name in c.get('entry_one', [])} | {secs // 60} min | {vid} {c['s'] // 60}:{c['s'] % 60:02d} {c['label'][:60]}")
    cands = [x[:5] for x in pool]
    out, seen, said = [], set(), []
    for score, secs, vid, c, named in cands:
        if vid in seen:
            continue
        words = opening(vid, c['s'])
        if any(len(words & w) >= SAME * len(words | w) for w in said):     # the same recording published as another video
            continue
        seen.add(vid)
        said.append(words)
        # He often goes on with the subject in the chapters either side (30 Dec 2026, found by reading the transcripts
        # round the chosen chapters). How long he stays is measured to the end of that run of chapters. A video whose
        # title names the topic is about it throughout, so it starts where the run starts, not at a chapter in its middle.
        first, last = run(chapters()[vid], c, key, val)
        # It starts at the chapter's play point: the words at which he begins the question or the subject, after any
        # music, greetings or the end of the previous answer (D, 30 Dec 2026; tools/chapters_play.py).
        at = first if names.search(fold(title_of(vid))) else c
        start = at.get('p', at['s'])
        out.append({'id': vid, 'title': title_of(vid), 'start': start, 'end': last['e'], 'mins': max(1, round((last['e'] - start) / 60)),
                    'named': named, 'score': score})
        if len(out) == CHOICES:
            break
    return out
