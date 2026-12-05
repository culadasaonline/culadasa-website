#!/usr/bin/env python3
"""Check a handout page's words against its original PDF, in order (D, 5 Dec 2026: the words are exactly the original's).

usage: python3 tools/check_handout.py <slug> <original.pdf> [designed.pdf]
With designed.pdf, the PDF is checked against the page's text instead (anything printing lost or added).

Compares the words of redesign/handouts/<slug>.html (or of a designed PDF) with the original PDF's text, in order,
and prints every place they differ. Running headers, footers and page numbers of the original are expected to show
as 'only in original'; anything else is a mistake to fix. Punctuation, quote styles, dashes and case are ignored.
"""
import difflib, html, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LABELS = 'the mind illuminated upasaka culadasa culadasa com handout the teachings of culadasa are offered freely under a creative commons attribution 4 0 license'.split()

def words(t):
    t = t.replace('­', '').replace('ﬁ', 'fi').replace('ﬂ', 'fl').replace('ﬀ', 'ff').replace('ﬃ', 'ffi').replace('ﬄ', 'ffl')
    t = re.sub(r'(\w)-\s*\n\s*(\w)', r'\1\2', t)        # a word broken across a line in the PDF
    t = t.replace('’', "'").replace('‘', "'").lower()
    t = re.sub(r"[^\w'āīūṃṅñṭḍṇḷṛṣśḥ]+", ' ', t)
    return [w.strip("'") for w in t.split() if w.strip("'")]

def pdf_text(p):
    return subprocess.run(['pdftotext', str(p), '-'], capture_output=True, text=True).stdout

def html_text(p, undo=True):
    s = p.read_text()
    rec = ROOT / 'redesign' / 'handouts' / 'corrections.json'
    if undo and rec.exists():   # typing slips corrected on purpose (docs/HANDOUT_CORRECTIONS.md) are put back for the comparison
        import json
        for c in json.loads(rec.read_text())['corrections']:
            if c['slug'] == p.stem:
                if s.count(c['after']) != 1:
                    print(f'!! correction not found once on the page: {c["after"]!r}')
                s = s.replace(c['after'], c['before'], 1)
    s = re.sub(r'<!--.*?-->', ' ', s, flags=re.S)
    s = re.sub(r'<(?:br|/p|/li|/h\d|/td|/th|/div|/blockquote|/dt|/dd)[^>]*>', '\n', s)
    return html.unescape(re.sub(r'<[^>]+>', ' ', s))

def main():
    slug, orig = sys.argv[1], Path(sys.argv[2])
    a = words(pdf_text(orig))
    if len(sys.argv) > 3:
        # a designed PDF is checked against the page it was printed from (the page is checked against the original
        # above). Chromium's PDFs space letters after a macron apart for pdftotext ("jhā na"), so such pieces are joined.
        a = words(html_text(ROOT / 'redesign' / 'handouts' / f'{slug}.html', undo=False))
        vocab = set(a)
        raw, b, i = words(pdf_text(Path(sys.argv[3]))), [], 0
        while i < len(raw):
            j = i + 1
            w = raw[i]
            while j < len(raw) and w not in vocab and w + raw[j] in vocab or (j < len(raw) and w + raw[j] in vocab and raw[j] not in vocab):
                w += raw[j]; j += 1
            b.append(w); i = j
        name = sys.argv[3]
        orig = Path(f'redesign/handouts/{slug}.html')
    else:
        b = words(html_text(ROOT / 'redesign' / 'handouts' / f'{slug}.html'))
        name = f'redesign/handouts/{slug}.html'
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    diffs = [op for op in sm.get_opcodes() if op[0] != 'equal']
    if len(sys.argv) > 3:   # the designed PDF adds its own labels on each page (letter-spaced, so they come out in pieces)
        lab = ''.join(LABELS)
        diffs = [op for op in diffs if not (op[0] == 'insert' and all(w in lab for w in b[op[3]:op[4]]))]
    # list numbers and letters, and page numbers, are drawn by the page itself (<ol>), so they are not differences
    marker = re.compile(r'^(\d{1,3}|[a-z]|[ivxl]{1,5})$')
    hidden = [op for op in diffs if op[0] == 'delete' and all(marker.match(w) for w in a[op[1]:op[2]])]
    if len(sys.argv) > 3:
        # in a designed PDF, also: list numbers it draws, the page's heading and read time, and words that differ only
        # in how pdftotext spaced their letters (letter-spaced headings, macrons, hyphens)
        lab = ''.join(LABELS) + 'minread'
        def same(op):
            t, i1, i2, j1, j2 = op
            x, y = ''.join(a[i1:i2]).replace("'", ''), ''.join(b[j1:j2]).replace("'", '')
            if x == y or (t == 'insert' and i1 == 0):   # the same letters; or the page's banner (label, read time, title)
                return True
            if t == 'insert' and all(marker.match(w) or w in lab or w.isdigit() for w in b[j1:j2]):
                return True
            if t in ('insert', 'replace'):   # a running label landed inside a difference: take it out and compare again
                yy = y
                for piece in ('themindilluminatedupasakaculadasa', 'culadasacom', 'handout'):
                    yy = yy.replace(piece, '')
                return re.sub(r'\d', '', yy) == re.sub(r'\d', '', x)
            return False
        hidden += [op for op in diffs if op not in hidden and same(op)]
    diffs = [op for op in diffs if op not in hidden]
    if hidden:
        print(f'({len(hidden)} list or page numbers in the original not shown as words: fine)')
    print(f'{orig.name}: {len(a)} words; {name}: {len(b)} words; {len(diffs)} differences')
    for tag, i1, i2, j1, j2 in diffs:
        ctx = ' '.join(a[max(0, i1 - 5):i1])
        print(f'  {tag:7} …{ctx} | original: {" ".join(a[i1:i2]) or "-"} | page: {" ".join(b[j1:j2]) or "-"}')
    return 0

if __name__ == '__main__':
    sys.exit(main())
