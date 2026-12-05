// Make the designed PDFs of a handout from its web page (D, 5 Dec 2026): the same words as the page, in two versions:
//   <slug>.pdf     in the site's colours, for reading on screen
//   <slug>-bw.pdf  black and white, for printing
// Each page is headed "The Mind Illuminated · Upasaka Culadasa" and footed "culadasa.com" (in the page itself, so the colour
// version can be cream to the edge).
// Print styles: the @media print rules for handouts in redesign/assets/site.css. US Letter, like the original handouts.
// Usage: build the redesign, serve redesign-2/ (python3 -m http.server 8765 in redesign-2), then
//   node tools/make_handout_pdf.js beginning-meditation
// It writes both files to redesign/assets/handouts/; build again so the page offers them. Needs Playwright with Chromium.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const slug = process.argv[2], port = process.env.PORT || 8765;
  if (!slug) { console.error('usage: node tools/make_handout_pdf.js <slug>'); process.exit(1); }
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto(`http://localhost:${port}/handouts/${slug}/`, { waitUntil: 'networkidle' });
  await p.emulateMedia({ media: 'print' });
  await p.evaluate(() => document.fonts.ready);
  for (const [colour, file] of [[true, slug + '.pdf'], [false, slug + '-bw.pdf']]) {
    await p.evaluate(c => document.documentElement.classList.toggle('pdf-colour', c), colour);
    await p.pdf({ path: path.join(__dirname, '..', 'redesign', 'assets', 'handouts', file), preferCSSPageSize: true, printBackground: true });
    console.log('wrote', file);
  }
  await b.close();
})();
