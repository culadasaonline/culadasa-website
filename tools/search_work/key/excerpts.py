"""Builds the grading batches: for every (question, video, second) in places.json not yet graded, the transcript from
that second for about 330 words. Ids are shuffled so a grader cannot tell which setting offered a place."""
import json, sys, random, pathlib, bisect
S = pathlib.Path(__file__).parent; R = pathlib.Path(__file__).resolve().parents[3]
tr = {v['id']: v for v in json.loads((R / 'redesign-2/data/transcripts.json').read_text())['videos']}
key = json.loads((R / 'tools/data/search_key.json').read_text())
d = json.loads((S / sys.argv[1]).read_text()); rnd = sys.argv[2]; nb = int(sys.argv[3])
done = {(q, j['vid'], j['t']) for q, js in key['judged'].items() for j in js}
near = lambda q, vid, t: any(a == q and b == vid and abs(c - t) <= 15 for a, b, c in done)
pool = sorted({(q, x['vid'], x['t']) for res in d.values() for q, gs in res.items() for xs in gs.values() for x in xs if x['vid'] and not near(q, x['vid'], x['t'])})
def excerpt(vid, t):
    v = tr[vid]; secs = [m[1] for m in v['marks']]
    # the caption line in force at t; a play point sits inside a line, so start at its own position when it is one
    pos = next((c[3] for c in v.get('ch', []) if c[2] == t and c[3] >= 0), None)
    if pos is None:
        k = max(0, bisect.bisect_right(secs, t) - 1); pos = v['marks'][k][0]
    return ' '.join(v['text'][pos:pos + 4000].split()[:330])
random.seed(7); random.shuffle(pool)
items = [{'id': f'{rnd}{i:04d}', 'question': q, 'video': tr[vid]['title'], 'passage': excerpt(vid, t)} for i, (q, vid, t) in enumerate(pool)]
ids = {it['id']: [q, vid, t] for it, (q, vid, t) in zip(items, pool)}
(S / f'ids-{rnd}.json').write_text(json.dumps(ids))
qs = sorted({q for q, _, _ in pool}); per = -(-len(qs) // nb)
for b in range(nb):
    mine = set(qs[b * per:(b + 1) * per]); its = sorted([it for it in items if it['question'] in mine], key=lambda x: (x['question'], x['id']))
    out = [f"{len(its)} passages. Grade every one.\n"]
    for it in its:
        out.append(f"=== {it['id']} ===\nQUESTION: {it['question']}\nVIDEO: {it['video']}\nPASSAGE (from where play would start): {it['passage']}\n")
    (S / f'batch-{rnd}-{b + 1}.txt').write_text('\n'.join(out)); print(b + 1, len(its), sum(len(x.split()) for x in out))
print(len(items), 'places to grade')
