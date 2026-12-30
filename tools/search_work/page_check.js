const { chromium, devices } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const [name, opt] of [['desktop', { viewport: { width: 1280, height: 900 } }], ['iPhone 13', devices['iPhone 13']]]) {
    const ctx = await b.newContext(opt), p = await ctx.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message));
    for (const q of (process.argv[2] || 'do I need a teacher|what is stream entry|can I meditate lying down|dullness|how do I deal with sleepiness|zzzqq|stage 4').split('|')) {
      await p.goto('http://localhost:8765/topics/?q=' + encodeURIComponent(q), { waitUntil: 'networkidle' });
      await p.waitForFunction(() => !/Still searching|Searching the video/.test(document.getElementById('status').textContent), null, { timeout: 60000 });
      const r = await p.evaluate(() => ({ over: document.documentElement.scrollWidth - document.documentElement.clientWidth, status: document.getElementById('status').textContent,
        cards: [...document.querySelectorAll('section.rgroup')].slice(0, 2).map(s => s.querySelector('.rg-toggle').textContent + ' :: ' + [...s.querySelectorAll('article.result')].slice(0, 3).map(a => a.querySelector('.rr-name').textContent.slice(0, 34) + ' [' + a.querySelector('.rr-meta').textContent + '] ' + ((a.querySelector('.rr-body p') || {}).textContent || '').slice(0, 110)).join(' || ')) }));
      if (name === 'desktop') console.log('\n##', q, '\n  ', r.status, '\n  ', r.cards.join('\n   '));
      console.log(name, '| overflow', r.over);
    }
    console.log(name, 'errors', errs.length, errs.slice(0, 2)); await ctx.close();
  }
  await b.close();
})();
