"""Combine the three readings of the chapters into the chapters the site uses (D, 30 Dec 2026). See docs/CHAPTERS.md.

In:  tools/data/chapters_r1/   the first reading: where each chapter starts and ends, its label, summary and tags
     tools/data/chapters_r2/   the second reading and
     tools/data/chapters_r3/   the third (a different model): each checked every start and tagged every chapter
                               without seeing the first reading's labels or tags
     tools/data/chapters_boundaries.json   the decision on every boundary the second or third reading questioned, each
                                           made by reading the transcript round it
Out: tools/data/chapters/      what the site uses (python3 tools/build_chapters.py collect then writes redesign/data/chapters.json)

The rules, in plain words:
  topics, stages   a chapter keeps a tag when at least two of the three readings gave it
  kind             what at least two of the three said; if all three differ, the first reading's
  main             the topics (stages_main: the stages) that both later readings called the chapter's main subject;
                   main_one, stages_main_one: those only one of them did
  entry            the main topics, and stages written as stage-4, for which both later readings judged the chapter a
                   good first thing to hear on the subject; entry_one: only one of them did
  a reading that said a chapter does not start a new subject gave it no tags of its own, so the tags it gave the chapter
  before count for both
  cont             true when a later reading said the chapter does not start a new subject and the boundary was kept all
                   the same (a participant takes over, or a long answer takes a new turn): the chapter still counts
                   towards how long he stays on a subject, but nobody is sent to start at it
  boundaries       move: the chapter starts at the new time and the one before ends there
                   join: the chapter becomes part of the one before; each reading's tags for the two are pooled first
                   split: the chapter becomes two at the given time, each part with the tags written in the decision

Usage:
  python3 tools/chapters_merge.py          write tools/data/chapters/ and print what changed from the first reading
"""
import json, collections
import build_chapters as bc

T = bc.ROOT / 'tools' / 'data'
SETS = ('topics', 'main', 'stages', 'stages_main', 'entry')


def reading(q):
    return {'kind': q['kind'], 'topics': set(q['main'] + q['also']), 'main': set(q['main']),
            'stages': set(q['stages_main'] + q['stages_also']), 'stages_main': set(q['stages_main']), 'entry': set(q['entry'])}


def load(vid):
    first = json.loads((T / 'chapters_r1' / f'{vid}.json').read_text())
    later = {k: {c['n']: c for c in json.loads((T / f'chapters_{k}' / f'{vid}.json').read_text())} for k in ('r2', 'r3')}
    out, prev = [], {}
    for i, c in enumerate(first):
        x = {'n': i + 1, 's': bc.sec(c['start']), 'e': bc.sec(c['end']), 'r1': dict(c), 'set': {},
             'cont': i > 0 and any(later[k][i + 1]['start'] == 'none' for k in later),
             'v': {'r1': {'kind': c['kind'], 'topics': set(c['topics']), 'stages': set(c['stages'])}}}
        for k in ('r2', 'r3'):
            q = later[k][i + 1]
            own = reading(q)
            if q['start'] == 'none' and k in prev and not (own['topics'] or own['stages']):
                own = {a: (set(b) if isinstance(b, set) else b) for a, b in prev[k].items()}
            else:
                prev[k] = own
            x['v'][k] = own
        out.append(x)
    return out


def apply(chs, d):
    i = next(j for j, c in enumerate(chs) if c['n'] == d['chapter'])
    c = chs[i]
    if d['decision'] == 'move':
        c['s'] = chs[i - 1]['e'] = bc.sec(d['at'])
        c['cont'] = False                      # it now starts where the subject changes
    elif d['decision'] == 'join':
        p = chs[i - 1]
        p['e'] = c['e']
        for k in ('r1', 'r2', 'r3'):
            for a in SETS:
                if a in p['v'][k]:
                    p['v'][k][a] |= c['v'][k][a]
        p['r1']['summary'] = p['r1']['summary'] + ' ' + c['r1']['summary']
        p['r1']['subjects'] = p['r1']['subjects'] + [s for s in c['r1']['subjects'] if s not in p['r1']['subjects']]
        if d.get('label'):
            p['r1']['label'] = d['label']
        del chs[i]
    elif d['decision'] == 'split':
        t = bc.sec(d['at'])
        a = {**c, 'e': t, 'r1': dict(c['r1']), 'set': d['parts'][0]}
        b = {**c, 's': t, 'r1': dict(c['r1']), 'set': d['parts'][1], 'n': -c['n'], 'cont': False}
        chs[i:i + 1] = [a, b]


def vote(x):
    v = x['v']
    kinds = collections.Counter(v[k]['kind'] for k in v)
    kind, n = kinds.most_common(1)[0]
    c = dict(x['r1'])
    c.update(start=bc.fmt(x['s']), end=bc.fmt(x['e']), kind=kind if n >= 2 else v['r1']['kind'])
    c['topics'] = [t for t in bc.TOPICS if sum(t in v[k]['topics'] for k in v) >= 2]
    c['stages'] = [s for s in range(1, 11) if sum(s in v[k]['stages'] for k in v) >= 2]
    both = lambda key, t: (t in v['r2'][key]) + (t in v['r3'][key])
    c['main'] = [t for t in c['topics'] if both('main', t) == 2]
    c['main_one'] = [t for t in c['topics'] if both('main', t) == 1]
    c['stages_main'] = [s for s in c['stages'] if both('stages_main', s) == 2]
    c['stages_main_one'] = [s for s in c['stages'] if both('stages_main', s) == 1]
    names = c['topics'] + [f'stage-{s}' for s in c['stages']]
    c['entry'] = [t for t in names if both('entry', t) == 2]
    c['entry_one'] = [t for t in names if both('entry', t) == 1]
    if x['cont']:
        c['cont'] = True
    if x['set']:                                   # a part of a chapter split by hand: the decision gives its tags
        c.update(x['set'])
        for k, of in (('main', 'topics'), ('main_one', 'topics'), ('stages_main', 'stages'), ('stages_main_one', 'stages')):
            c[k] = [t for t in c[k] if t in c[of]]
        names = c['topics'] + [f'stage-{s}' for s in c['stages']]
        c['entry'], c['entry_one'] = [t for t in c['entry'] if t in names], [t for t in c['entry_one'] if t in names]
    return c


def main():
    decisions = collections.defaultdict(list)
    for d in json.loads((T / 'chapters_boundaries.json').read_text()):
        if d['decision'] in ('move', 'join', 'split'):
            decisions[d['video']].append(d)
    (T / 'chapters').mkdir(exist_ok=True)
    tot = collections.Counter()
    for v in bc.videos():
        vid = v['id']
        if not (T / 'chapters_r1' / f'{vid}.json').exists():
            continue
        first = json.loads((T / 'chapters_r1' / f'{vid}.json').read_text())
        chs = load(vid)
        for d in sorted(decisions.get(vid, []), key=lambda d: -d['chapter']):      # last first, so earlier chapters keep their place
            apply(chs, d)
            tot[d['decision']] += 1
        out = [vote(x) for x in chs]
        (T / 'chapters' / f'{vid}.json').write_text(json.dumps(out, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
        tot['chapters in'] += len(first)
        tot['chapters out'] += len(out)
        for key in ('topics', 'stages'):
            a = collections.Counter(t for c in first for t in c[key])
            b = collections.Counter(t for c in out for t in c[key])
            tot[f'{key} in'] += sum(a.values())
            tot[f'{key} out'] += sum(b.values())
        if len(first) == len(out):
            for c, o in zip(first, out):
                tot['kind changed'] += c['kind'] != o['kind']
                for key in ('topics', 'stages'):
                    tot[f'{key} added'] += len(set(o[key]) - set(c[key]))
                    tot[f'{key} dropped'] += len(set(c[key]) - set(o[key]))
        tot['main'] += sum(len(c['main']) for c in out)
        tot['entry'] += sum(len(c['entry']) for c in out)
        tot['entry_one'] += sum(len(c['entry_one']) for c in out)
    for k, n in tot.items():
        print(f'{k:16} {n}')


if __name__ == '__main__':
    main()
