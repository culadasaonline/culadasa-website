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
"""
import sys, json, html, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / 'redesign' / 'data'
SRC = ROOT / 'tools' / 'data' / 'chapters'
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


def collect():
    done, bad = check()
    out = {i: [{'s': sec(c['start']), 'e': sec(c['end']), 'kind': c['kind'], 'label': c['label'], 'summary': c['summary'],
                'topics': c['topics'], 'stages': c['stages'], 'subjects': c['subjects'], 'conf': c['confidence'],
                **({'note': c['note']} if c.get('note') else {})} for c in ch] for i, ch in done.items()}
    (D / 'chapters.json').write_text(json.dumps({'videos': out}, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    print('wrote', D / 'chapters.json', sum(len(x) for x in out.values()), 'chapters in', len(out), 'videos')


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'prepare' and len(sys.argv) > 2:
        prepare(sys.argv[2])
    elif cmd == 'check':
        check(sys.argv[2] if len(sys.argv) > 2 else None)
    elif cmd == 'collect':
        collect()
    else:
        print(__doc__)
