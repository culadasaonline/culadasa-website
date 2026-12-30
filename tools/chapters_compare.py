"""Compare the three readings of the chapters (D, 30 Dec 2026). See docs/CHAPTERS.md.

Reading 1 (tools/data/chapters_r1/) divided each transcript into chapters and tagged them. Readings 2 and 3
(tools/data/chapters_r2/, chapters_r3/; the third by a different model) each checked every chapter's start against the
transcript and tagged every chapter without seeing reading 1's labels or tags.

Usage:
  python3 tools/chapters_compare.py            print how far the three agree, tag by tag, and on the boundaries
  python3 tools/chapters_compare.py flags <file>   write every boundary that reading 2 or 3 questioned, with the
                                                   transcript either side of it, for reading by hand
"""
import sys, json, collections
import build_chapters as bc

R = {k: bc.ROOT / 'tools' / 'data' / d for k, d in (('r1', 'chapters_r1'), ('r2', 'chapters_r2'), ('r3', 'chapters_r3'))}


def load():
    """video id -> list of chapters, each {'s', 'e', 'r1': {...}, 'r2': {...} or None, 'r3': {...} or None}"""
    out = {}
    for v in bc.videos():
        f1 = R['r1'] / f"{v['id']}.json"
        if not f1.exists():
            continue
        first = json.loads(f1.read_text())
        rs = {}
        for k in ('r2', 'r3'):
            f = R[k] / f"{v['id']}.json"
            rs[k] = {c['n']: c for c in json.loads(f.read_text())} if f.exists() else {}
        out[v['id']] = [{'n': i + 1, 's': bc.sec(c['start']), 'e': bc.sec(c['end']), 'r1': c,
                         'r2': rs['r2'].get(i + 1), 'r3': rs['r3'].get(i + 1)} for i, c in enumerate(first)]
    return out


def tags(c, which, key):
    """The topics (key 'topics') or stages (key 'stages') a reading gave a chapter; None if it did not read it."""
    r = c[which]
    if r is None:
        return None
    if which == 'r1':
        return set(r[key])
    return set(r['main'] + r['also']) if key == 'topics' else set(r['stages_main'] + r['stages_also'])


def kappa(rows):
    """Fleiss' kappa for rows of 0/1 ratings, three raters each: agreement beyond chance (1 = perfect, 0 = chance)."""
    n = len(rows)
    if not n:
        return float('nan')
    k = len(rows[0])
    p1 = sum(sum(r) for r in rows) / (n * k)
    pe = p1 * p1 + (1 - p1) * (1 - p1)
    po = sum((sum(r) * (sum(r) - 1) + (k - sum(r)) * (k - sum(r) - 1)) / (k * (k - 1)) for r in rows) / n
    return (po - pe) / (1 - pe) if pe < 1 else 1.0


def report():
    data = load()
    chs = [c for v in data.values() for c in v if c['r2'] and c['r3']]
    print(f"{len(data)} videos, {sum(len(v) for v in data.values())} chapters; read by all three: {len(chs)}")
    if not chs:
        return
    for key, values in (('topics', bc.TOPICS), ('stages', list(range(1, 11)))):
        print(f"\n{key}: tag | all three | two of three (who left it out) | one only (who) | kappa")
        tot = collections.Counter()
        for t in values:
            rows = [[int(t in tags(c, w, key)) for w in ('r1', 'r2', 'r3')] for c in chs]
            pat = collections.Counter(tuple(r) for r in rows if sum(r))
            three = pat[(1, 1, 1)]
            two = {w: pat[p] for w, p in (('r1', (0, 1, 1)), ('r2', (1, 0, 1)), ('r3', (1, 1, 0)))}
            one = {w: pat[p] for w, p in (('r1', (1, 0, 0)), ('r2', (0, 1, 0)), ('r3', (0, 0, 1)))}
            tot.update({'three': three, 'two': sum(two.values()), 'one': sum(one.values())})
            print(f"  {str(t):24} {three:4} | {sum(two.values()):4} (not r1 {two['r1']}, not r2 {two['r2']}, not r3 {two['r3']}) | "
                  f"{sum(one.values()):4} (r1 {one['r1']}, r2 {one['r2']}, r3 {one['r3']}) | {kappa(rows):.2f}")
        print(f"  all {key}: {tot['three']} by all three, {tot['two']} by two, {tot['one']} by one only")
    same_kind = sum(1 for c in chs if c['r1']['kind'] == c['r2']['kind'] == c['r3']['kind'])
    print(f"\nkind: all three agree on {same_kind} of {len(chs)}")
    main_same = sum(1 for c in chs if set(c['r2']['main']) == set(c['r3']['main']))
    print(f"main topics: readings 2 and 3 give the same set for {main_same} of {len(chs)}")
    b = [c for c in chs if c['n'] > 1]
    v = collections.Counter((c['r2']['start'], c['r3']['start']) for c in b)
    print(f"\nboundaries (chapter starts after the first): {len(b)}")
    for (a, d), n in sorted(v.items(), key=lambda x: -x[1]):
        print(f"  reading 2 {a:5} reading 3 {d:5} {n}")
    sp = [(len(c['r2']['splits']), len(c['r3']['splits'])) for c in chs]
    print(f"chapters where a reading found a missed change of subject: reading 2 {sum(1 for a, _ in sp if a)}, "
          f"reading 3 {sum(1 for _, d in sp if d)}, both {sum(1 for a, d in sp if a and d)}")


def flags(path):
    """Every boundary questioned by reading 2 or 3, and every split either proposed, with the transcript round it."""
    data = load()
    lines = {v['id']: bc.lines_of(v) for v in bc.videos()}
    titles = {v['id']: v['title'] for v in bc.videos()}

    def text(vid, a, b):
        return ' '.join(w for s, w in lines[vid] if a <= s < b)
    out, n = [], 0
    for vid, chs in data.items():
        for c in chs:
            if not (c['r2'] and c['r3']):
                continue
            q = {w: c[w] for w in ('r2', 'r3') if c['n'] > 1 and c[w]['start'] != 'ok'}
            if q:
                n += 1
                out.append(f"\n## {n}. {titles[vid][:60]} ({vid}) chapter {c['n']} starts {bc.fmt(c['s'])}  [r1: {c['r1']['label']}]")
                for w, r in q.items():
                    out.append(f"   {w}: {r['start']}" + (f" to {r.get('start_at')}" if r['start'] == 'move' else '') + (f"  note: {r['note']}" if r.get('note') else ''))
                ts = [bc.sec(r['start_at']) for r in q.values() if r['start'] == 'move' and r.get('start_at')]
                lo, hi = min(ts + [c['s']]) - 40, max(ts + [c['s']]) + 50
                out.append('   ' + ' '.join(f"[{bc.fmt(s)}]{' <<MARKED>>' if s == c['s'] else ''}{' <<PROPOSED>>' if s in ts else ''} {w}" for s, w in lines[vid] if lo <= s < hi))
            for w in ('r2', 'r3'):
                for sp in c[w]['splits']:
                    n += 1
                    t = bc.sec(sp['at'])
                    out.append(f"\n## {n}. {titles[vid][:60]} ({vid}) SPLIT proposed by {w} inside chapter {c['n']} ({bc.fmt(c['s'])}–{bc.fmt(c['e'])}) at {sp['at']}: {sp.get('why', '')}  [r1: {c['r1']['label']}]")
                    out.append('   ' + ' '.join(f"[{bc.fmt(s)}]{' <<PROPOSED>>' if s == t else ''} {w_}" for s, w_ in lines[vid] if t - 40 <= s < t + 50))
    open(path, 'w', encoding='utf-8').write('\n'.join(out) + '\n')
    print(n, 'questions written to', path)


if __name__ == '__main__':
    if len(sys.argv) > 2 and sys.argv[1] == 'flags':
        flags(sys.argv[2])
    else:
        report()
