// Make the designed PDF of a handout from its web page (D, 5 Dec 2026): the same words as the page, in the site's
// print style (the @media print rules in redesign/assets/site.css), on US Letter like the original handouts.
// Usage: build the redesign, serve redesign-2/ (python3 -m http.server 8765 in redesign-2), then
//   node tools/make_handout_pdf.js beginning-meditation
// It writes redesign/assets/handouts/<slug>.pdf; build again so the page offers it for download.
// Needs Playwright with Chromium.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const slug = process.argv[2], port = process.env.PORT || 8765;
  if (!slug) { console.error('usage: node tools/make_handout_pdf.js <slug>'); process.exit(1); }
  const out = path.join(__dirname, '..', 'redesign', 'assets', 'handouts', slug + '.pdf');
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto(`http://localhost:${port}/handouts/${slug}/`, { waitUntil: 'networkidle' });
  await p.emulateMedia({ media: 'print' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: out, format: 'Letter', printBackground: true, margin: { top: '0.8in', bottom: '0.8in', left: '0.9in', right: '0.9in' } });
  await b.close(); console.log('wrote', out);
})();
