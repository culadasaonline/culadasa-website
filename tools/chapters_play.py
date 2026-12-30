"""Where to press play in each chapter (D, 30 Dec 2026): the exact words at which he begins the question or the subject,
so that a link into a video does not open on music, greetings or the end of the previous answer. See docs/CHAPTERS.md.

  python3 tools/chapters_play.py prepare <folder>          the chapter openings, in batches, for the readers
  python3 tools/chapters_play.py check <folder> <reading>  are a reading's answers complete and findable in the text
  python3 tools/chapters_play.py merge <folder> a b        compare two readings; write tools/data/chapters_play.json
                                                           and list the chapters on which they differ
Readers follow tools/chapters_play_brief.md and write <folder>/<reading>-NN.json.
"""
import json, re, sys, pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import build_chapters as bc

ROOT = bc.ROOT
OUT = ROOT / 'tools' / 'data' / 'chapters_play.json'
DECIDED = ROOT / 'tools' / 'data' / 'chapters_play_decisions.json'   # the differences, each read by hand
BATCH = 90        # chapters to a reader
AFTER = 180       # seconds of the chapter given to the reader
NEAR = 12         # words: two readings this close name the same play point


def windows():
    """Every chapter that is not housekeeping: id, kind, label, and the text before and from its start, with the
    position of each in the video's transcript."""
    out = []
    for v in bc.videos():
        f = bc.SRC / f"{v['id']}.json"
        if not f.exists():
            continue
        marks, text = v['marks'], v['text']
        for n, c in enumerate(json.loads(f.read_text()), 1):
            if c['kind'] == 'housekeeping':
                continue
            s = bc.sec(c['start'])
            i = max((k for k, m in enumerate(marks) if m[1] <= s), default=0)
            a = marks[i][0] if i else 0
            b0 = marks[i - 1][0] if i > 0 else a
            j = next((k for k, m in enumerate(marks) if m[1] >= min(s + AFTER, bc.sec(c['end']) + 15)), len(marks))
            e = marks[j][0] if j < len(marks) else len(text)
            out.append({'id': f"{v['id']}#{n}", 'vid': v['id'], 'n': n, 'kind': c['kind'], 'label': c.get('label', ''),
                        'from': b0, 'at': a, 'to': e, 'start': s})
    return out


def norm(s):
    return re.sub(r'\s+', ' ', s).strip().lower()


def find(text, w, words):
    """Position in the transcript of the reader's words within the chapter's window, or None."""
    span = text[w['from']:w['to']]
    low = span.lower()
    q = norm(words)
    for k in (7, 6, 5, 4):                      # all seven words, then fewer, in case the last ones were miscopied
        part = ' '.join(q.split()[:k])
        if len(part.split()) < min(k, 4):
            continue
        m = re.search(r'(?<![\w’\'])' + r'\s+'.join(re.escape(x) for x in part.split()), low)
        if m:
            return w['from'] + m.start()
    return None


def seconds(v, pos):
    """The time at a position in the text, measured between the caption marks on either side of it."""
    marks = v['marks']
    i = max((k for k, m in enumerate(marks) if m[0] <= pos), default=0)
    p0, t0 = marks[i]
    if i + 1 < len(marks):
        p1, t1 = marks[i + 1]
        return t0 + (pos - p0) / max(1, p1 - p0) * min(t1 - t0, 20)
    return t0


def read(folder, reading):
    got = {}
    for f in sorted(pathlib.Path(folder).glob(f'{reading}-*.json')):
        for r in json.loads(f.read_text()):
            got[r['id']] = r
    return got


def main():
    cmd = sys.argv[1]
    ws = windows()
    vids = {v['id']: v for v in bc.videos()}
    if cmd == 'prepare':
        folder = pathlib.Path(sys.argv[2]); folder.mkdir(parents=True, exist_ok=True)
        batches, cur = [], []
        for w in ws:                               # whole videos to a batch
            if cur and len(cur) >= BATCH and w['vid'] != cur[-1]['vid']:
                batches.append(cur); cur = []
            cur.append(w)
        if cur:
            batches.append(cur)
        for k, b in enumerate(batches, 1):
            lines = []
            for w in b:
                t = vids[w['vid']]['text']
                lines += [f"### {w['id']} | {w['kind']} | {w['label']}",
                          '(before) ' + t[w['from']:w['at']].strip(), '(starts) ' + t[w['at']:w['to']].strip(), '']
            (folder / f'batch-{k:02d}.txt').write_text('\n'.join(lines))
        print(f'{len(ws)} chapters in {len(batches)} batches:', [len(b) for b in batches])
    elif cmd == 'check':
        got = read(sys.argv[2], sys.argv[3])
        missing = [w['id'] for w in ws if w['id'] not in got]
        lost = [w['id'] for w in ws if w['id'] in got and find(vids[w['vid']]['text'], w, got[w['id']]['words']) is None]
        print(f'{len(ws)} chapters; answered {len(ws) - len(missing)}; missing {len(missing)}; words not found {len(lost)}')
        for i in missing[:20] + lost[:40]:
            print('  ', i, '' if i in missing else repr(got[i]['words']))
    elif cmd == 'merge':
        a, b = read(sys.argv[2], sys.argv[3]), read(sys.argv[2], sys.argv[4])
        decided = json.loads(DECIDED.read_text()) if DECIDED.exists() else {}
        out, differ, same = {}, [], 0
        for w in ws:
            v = vids[w['vid']]; t = v['text']
            pa = find(t, w, a[w['id']]['words']) if w['id'] in a else None
            pb = find(t, w, b[w['id']]['words']) if w['id'] in b else None
            d = decided.get(w['id'])
            if d:
                pos = find(t, w, d['words'])
                assert pos is not None, (w['id'], d['words'])
                by = 'hand'
            elif pa is not None and pb is not None and len(t[min(pa, pb):max(pa, pb)].split()) <= NEAR:
                pos, by, same = max(pa, pb), 'both', same + 1
            else:
                differ.append((w, pa, pb)); continue
            out.setdefault(w['vid'], {})[str(w['n'])] = {'pos': pos, 'words': ' '.join(t[pos:pos + 80].split()[:7]),
                                                        'est': round(seconds(v, pos), 1), 'chapter': w['start'], 'by': by}
        OUT.write_text(json.dumps(out, ensure_ascii=False, indent=0))
        print(f'{len(ws)} chapters; the two readings agree on {same}; decided by hand {sum(1 for w in ws if w["id"] in decided)}; still differing {len(differ)}')
        if len(sys.argv) > 5:
            with open(sys.argv[5], 'w') as f:
                for w, pa, pb in differ:
                    t = vids[w['vid']]['text']
                    span = t[w['from']:w['to']]
                    def mark(p, tag):
                        return '' if p is None else f'{tag}@{len(t[w["at"]:p].split()) if p >= w["at"] else -len(t[p:w["at"]].split())}w: ' + ' '.join(t[p:p + 90].split()[:9])
                    f.write(f"### {w['id']} | {w['kind']} | {w['label']}\n  A {mark(pa, 'A') or a.get(w['id'], {}).get('words')} | skips: {a.get(w['id'], {}).get('skips')}\n"
                            f"  B {mark(pb, 'B') or b.get(w['id'], {}).get('words')} | skips: {b.get(w['id'], {}).get('skips')}\n"
                            f"  (before) {t[w['from']:w['at']].strip()}\n  (starts) {' '.join(t[w['at']:w['to']].split()[:230])}\n\n")


if __name__ == '__main__':
    main()
