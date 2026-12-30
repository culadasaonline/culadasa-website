/* Scores the redesign's search against an answer key (D, 30 Dec 2026; docs/SEARCH_RANKING.md).

   The key, tools/data/search_key.json, holds a fixed list of questions and, for each, the places in videos that were
   read and graded against the question: 2 = it opens on the question and answers it, 1 = on the subject but not this
   question, 0 = not on the subject. This script runs every question through the search on a local copy of the site
   and looks up the grade of the first place of the top result in Videos and in AMA videos, and of the first three.

   node tools/search_score.js places [settings.json]   the top places of every question, to be graded (prints JSON)
   node tools/search_score.js score  [settings.json]   the scores, one line per setting
   Site: http://localhost:8765/ (cd redesign-2 && python3 -m http.server 8765). settings.json: {name: CULADASA_TUNE}. */
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const KEY = path.join(__dirname, 'data', 'search_key.json'), SITE = process.env.SITE || 'http://localhost:8765/';
const NEAR = 15;   // a place within this many seconds of a graded one has its grade
(async () => {
  const mode = process.argv[2] || 'score', key = JSON.parse(fs.readFileSync(KEY, 'utf8'));
  const settings = process.argv[3] ? JSON.parse(fs.readFileSync(process.argv[3], 'utf8')) : { 'as published': null };
  const b = await chromium.launch(), out = {};
  for (const [name, tune] of Object.entries(settings)) {
    const ctx = await b.newContext(), p = await ctx.newPage();
    if (tune) await p.addInitScript(t => { window.CULADASA_TUNE = t; }, tune);
    out[name] = {};
    // one page load per setting: a first search loads the transcripts and the book, the rest are typed into the box
    await p.goto(SITE + 'topics/?q=' + encodeURIComponent('breath'), { waitUntil: 'networkidle' });
    await p.waitForFunction(() => !/Still searching|Searching the video/.test(document.getElementById('status').textContent), null, { timeout: 60000 });
    for (const { q } of key.questions) {
      await p.evaluate(x => { document.getElementById('status').textContent = 'Still searching…'; const i = document.getElementById('q'); i.value = x; document.getElementById('topic-form').dispatchEvent(new Event('submit', { cancelable: true })); }, q);
      await p.waitForFunction(() => !/Still searching|Searching the video/.test(document.getElementById('status').textContent), null, { timeout: 60000 });
      out[name][q] = await p.evaluate(q => {
        const r = {};
        for (const g of ['Videos', 'AMA videos']) {
          const sec = [...document.querySelectorAll('section.rgroup')].find(s => s.getAttribute('data-name') === g);
          r[g] = !sec ? [] : [...sec.querySelectorAll('article.result')].slice(0, 3).map(a => {
            const l = [...a.querySelectorAll('.rr-body a[href*="/videos/"]')].map(x => x.getAttribute('href')).find(h => /\?t=\d+/.test(h)) || (a.querySelector('.rr-open a') || {}).href || '';
            const m = /videos\/([\w-]{11})\/(?:\?t=(\d+))?/.exec(l) || [];
            return { title: a.querySelector('.rr-name').textContent, vid: m[1] || '', t: +(m[2] || 0) };
          });
        }
        if (window.CULADASA_SUBJECT) r.Subject = window.CULADASA_SUBJECT(q).map(x => ({ title: '', vid: x[0], t: x[1], score: x[2] }));
        return r;
      }, q);
    }
    await ctx.close();
  }
  await b.close();
  if (mode === 'places') { console.log(JSON.stringify(out)); return; }
  const grade = (q, x) => { const j = (key.judged[q] || []).filter(y => y.vid === x.vid && Math.abs(y.t - x.t) <= NEAR).sort((a, c) => Math.abs(a.t - x.t) - Math.abs(c.t - x.t))[0]; return j ? j.grade : null; };
  // One row per setting and per set of questions: all of them, and each set by itself ("first": the thirty used since
  // 30 Dec 2026; "added": the rest). Settings are chosen on one set and checked on the other.
  const rows = [], sets = ['all', ...new Set(key.questions.map(x => x.set))];
  for (const [name, res] of Object.entries(out)) for (const set of sets) {
    const s = { name, set, questions: 0, tops: 0, topRight: 0, topOff: 0, aTopRight: 0, rightInThree: 0, noVideo: 0, ungraded: 0, sum: 0 }, per = {};
    for (const { q, set: qs } of key.questions) {
      if (set !== 'all' && qs !== set) continue;
      const tops = ['Videos', 'AMA videos'].map(g => res[q][g][0]).filter(Boolean), three = ['Videos', 'AMA videos'].flatMap(g => res[q][g]);
      const gt = tops.map(x => grade(q, x)), g3 = three.map(x => grade(q, x));
      s.questions++; s.tops += tops.length; s.ungraded += g3.filter(g => g === null).length;
      if (!tops.length) s.noVideo++;
      s.topRight += gt.filter(g => g === 2).length; s.topOff += gt.filter(g => g === 0).length; s.sum += gt.reduce((a, g) => a + (g || 0), 0);
      if (gt.some(g => g === 2)) s.aTopRight++;
      if (g3.some(g => g === 2)) s.rightInThree++;
      per[q] = ['Videos', 'AMA videos'].map(g => res[q][g].map(x => { const v = grade(q, x); return v === null ? '?' : v; }).join('') || '-').join(' ');
    }
    s.meanTopGrade = s.tops ? +(s.sum / s.tops).toFixed(2) : 0; delete s.sum;
    rows.push(s); if (process.env.PER && set === 'all') console.log(name, JSON.stringify(per));
  }
  console.table(rows);
})();
