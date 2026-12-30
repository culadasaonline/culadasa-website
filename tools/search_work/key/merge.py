"""Merges the two readers' grades for a round into tools/data/search_key.json. A place's grade is the lower of the two."""
import json, sys, pathlib, collections
S = pathlib.Path(__file__).parent; R = pathlib.Path(__file__).resolve().parents[3]; rnd = sys.argv[1]
ids = json.loads((S / f'ids-{rnd}.json').read_text()); A, B = {}, {}
for f in sorted(S.glob(f'grades-{rnd}-*-A.json')): A.update(json.loads(f.read_text()))
for f in sorted(S.glob(f'grades-{rnd}-*-B.json')): B.update(json.loads(f.read_text()))
miss = [i for i in ids if i not in A or i not in B]; print(len(ids), 'places;', len(A), len(B), 'graded; missing', len(miss), miss[:5])
g = lambda x: int(x[0] if isinstance(x, list) else x)
pairs = [(g(A[i]), g(B[i])) for i in ids if i in A and i in B]
tab = collections.Counter(pairs); print('A\\B', {k: tab[k] for k in sorted(tab)})
n = len(pairs); po = sum(a == b for a, b in pairs) / n
pa = collections.Counter(a for a, _ in pairs); pb = collections.Counter(b for _, b in pairs)
pe = sum(pa[k] * pb[k] for k in range(3)) / n / n; print('same grade', sum(a == b for a, b in pairs), 'of', n, 'kappa', round((po - pe) / (1 - pe), 2))
w = lambda a, b: 1 - abs(a - b) / 2
pow_ = sum(w(a, b) for a, b in pairs) / n; pew = sum(pa[i] * pb[j] * w(i, j) for i in range(3) for j in range(3)) / n / n; print('weighted kappa', round((pow_ - pew) / (1 - pew), 2))
print('both 2:', tab[(2, 2)], '| one says 2, other 0:', tab[(2, 0)] + tab[(0, 2)])
if len(sys.argv) > 2 and sys.argv[2] == 'write' and not miss:
    key = json.loads((R / 'tools/data/search_key.json').read_text())
    for i, (q, vid, t) in ids.items():
        key['judged'].setdefault(q, []).append({'vid': vid, 't': t, 'grade': min(g(A[i]), g(B[i])), 'a': g(A[i]), 'b': g(B[i])})
    for q in key['judged']: key['judged'][q].sort(key=lambda x: (x['vid'], x['t']))
    (R / 'tools/data/search_key.json').write_text(json.dumps(key, ensure_ascii=False, indent=1) + '\n'); print('written', sum(len(v) for v in key['judged'].values()))
