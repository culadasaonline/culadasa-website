// Print a local HTML file to PDF with Chromium, using the page's own @page size and its backgrounds.
// Usage: node tools/html_to_pdf.js <page.html> <out.pdf>   (used by tools/make_summary_pdf.py). Needs Playwright with Chromium.
const { chromium } = require('playwright');
const path = require('path');
(async () => {
  const [src, out] = process.argv.slice(2);
  if (!src || !out) { console.error('usage: node tools/html_to_pdf.js <page.html> <out.pdf>'); process.exit(1); }
  const b = await chromium.launch(); const p = await b.newPage();
  await p.goto('file://' + path.resolve(src), { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  await p.pdf({ path: out, preferCSSPageSize: true, printBackground: true });
  await b.close();
  console.log('wrote', out);
})();
