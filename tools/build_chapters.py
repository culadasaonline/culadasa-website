"""Chapters by subject for every video transcript (D, 29 Dec 2026): where each subject starts and how long he stays on it.

Why: volunteers reviewing Start here and Learn reported that the suggested videos start on the topic and then move to
other material. The first rule chose a start by counting topic words; the chapters say where a subject really begins
and ends, so a start can be chosen by how long he stays on it. See docs/CHAPTERS.md.

The reading is done by a model following tools/chapters_brief.md, one transcript at a time; nothing here calls a model.

Usage:
  python3 tools/build_chapters.py prepare <folder>   write <folder>/<video id>/transcript.txt for every transcript,
                                                     each line starting with the time its words begin
  python3 tools/build_chapters.py check [video id]   check every tools/data/chapters/<video id>.json (or that one) and
                                                     list problems
  python3 tools/build_chapters.py collect            check, then write redesign/data/chapters.json

Second and third readings (D, 30 Dec 2026): two more readers, one of them a different model, each check every chapter's
start against the transcript and tag every chapter without seeing the first reader's labels or tags. They follow
tools/chapters_review_brief.md.
  python3 tools/build_chapters.py review-prepare <folder>   write <folder>/<video id>/review.txt: the transcript with a
                                                            line at each chapter's start, and nothing else of the first reading
  python3 tools/build_chapters.py review-check <r2|r3> [video id]   check every tools/data/chapters_<r2|r3>/<video id>.json
"""
import sys, json, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / 'redesign' / 'data'
SRC = ROOT / 'tools' / 'data' / 'chapters'           # what the site uses: the three readings combined by tools/chapters_merge.py
FIRST = ROOT / 'tools' / 'data' / 'chapters_r1'      # the first reading, which the later readings number their chapters by
TOPICS = ['dullness', 'mind-wandering', 'distraction', 'forgetting', 'attention-and-awareness', 'metacognition', 'mindfulness',
          'mind-system', 'unification', 'purification', 'piti', 'jhana', 'insight', 'awakening', 'dark-night', 'equanimity',
          'metta', 'craving', 'pain', 'daily-life']
KINDS = ['housekeeping', 'question_and_answer', 'teaching', 'digression']


def fmt(s):
    s = int(s)
    return f'{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}'


def sec(t):
    p = [int(x) for x in str(t).split(':')]
    while len(p) < 3:
        p.insert(0, 0)
    return p[0] * 3600 + p[1] * 60 + p[2]


def lines_of(v):
    """(seconds, words) for each caption mark; the words before the first mark join the first line."""
    out, prev = [], 0
    marks = v['marks']
    for i, (p, s) in enumerate(marks):
        e = marks[i + 1][0] if i + 1 < len(marks) else len(v['text'])
        words = html.unescape(v['text'][(0 if i == 0 else p):e]).strip()
        if out and s <= out[-1][0]:
            out[-1][1] += ' ' + words
            continue
        out.append([s, words])
    return out


def videos():
    return json.loads((D / 'transcripts.json').read_text())['videos']


def prepare(folder):
    folder = pathlib.Path(folder)
    for v in videos():
        ls = lines_of(v)
        d = folder / v['id']
        d.mkdir(parents=True, exist_ok=True)
        head = (f'TITLE: {html.unescape(v["title"])}\nDATE: {v.get("date", "")}\nFIRST MARKER: {fmt(ls[0][0])}\n'
                f'LAST MARKER: {fmt(ls[-1][0])}\nLINES: {len(ls)}\n---\n')
        (d / 'transcript.txt').write_text(head + '\n'.join(f'[{fmt(s)}] {w}' for s, w in ls) + '\n', encoding='utf-8')
    print(len(videos()), 'transcripts written to', folder)


def check(only=None):
    bad, done = [], {}
    vs = [v for v in videos() if not only or v['id'] == only]
    for v in vs:
        f = SRC / f'{v["id"]}.json'
        if not f.exists():
            bad.append((v['id'], 'missing'))
            continue
        try:
            ch = json.loads(f.read_text())
        except Exception as e:
            bad.append((v['id'], f'does not parse: {e}'))
            continue
        marks = {s for s, _ in lines_of(v)} | {0}
        last = max(marks)
        errs = []
        if not isinstance(ch, list) or not ch:
            bad.append((v['id'], 'not a list of chapters'))
            continue
        for i, c in enumerate(ch):
            miss = [k for k in ('start', 'end', 'kind', 'label', 'summary', 'topics', 'stages', 'subjects', 'confidence') if k not in c]
            if miss:
                errs.append(f'chapter {i}: no {miss}')
                continue
            a, b = sec(c['start']), sec(c['end'])
            if a not in marks or b not in marks:
                errs.append(f'chapter {i}: {c["start"]}-{c["end"]} is not on a line marker')
            if b <= a:
                errs.append(f'chapter {i}: ends before it starts')
            if i and a != sec(ch[i - 1]['end']):
                errs.append(f'chapter {i}: gap or overlap at {c["start"]}')
            if c['kind'] not in KINDS:
                errs.append(f'chapter {i}: kind {c["kind"]}')
            if [t for t in c['topics'] if t not in TOPICS]:
                errs.append(f'chapter {i}: topics {c["topics"]}')
            if [s for s in c['stages'] if s not in range(1, 11)]:
                errs.append(f'chapter {i}: stages {c["stages"]}')
        if not errs and sec(ch[0]['start']) != 0:
            errs.append(f'first chapter starts at {ch[0]["start"]}, not 0:00:00')
        if not errs and sec(ch[-1]['end']) != last:
            errs.append(f'last chapter ends at {ch[-1]["end"]}, not the last marker {fmt(last)}')
        if errs:
            bad.append((v['id'], '; '.join(errs[:4])))
        else:
            done[v['id']] = ch
    print(f'{len(done)} of {len(vs)} transcripts have valid chapters; {len(bad)} to do or fix')
    for i, why in bad:
        print(' ', i, why)
    return done, bad


def review_prepare(folder):
    folder = pathlib.Path(folder)
    n = 0
    for v in videos():
        f = FIRST / f"{v['id']}.json"
        if not f.exists():
            continue
        starts = {sec(c['start']): i + 1 for i, c in enumerate(json.loads(f.read_text()))}
        ls = lines_of(v)
        starts[ls[0][0]] = starts.pop(0, 1) if 0 in starts and ls[0][0] != 0 else starts.get(ls[0][0], 1)
        out = [f'TITLE: {html.unescape(v["title"])}', f'DATE: {v.get("date", "")}', f'LAST MARKER: {fmt(ls[-1][0])}',
               f'CHAPTERS: {len(starts)}', '---']
        for s_, w in ls:
            if s_ in starts:
                out.append(f'=== CHAPTER {starts[s_]} starts {fmt(s_ if starts[s_] > 1 else 0)} ===')
            out.append(f'[{fmt(s_)}] {w}')
        d = folder / v['id']
        d.mkdir(parents=True, exist_ok=True)
        (d / 'review.txt').write_text('\n'.join(out) + '\n', encoding='utf-8')
        assert sum(1 for x in out if x.startswith('=== CHAPTER')) == len(json.loads(f.read_text())), v['id']
        n += 1
    print(n, 'review files written to', folder)


def review_check(which, only=None):
    """Problems in a second or third reading, by video id. Empty when all are valid."""
    src = ROOT / 'tools' / 'data' / f'chapters_{which}'
    bad, done = {}, 0
    for v in videos():
        if only and v['id'] != only:
            continue
        first = json.loads((FIRST / f"{v['id']}.json").read_text())
        f = src / f"{v['id']}.json"
        if not f.exists():
            bad[v['id']] = ['missing']
            continue
        errs = []
        try:
            r = json.loads(f.read_text())
        except Exception as e:
            bad[v['id']] = [f'does not parse: {e}']
            continue
        marks = {s for s, _ in lines_of(v)} | {0}
        if [c.get('n') for c in r] != list(range(1, len(first) + 1)):
            errs.append(f'chapters numbered {[c.get("n") for c in r][:6]}…, expected 1 to {len(first)}')
        for c in r:
            n = c.get('n')
            for k in ('start', 'splits', 'kind', 'main', 'also', 'stages_main', 'stages_also', 'entry'):
                if k not in c:
                    errs.append(f'{n}: no {k}')
            if c.get('start') not in ('ok', 'move', 'none'):
                errs.append(f'{n}: start {c.get("start")!r}')
            if c.get('start') == 'move' and (not c.get('start_at') or sec(c['start_at']) not in marks):
                errs.append(f'{n}: start_at {c.get("start_at")!r} is not a marker')
            for sp in c.get('splits') or []:
                if not isinstance(sp, dict) or sec(sp.get('at', '0')) not in marks:
                    errs.append(f'{n}: split {sp!r} is not at a marker')
            if c.get('kind') not in KINDS:
                errs.append(f'{n}: kind {c.get("kind")!r}')
            for k in ('main', 'also'):
                errs += [f'{n}: {k} {t!r}' for t in c.get(k) or [] if t not in TOPICS]
            for k in ('stages_main', 'stages_also'):
                errs += [f'{n}: {k} {t!r}' for t in c.get(k) or [] if t not in range(1, 11)]
            ok_entry = set(c.get('main') or []) | {f'stage-{x}' for x in c.get('stages_main') or []}
            errs += [f'{n}: entry {t!r} is not one of its main topics or stages' for t in c.get('entry') or [] if t not in ok_entry]
        if errs:
            bad[v['id']] = errs
        else:
            done += 1
    return bad, done


PLAY = ROOT / 'tools' / 'data' / 'chapters_play.json'   # where to press play in each chapter (tools/chapters_play.py)
PLAY_EARLY = 1      # seconds before his first word, when its exact time is known (tools/chapters_play_times.py)
PLAY_EARLY_EST = 2  # seconds before the estimated moment, when it is not


def play_points():
    """video id -> chapter number -> the second at which to start playing: the words at which he begins the question or
    the subject (D, 30 Dec 2026). Housekeeping chapters have none. A player starts on a whole second, so with the
    exact time ("at") play starts between one and two seconds before his first word."""
    if not PLAY.exists():
        return {}
    start = lambda x: max(0, int(x['at'] - PLAY_EARLY)) if 'at' in x else max(0, int(x['est'] - PLAY_EARLY_EST))
    return {vid: {int(n): start(x) for n, x in chs.items()} for vid, chs in json.loads(PLAY.read_text()).items()}


def play_positions():
    """video id -> chapter number -> where in the transcript's text the play point's first word is, so that the search
    can show his words from there (30 Dec 2026)."""
    if not PLAY.exists():
        return {}
    return {vid: {int(n): x['pos'] for n, x in chs.items() if 'pos' in x} for vid, chs in json.loads(PLAY.read_text()).items()}


def collect():
    done, bad = check()
    play, ppos = play_points(), play_positions()
    out = {i: [{'s': sec(c['start']), 'e': sec(c['end']), **({'p': play[i][n]} if n in play.get(i, {}) else {}),
                **({'pos': ppos[i][n]} if n in ppos.get(i, {}) else {}),
                'kind': c['kind'], 'label': c['label'], 'summary': c['summary'],
                'topics': c['topics'], 'stages': c['stages'], 'subjects': c['subjects'], 'conf': c['confidence'],
                **{k: c[k] for k in ('main', 'main_one', 'stages_main', 'stages_main_one', 'entry', 'entry_one', 'cont') if c.get(k)},
                **({'note': c['note']} if c.get('note') else {})} for n, c in enumerate(ch, 1)] for i, ch in done.items()}
    (D / 'chapters.json').write_text(json.dumps({'videos': out}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('wrote', D / 'chapters.json', sum(len(x) for x in out.values()), 'chapters in', len(out), 'videos')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'prepare' and len(sys.argv) > 2:
        prepare(sys.argv[2])
    elif cmd == 'review-prepare' and len(sys.argv) > 2:
        review_prepare(sys.argv[2])
    elif cmd == 'review-check' and len(sys.argv) > 2:
        bad, done = review_check(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else None)
        for i, errs in bad.items():
            print(i, '; '.join(errs[:6]) + (f' … and {len(errs) - 6} more' if len(errs) > 6 else ''))
        print(done, 'valid,', len(bad), 'to fix')
    elif cmd == 'check':
        check(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == 'collect':
        collect()
    else:
        print(__doc__)
