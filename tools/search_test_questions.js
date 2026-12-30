// Thirty several-word questions run through Search, with the top video and AMA video and their first places
// (30 Dec 2026; docs/SEARCH_RANKING.md). Serve redesign-2/ on port 8765, then: node tools/search_test_questions.js out.json
const { chromium } = require('playwright');
const QS = ['how do I deal with sleepiness','what should I do when my mind wanders','pain in my knees while sitting','how long should I meditate each day','I keep forgetting the breath','how do I know which stage I am in','what is the difference between attention and awareness','strong emotions coming up during meditation','how to practise loving kindness','what is stream entry','is the dark night necessary','how do I enter the first jhana','what is the witness','energy currents and involuntary movements','how to bring mindfulness into daily life','what is no self','walking meditation instructions','dealing with fear during meditation','how to overcome subtle dullness','stages of insight and the ten stages','should I use a mantra or the breath','can I meditate lying down','what is effortlessness','how does purification work','craving and desire','what happens after awakening','body scan stage five','sexual desire and practice','how to stay motivated to practise','do I need a teacher'];
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1280, height: 900 } });
  const errs = []; p.on('pageerror', e => errs.push(e.message));
  const out = {};
  for (const q of QS) {
    await p.goto('http://localhost:8765/topics/?q=' + encodeURIComponent(q), { waitUntil: 'networkidle' });
    await p.waitForFunction(() => document.querySelectorAll('.rgroup').length && !/Still searching|Searching the video/.test(document.body.innerText), null, { timeout: 30000 }).catch(() => {});
    out[q] = await p.evaluate(() => [{ status: document.querySelector('#search-status, [role=status]').textContent }].concat([...document.querySelectorAll('.rgroup')].filter(g => /video/i.test(g.dataset.name)).map(g => ({ g: g.dataset.name, top: [...g.querySelectorAll(':scope > .result')].slice(0, 2).map(r => ({ t: r.querySelector('.rr-name').textContent.slice(0, 60), s: [...r.querySelectorAll('.tstamp')].slice(0, 3).map(a => ({ href: a.getAttribute('href'), at: a.textContent, stay: (a.parentElement.querySelector('.stay') || {}).textContent || '' })) })) }))));
  }
  require('fs').writeFileSync(process.argv[2], JSON.stringify(out, null, 1)); console.log('errors', errs.length, errs.slice(0, 2));
  await b.close();
})();
