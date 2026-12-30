"""Runs settings through tools/search_score.js places and reports, for the subject match alone and for the page's top
results, how often a right place comes first / in the first three; by set of questions."""
import json, subprocess, sys, itertools, pathlib
S = pathlib.Path(__file__).parent; R = pathlib.Path(__file__).resolve().parents[3]
key = json.loads((R / 'tools/data/search_key.json').read_text()); sets = {x['q']: x['set'] for x in key['questions']}
def g(q, x):
    js = [j for j in key['judged'].get(q, []) if j['vid'] == x['vid'] and abs(j['t'] - x['t']) <= 15]
    return min(js, key=lambda j: abs(j['t'] - x['t']))['grade'] if js else None
def run(settings, tag):
    (S / f'sw-{tag}.json').write_text(json.dumps(settings))
    out = subprocess.run(['node', 'tools/search_score.js', 'places', str(S / f'sw-{tag}.json')], cwd=R, capture_output=True, text=True, timeout=3000)
    if out.returncode: print(out.stderr[-600:]); sys.exit(1)
    d = json.loads(out.stdout); (S / f'sw-{tag}-out.json').write_text(out.stdout); rows = []
    for n, r in d.items():
        row = {'name': n}
        for st in ('first', 'added'):
            qs = [q for q in r if sets[q] == st]
            sub1 = sum(1 for q in qs if r[q].get('Subject') and g(q, r[q]['Subject'][0]) == 2)
            sub3 = sum(1 for q in qs if any(g(q, x) == 2 for x in r[q].get('Subject', [])[:3]))
            subu = sum(1 for q in qs for x in r[q].get('Subject', [])[:3] if g(q, x) is None)
            tops = [[r[q][grp][0] for grp in ('Videos', 'AMA videos') if r[q][grp]] for q in qs]
            a = sum(1 for q, t in zip(qs, tops) if any(g(q, x) == 2 for x in t)); tr = sum(1 for q, t in zip(qs, tops) for x in t if g(q, x) == 2); to = sum(1 for q, t in zip(qs, tops) for x in t if g(q, x) == 0)
            in3 = sum(1 for q in qs if any(g(q, x) == 2 for grp in ('Videos', 'AMA videos') for x in r[q][grp]))
            ung = sum(1 for q in qs for grp in ('Videos', 'AMA videos') for x in r[q][grp] if g(q, x) is None)
            row[st] = f"subj {sub1:2}/{sub3:2} u{subu:<2} | page aTop {a:2} topsRight {tr:2} off {to:2} in3 {in3:2} u{ung}"
        rows.append(row)
    for row in rows: print(f"{row['name']:34} FIRST(30) {row['first']}   ADDED(22) {row['added']}")
    return d
if __name__ == '__main__':
    settings = json.loads(sys.argv[2]) if len(sys.argv) > 2 else None
    run(settings, sys.argv[1])
