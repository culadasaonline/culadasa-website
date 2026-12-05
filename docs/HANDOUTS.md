# Handouts as web pages

Added 5 December 2026 at the owner's request. A handout can have its own page in the site's design, with two PDFs made from that page: a colour version in the site's colours, for reading on a screen, and a black-and-white version for printing, offered as a second, lighter button (owner, 5 Dec 2026). The original PDF keeps its address (`wp-content/uploads/2021/09/…`, on the acceptance list) and the page offers it too.

**Rule: the words are exactly the original's.** Only the layout changes. The text keeps the original's own spelling (for example "Breath through your nose" in the beginning handout). Each new page is checked word for word against the original PDF's text, and the designed PDF is checked again in the same way.

## How to add one

1. Put the handout's text, as HTML, in `redesign/handouts/<slug>.html`. Numbered sections are `<ol class="ho-steps">` with an `<h2>` each; lettered points are `<ol class="ho-sub">`.
2. Add a line to `HANDOUT_PAGES` in `tools/build_redesign.py`: slug, title as on the handout, the original PDF's file name, and the words for "Read more about this in *The Mind Illuminated*".
3. Build (`python3 tools/build_redesign.py 2`), serve `redesign-2/` (`python3 -m http.server 8765` in that folder), make the PDFs (`node tools/make_handout_pdf.js <slug>` writes `<slug>.pdf` in colour and `<slug>-bw.pdf` in black and white to `redesign/assets/handouts/`), and build again.
4. Compare the words of the page and of both new PDFs with the original (`pdftotext`), and look at their pages.

The print layout is the `@media print` block for handouts in `redesign/assets/site.css`: no menus or buttons, the title, the numbered sections and the licence at the end, on US Letter like the originals. Every page is headed "*The Mind Illuminated* · Upasaka Culadasa" (the book documents his method, which these handouts teach) and footed "culadasa.com".

- **Colour:** the script adds the class `pdf-colour` to the page. The page has no printer margins (`@page{margin:0}`) and the margins are padding repeated on every page, so the cream runs to the edge of the paper, with the title panel, numbered circles and gold markers as on the site.
- **Black and white:** white paper, everything black or grey, no title panel. This is also what printing the web page itself gives.

## Done

| Handout | Page | Original | Checked |
|---|---|---|---|
| Beginning Meditation Handout ("Initial Meditation Instructions") | `handouts/beginning-meditation/` | `beginning-meditation-handout.pdf` | 5 Dec 2026: same words as the original on the page and in both PDFs (colour and black and white, 2 pages each) |
