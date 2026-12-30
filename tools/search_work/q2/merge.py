"""Merges the readers' out-NN.json into tools/data/chapters_questions.json: {video id: {chapter number: [searches]}}."""
import json, pathlib, re
S = pathlib.Path(__file__).resolve().parent; R = S.parents[2]
d = {}
for f in sorted(S.glob('out-*.json')): d.update(json.loads(f.read_text()))
ch = json.loads((R / 'redesign/data/chapters.json').read_text())['videos']
want = {f'{v}#{n}' for v, cs in ch.items() for n, c in enumerate(cs, 1) if c['kind'] != 'housekeeping'}
print(len(want - set(d)), 'missing;', len(set(d) - want), 'unknown')
out = {}
for k in sorted(want & set(d)):
    v, n = k.split('#'); out.setdefault(v, {})[n] = [re.sub(r'\s+', ' ', q).strip().lower() for q in d[k] if isinstance(q, str) and q.strip()]
(R / 'tools/data/chapters_questions.json').write_text(json.dumps(out, ensure_ascii=False, indent=0) + '\n')
import collections
print(sum(len(q) for v in out.values() for q in v.values()), 'searches;', sorted(collections.Counter(len(q) for v in out.values() for q in v.values()).items()))
