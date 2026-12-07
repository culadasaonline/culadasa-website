"""Make a PDF, in the site's colours and fonts, of a Markdown document such as the site summary for the teachers (D, 7 Dec 2026).

Usage:
    python3 tools/make_summary_pdf.py <document.md> <out.pdf> ["## Heading to stop at"]

It reads the Markdown up to (not including) the heading given, if any, turns it into a page styled like the handout PDFs
(cream paper to the edge, gold rule, Jost headings, Source Sans 3 text, US Letter, "culadasa.com" at the foot of each
page) and prints it with tools/html_to_pdf.js. It handles the Markdown the summary uses: # and ## headings, a line that
is only **bold** (a small heading), - lists two levels deep, **bold**, *italic* and bare https:// links. Needs Playwright
with Chromium; the fonts come from Google Fonts, so it needs the network.
"""
import html
import re
import subprocess
import sys
import tempfile
from pathlib import Path

CSS = '''@page{size:Letter;margin:0}
html{background:#f5efe2}
body{margin:0;padding:.75in .85in .8in;font:10.5pt/1.5 "Source Sans 3",sans-serif;color:#3a464f;background:#f5efe2;-webkit-print-color-adjust:exact;print-color-adjust:exact;box-decoration-break:clone;-webkit-box-decoration-break:clone}
.top{background:#f9f4e9;border-top:3px solid #c4972f;padding:18pt 20pt 12pt;margin:0 0 14pt}
.kicker{font:500 8pt "Jost",sans-serif;letter-spacing:.16em;text-transform:uppercase;color:#7d5f1f;margin:0 0 6pt}
.kicker em{font-style:normal}
h1{font:400 21pt/1.2 "Jost",sans-serif;color:#1e2a33;margin:0 0 6pt}
.top p:last-child{margin:0;color:#5b6670}
h2{font:400 15pt/1.25 "Jost",sans-serif;color:#1e2a33;margin:18pt 0 6pt;padding-bottom:3pt;border-bottom:1px solid #d9cfba;break-after:avoid}
h3{font:600 8.5pt "Jost",sans-serif;letter-spacing:.12em;text-transform:uppercase;color:#7d5f1f;margin:12pt 0 3pt;break-after:avoid}
p{margin:0 0 6pt}
ul{margin:0 0 6pt;padding-left:14pt}
li{margin:0 0 3pt;break-inside:avoid}
li::marker{color:#c4972f}
ul ul{margin:3pt 0 0}
strong{color:#1e2a33;font-weight:600}
a{color:#1d6f6b;text-decoration:none}
.foot{position:fixed;bottom:.35in;left:0;right:0;text-align:center;font:500 7.5pt "Jost",sans-serif;letter-spacing:.14em;color:#7d5f1f}'''


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r'(https?://[^\s)]+?)(?=[\s,]|\s?\.?$|$)', lambda m: f'<a href="{m.group(1)}">{m.group(1).replace("https://", "")}</a>', t)
    t = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', t)
    return re.sub(r'(?<![\w*])\*(?!\s)(.+?)\*(?!\w)', r'<em>\1</em>', t)


def to_html(md):
    out, depth = [], 0

    def close(to):
        nonlocal depth
        while depth > to:
            out.append('</li></ul>' if depth > 1 else '</ul>')
            depth -= 1
    for line in md.split('\n'):
        if not line.strip():
            continue
        m = re.match(r'^(\s*)- (.*)', line)
        if m:
            level = 1 + len(m.group(1)) // 2
            if level > depth:
                if depth:
                    out[-1] = out[-1].removesuffix('</li>')
                out.append('<ul>')
                depth = level
            else:
                close(level)
            out.append(f'<li>{inline(m.group(2))}</li>')
            continue
        close(0)
        if line.startswith('# '):
            out.append(f'<h1>{inline(line[2:])}</h1>')
        elif line.startswith('## '):
            out.append(f'<h2>{inline(line[3:])}</h2>')
        elif re.fullmatch(r'\*\*[^*]+\*\*', line.strip()):
            out.append(f'<h3>{inline(line.strip()[2:-2])}</h3>')
        else:
            out.append(f'<p>{inline(line)}</p>')
    close(0)
    body = '\n'.join(out).replace('<h1>', '<header class="top"><p class="kicker"><em>The Mind Illuminated</em> · Upasaka Culadasa</p><h1>', 1)
    body = re.sub(r'(</h1>\n<p>.*?</p>)', r'\1</header>', body, count=1, flags=re.S)   # the line under the title joins the panel
    title = re.search(r'^# (.*)', md, re.M)
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><title>{html.escape(title.group(1) if title else 'Culadasa')}</title>
<link href="https://fonts.googleapis.com/css2?family=Jost:ital,wght@0,400;0,500;1,400&family=Source+Sans+3:ital,wght@0,400;0,600;1,400&display=swap" rel="stylesheet">
<style>{CSS}</style></head><body>{body}<p class="foot">CULADASA.COM</p></body></html>'''


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    md = Path(sys.argv[1]).read_text()
    if len(sys.argv) > 3:
        md = md.split('\n' + sys.argv[3])[0]
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / 'page.html'
        page.write_text(to_html(md.rstrip()))
        subprocess.run(['node', str(Path(__file__).with_name('html_to_pdf.js')), str(page), str(Path(sys.argv[2]).resolve())], check=True)


if __name__ == '__main__':
    main()
