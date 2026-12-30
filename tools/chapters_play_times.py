"""The exact second of every play point, from the time YouTube's captions give each word (D, 30 Dec 2026).

Usage:  python3 tools/chapters_play_times.py <folder of .vtt caption files>          write the times
        python3 tools/chapters_play_times.py <folder of .vtt caption files> check    only report

tools/chapters_play.py finds the words at which he begins a question or a subject, and estimates their second from
the transcript's time stamps, which are about 11 seconds apart. The caption files the transcripts were made from
(docs/TRANSCRIPTS.md) carry a time for every word. This script reads the same "en-orig" file per video that
tools/build_transcripts.py reads, rebuilds the transcript word by word with each word's time, checks that the words
are the transcript's words, and writes into tools/data/chapters_play.json, for every play point:

  at     the second at which its first word is said (to a hundredth)
  after  the seconds of silence, music or noise before that word, since the word before it ended being timed

The caption files are data and are kept outside this repository (the maintainers' folder "captions"); a file may be
named as downloaded ("<date> <video id> <title>.en-orig.vtt") or "<video id>.vtt".
"""
import re, sys, json, glob, os, pathlib, difflib, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from caption_corrections import fix

ROOT = pathlib.Path(__file__).resolve().parent.parent
PLAY = ROOT / 'tools' / 'data' / 'chapters_play.json'
STAMP = re.compile(r'<(\d\d:\d\d:\d\d\.\d+)>')


def secs(ts):
    h, m, s = ts.split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)


def timed_lines(path):
    """[(line as build_transcripts.py reads it, [(second, word), …])] for each new caption line, in order. The same
    cues are kept and dropped as in lines_of() there, so the lines are the transcript's lines."""
    raw = open(path, encoding='utf-8').read()
    rolling = '<c>' in raw
    out, last = [], ''
    for blk in raw.split('\n\n'):
        m = re.search(r'(\d\d:\d\d:\d\d\.\d+) --> (\d\d:\d\d:\d\d\.\d+)', blk)
        if not m:
            continue
        start, end = secs(m.group(1)), secs(m.group(2))
        rows = [l for l in blk.split('\n') if '-->' not in l and not l.startswith(('Kind:', 'Language:', 'WEBVTT'))]
        text = [re.sub(r'<[^>]+>', '', l).strip() for l in rows]
        if rolling:
            if end - start < 0.05 or not text or not text[-1]:
                continue
            rows, text = [rows[-1]], [text[-1]]
        for row, t in zip(rows, text):
            if not t or t == last:
                continue
            last = t
            words = []
            if STAMP.search(row):
                # "you<00:00:08.120><c> see</c>…": the words before the first stamp start with the cue, each stamp
                # times the words after it
                parts = STAMP.split(re.sub(r'</?c[^>]*>', '', row))
                for k in range(0, len(parts), 2):
                    at = start if k == 0 else secs(parts[k - 1])
                    words += [(at, w) for w in re.sub(r'<[^>]+>', '', parts[k]).split()]
            else:
                # a line without word times: spread its words evenly over the cue
                ws = t.split()
                words = [(start + (end - start) * i / len(ws), w) for i, w in enumerate(ws)]
            if [w for _, w in words] != t.split():
                raise SystemExit(f'{path}: the timed words are not the line: {t!r}')
            out.append((t, words))
    return out


def timed_words(path):
    """[(second, word)] for the whole transcript after the Pāli corrections, which can change the number of words in a
    line ("sati some vagina" becomes "sati sampajañña"): a corrected line's words take the times of the heard words
    at the same share of the way through the line."""
    out = []
    for t, words in timed_lines(path):
        fixed = fix(t).split()
        if len(fixed) == len(words):
            out += [(at, w) for (at, _), w in zip(words, fixed)]
        else:
            out += [(words[min(len(words) - 1, i * len(words) // len(fixed))][0], w) for i, w in enumerate(fixed)]
    return out


def word_times(tw, text):
    """The second of each word of the transcript's text. The text is the timed words joined, except for the "John"s
    corrected to jhāna by hand; if the counts differ, the two are lined up word by word."""
    words = text.split()
    if len(words) == len(tw):
        diff = sum(1 for (_, a), b in zip(tw, words) if a != b)
        return [at for at, _ in tw], diff
    times = [None] * len(words)
    sm = difflib.SequenceMatcher(None, [w.lower() for _, w in tw], [w.lower() for w in words], autojunk=False)
    for a, b, n in sm.get_matching_blocks():
        for k in range(n):
            times[b + k] = tw[a + k][0]
    prev = 0.0
    for i, t in enumerate(times):   # a word with no partner takes the time of the word before it
        if t is None:
            times[i] = prev
        prev = times[i]
    return times, sum(1 for t in times if t is None) + abs(len(words) - len(tw))


def main():
    src, only_check = sys.argv[1], len(sys.argv) > 2 and sys.argv[2] == 'check'
    files = {}
    for f in glob.glob(os.path.join(src, '*.vtt')):
        name = os.path.basename(f)
        if name.endswith('.en-orig.vtt'):
            files[name.split(' ')[1]] = f
        elif ' ' not in name:
            files[name[:-4]] = f
    videos = {v['id']: v for v in json.loads((ROOT / 'redesign/data/transcripts.json').read_text())['videos']}
    play = json.loads(PLAY.read_text())
    missing, changed, gaps, n = [], 0, [], 0
    for vid, chs in play.items():
        if vid not in files:
            missing.append(vid)
            continue
        v = videos[vid]
        times, diff = word_times(timed_words(files[vid]), v['text'])
        changed += diff
        # the transcript's own time stamps must agree with the word times, or the wrong file was read
        for pos, sec in v['marks'][:: max(1, len(v['marks']) // 40)]:
            k = len(v['text'][:pos].split())
            if k < len(times) and abs(times[k] - sec) > 2:
                raise SystemExit(f'{vid}: word {k} is timed {times[k]:.1f} but the transcript says {sec}')
        for x in chs.values():
            k = len(v['text'][:x['pos']].split())
            at = times[k]
            x['at'] = round(at, 2)
            x['after'] = round(at - times[k - 1], 2) if k else round(at, 2)
            gaps.append(at - x['est'])
            n += 1
    print(f'{n} play points timed in {len(play) - len(missing)} videos; {len(missing)} videos without a caption file{": " + " ".join(missing) if missing else ""}')
    print(f'words that differ from the caption files after the corrections (the hand-corrected "John"s): {changed}')
    if gaps:
        a = sorted(abs(g) for g in gaps)
        print(f'exact second minus the estimate: median {statistics.median(gaps):+.1f}, mean {statistics.mean(gaps):+.1f}; '
              f'within 1 second {sum(g <= 1 for g in a)}, within 2 {sum(g <= 2 for g in a)}, within 3 {sum(g <= 3 for g in a)}, '
              f'over 5 {sum(g > 5 for g in a)}, largest {a[-1]:.1f}; later than the estimate by over 2: {sum(g > 2 for g in gaps)}, '
              f'earlier by over 2: {sum(g < -2 for g in gaps)}')
    if not only_check and not missing:
        PLAY.write_text(json.dumps(play, ensure_ascii=False, indent=1))
        print('wrote', PLAY)
    elif missing:
        print('nothing written: every video needs its caption file')


if __name__ == '__main__':
    main()
