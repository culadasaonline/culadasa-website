#!/usr/bin/env python3
"""Typing slips in the handouts: apply the reviewed corrections and write the list for the teachers (D, 5 Dec 2026).

    python3 tools/handout_corrections.py apply <candidates.json> <verdicts.json>...   # one-time: apply 'fix' verdicts
    python3 tools/handout_corrections.py doc                                         # rewrite docs/HANDOUT_CORRECTIONS.md

redesign/handouts/corrections.json is the record:
  "corrections": each slip corrected on the page: slug, before and after (the HTML around it), kind, the original PDF's
                 page, and the reason; "to_decide": possible slips left as they are for a teacher to decide (Pāli,
                 Sanskrit and other Asian-language terms, names, missing words with more than one possible fix, and
                 anything inside a quotation or translation).
How they were found and checked: a dictionary pass, a scan for doubled words and stray punctuation, three readers
through every handout (each candidate checked against the original PDF), then three independent reviewers who tried
to prove each correction wrong; only those that survived are applied. To undo one, swap its after back to its before
in redesign/handouts/<slug>.html and remove it from the record. tools/check_handout.py undoes them all before
comparing a page with its original, so the word-for-word check still holds.
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / 'redesign' / 'handouts' / 'corrections.json'
DOC = ROOT / 'docs' / 'HANDOUT_CORRECTIONS.md'


def plain(h):
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', h))).strip()


def load():
    return json.loads(REC.read_text()) if REC.exists() else {'corrections': [], 'to_decide': []}


def apply(cand_path, verdict_paths):
    cand = json.loads(Path(cand_path).read_text())
    verdict = {}
    for p in verdict_paths:
        for v in json.loads(Path(p).read_text()):
            verdict[v['id']] = v
    rec = load()
    done = {(c['slug'], c['after']) for c in rec['corrections']}
    for t in cand['typos']:
        v = verdict.get(t['id'])
        if not v:
            sys.exit(f'no verdict for id {t["id"]}')
        if v['verdict'] == 'fix':
            after = v.get('better_replace') or t['replace']
            f = ROOT / 'redesign' / 'handouts' / f"{t['slug']}.html"
            s = f.read_text()
            if (t['slug'], after) in done:
                continue
            if s.count(t['find']) != 1:
                sys.exit(f'id {t["id"]}: "find" occurs {s.count(t["find"])} times in {f.name}')
            f.write_text(s.replace(t['find'], after))
            rec['corrections'].append({'slug': t['slug'], 'before': t['find'], 'after': after, 'kind': t['kind'],
                                       'pdf_page': t.get('pdf_page'), 'in_quotation': t.get('in_quotation', False),
                                       'reason': t.get('note', ''), 'review': v.get('reason', '')})
        elif v['verdict'] == 'teacher':
            rec['to_decide'].append({'slug': t['slug'], 'text': plain(t['find']), 'suggest': plain(v.get('better_replace') or t['replace']),
                                     'pdf_page': t.get('pdf_page'), 'why': v.get('reason', '')})
    for n in cand.get('names_and_terms', []):
        rec['to_decide'].append({'slug': n['slug'], 'text': n['text'], 'suggest': n.get('suggest', ''), 'pdf_page': None,
                                 'why': ('Pāli, Sanskrit or a name. ' + n.get('note', '')).strip(), 'context': n.get('context', '')})
    REC.write_text(json.dumps(rec, ensure_ascii=False, indent=1) + '\n')
    print(len(rec['corrections']), 'corrections,', len(rec['to_decide']), 'to decide')


def doc():
    rec = load()
    src = (ROOT / 'tools' / 'build_redesign.py').read_text()
    pages = re.findall(r"\('([\w-]+)', '([^']*)', '([^']+\.pdf)', (?:'[^']*'|None), \d{4}\)", src)
    title = {s_: t_ for s_, t_, _ in pages}
    origf = {s_: o_ for s_, _, o_ in pages}
    out = ['# Typing slips corrected in the handouts', '',
           'Added 5 December 2026 at the owner\'s request. The handout pages keep the original handouts\' words, with obvious typing slips corrected. '
           'Every correction is listed here so a teacher can check it; nothing listed under "For a teacher to decide" has been changed.', '',
           '**What was corrected:** misspelt English words, a wrong or doubled small word, a word plainly missing where only one word fits, words run together, and plain punctuation slips. '
           '**What was not:** Pāli, Sanskrit, Tibetan and other Asian-language words, names, transliteration variants, British spellings, the author\'s own terms and style, and web addresses. '
           'Missing words with more than one possible fix, and slips inside quotations or translations, are left for a teacher.', '',
           '**How they were checked:** a dictionary pass, a scan for doubled words and stray punctuation, three readers through every handout (each slip confirmed in the original PDF), '
           'then three independent reviewers who tried to prove each correction wrong, and a final read of every surviving correction (which moved five more to a teacher and made seven plain English slips inside quotations, such as “Knowedge”); only corrections that survived were made. Undoing every correction gives back the converted text exactly, so nothing else was changed. The original PDFs are unchanged and still linked from each page. '
           'Code and record: `tools/handout_corrections.py`, `redesign/handouts/corrections.json`.', '',
           '**For the reviewing teacher:** tick each correction you agree with, and for each item to decide, write the spelling or wording to use (or "leave"). '
           'A correction can be undone by swapping its "after" back to its "before" in `redesign/handouts/<slug>.html`.', '']
    n_fix = len(rec['corrections']); n_dec = len(rec['to_decide'])
    out += [f'{n_fix} corrections in {len({c["slug"] for c in rec["corrections"]})} handouts; {n_dec} items for a teacher to decide.', '']
    for slug, t_ in ((s_, title[s_]) for s_ in title if any(c['slug'] == s_ for c in rec['corrections'] + rec['to_decide'])):
        out += [f'<a id="{slug}"></a>', f'## {t_}', '', f'Page: https://culadasa.com/redesign-2/handouts/{slug}/ · original: `{origf[slug]}`', '']
        cs = [c for c in rec['corrections'] if c['slug'] == slug]
        if cs:
            out += ['| ✓ | Original | Corrected | Kind | PDF page |', '|---|---|---|---|---|']
            for c in cs:
                q = ' (in a quotation)' if c.get('in_quotation') else ''
                out.append(f'| [ ] | {plain(c["before"]).replace("|", "/")} | {plain(c["after"]).replace("|", "/")} | {c["kind"]}{q} | {c.get("pdf_page") or ""} |')
            out.append('')
        ds = [d for d in rec['to_decide'] if d['slug'] == slug]
        if ds:
            out += ['**For a teacher to decide** (not changed):', '', '| As it is | Possible correction | Why it was left | Decision |', '|---|---|---|---|']
            for d in ds:
                ctx = f' — “…{d["context"]}…”' if d.get('context') else ''
                out.append(f'| {d["text"].replace("|", "/")}{ctx.replace("|", "/")} | {d["suggest"].replace("|", "/")} | {d["why"].replace("|", "/")} | |')
            out.append('')
    DOC.write_text('\n'.join(out))
    print('wrote', DOC.relative_to(ROOT))


if __name__ == '__main__':
    if sys.argv[1] == 'apply':
        apply(sys.argv[2], sys.argv[3:])
    doc()
