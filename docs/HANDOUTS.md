# Handouts as web pages

Added 5 December 2026 at the owner's request. Each handout has its own page in the site's design, with two PDFs made from that page: a colour version in the site's colours, for reading on a screen, and a black-and-white version for printing, offered as a second, lighter button (owner, 5 Dec 2026). The original PDF keeps its address (`wp-content/uploads/2021/09/…`, on the acceptance list) and the page offers it too.

**Rule: the words are the original's.** Only the layout changes, except that obvious typing slips are corrected (owner, 5 Dec 2026): every correction is listed in `docs/HANDOUT_CORRECTIONS.md` for a teacher to review, and Pāli, Sanskrit, Tibetan words and names are never changed, only listed. Each page says how many slips it corrects and links to the list. Each new page is checked word for word against the original PDF's text (with the corrections undone), and the designed PDFs are checked against the page.

## How to add one

1. Put the handout's text, as HTML, in `redesign/handouts/<slug>.html`. Numbered sections are `<ol class="ho-steps">` with an `<h2>` each; lettered points are `<ol class="ho-sub">`.
2. Add a line to `HANDOUT_PAGES` in `tools/build_redesign.py`: slug, title as on the handout, the original PDF's file name, and the words for "Read more about this in *The Mind Illuminated*".
3. Build (`python3 tools/build_redesign.py 2`), serve `redesign-2/` (`python3 -m http.server 8765` in that folder), make the PDFs (`node tools/make_handout_pdf.js <slug>` writes `<slug>.pdf` in colour and `<slug>-bw.pdf` in black and white to `redesign/assets/handouts/`), and build again.
4. Compare the words of the page and of both new PDFs with the original (`pdftotext`), and look at their pages.

The print layout is the `@media print` block for handouts in `redesign/assets/site.css`: no menus or buttons, the title, the numbered sections and the licence at the end, on US Letter like the originals. Every page is headed "*The Mind Illuminated* · Upasaka Culadasa" (the book documents his method, which these handouts teach) and footed "culadasa.com".

- **Colour:** the script adds the class `pdf-colour` to the page. The page has no printer margins (`@page{margin:0}`) and the margins are padding repeated on every page, so the cream runs to the edge of the paper, with the title panel, numbered circles and gold markers as on the site.
- **Black and white:** white paper, everything black or grey, no title panel. This is also what printing the web page itself gives.

## Done

All of his handouts on the site have a page and both PDFs (5 Dec 2026), seventeen in all. Not made into pages: the three slide decks (slides, not text), Offering the Mandala (a single image) and Leigh Brasington's "Instructions for Entering Jhāna" (his, not Culadasa's); the Writings page links those to their original PDFs.

Each page's title is the handout's own (the Writings list keeps the site's names for them), and the year in "original handout (PDF, year)" is the date the handout gives, else the PDF's.

| Page | Original | Checked (5 Dec 2026) |
|---|---|---|
| `handouts/beginning-meditation/`: Initial Meditation Instructions (2012) | `beginning-meditation-handout.pdf` | page against original; both PDFs against the page |
| `handouts/preparation-for-practice/`: Preparation for Practice (2011) | `preparation-for-practice.pdf` | page against original; both PDFs against the page |
| `handouts/reading-list/`: Dharma Treasure Recommended Reading List (2013) | `reading-list-20130813-1.pdf` | page against original; both PDFs against the page |
| `handouts/meditation-manual/`: The Stages of Meditation (2008) | `LightOnMeditationHandout.pdf` | page against original; both PDFs against the page |
| `handouts/satipatthana-sutta/`: Mahāsatipatthānasuttam (2007) | `Satipatthana-Retreat-Handout-Culadasa.pdf` | page against original; both PDFs against the page |
| `handouts/jhanas-and-mindfulness/`: The Jhanas – The Original Practice of Mindfulness and Insight (2011) | `jhanas-and-mindfulness-handout.pdf` | page against original; both PDFs against the page |
| `handouts/ten-stages-of-samatha/`: An Introduction to the Practice of the Ten Stages of Samatha (2011) | `Cape-Ann-Retreat-for-Peace-Handout-.pdf` | page against original; both PDFs against the page |
| `handouts/magic-of-mindfulness/`: The Magic of Mindfulness – Seeing Things as They Really Are (2011) | `Magic-of-Mindfulness-Handout.pdf` | page against original; both PDFs against the page |
| `handouts/awakening-in-daily-life/`: The Path to Awakening in Daily Life (2010) | `Awakening-in-Daily-Life-Handout.pdf` | page against original; both PDFs against the page |
| `handouts/what-is-enlightenment/`: What Is Enlightenment and Why Should I Care (2010) | `What-Is-Enlightenment-Handout.pdf` | page against original; both PDFs against the page |
| `handouts/meditation-and-insight-1/`: Meditation and Insight I (2012) | `Meditation-and-Insight-I.pdf` | page against original; both PDFs against the page |
| `handouts/meditation-and-insight-2/`: Meditation and Insight II (2012) | `Meditation-and-Insight-II.pdf` | page against original; both PDFs against the page |
| `handouts/meditation-and-insight-3/`: Meditation and Insight III (2012) | `Meditation-and-Insight-III.pdf` | page against original; both PDFs against the page |
| `handouts/what-the-buddha-thought/`: Introduction to What the Buddha Thought (2013) | `20130322-what-the-buddha-thought-handout.pdf` | page against original; both PDFs against the page |
| `handouts/buddhadharma-west-1/`: When Buddhadharma comes to the West (2012) | `BuddhadharmaWestPartI.pdf` | page against original; both PDFs against the page |
| `handouts/buddhadharma-west-2-3/`: When Buddhadharma comes to the West (2012) | `BuddhadharmaWestPartsIIandIII.pdf` | page against original; both PDFs against the page |
| `handouts/joy-and-meditation/`: Joy & Meditation – More Than Just a Happy Feeling (2010) | `Meditation-and-Joy-Handout.pdf` | page against original; both PDFs against the page |

**How they were checked.** `python3 tools/check_handout.py <slug> <original.pdf>` compares the page's words with the original's, in order. What it still lists is expected and was read one by one: the title (it is the page heading), running headers and footers, page and list numbers (drawn by the page), footnotes moved to the end, and words broken at a hyphen at the end of a line in the original. `python3 tools/check_handout.py <slug> x redesign/assets/handouts/<slug>.pdf` then checks each designed PDF against the page; all 34 PDFs came out with no differences, apart from one list letter the check reads as part of the next word ("c. an" as "can").

**Typing slips:** 129 corrected and 40 possible slips left for a teacher to decide (`docs/HANDOUT_CORRECTIONS.md`). **Not reproduced:** underlining (the web has no plain equivalent; a few underlined words became italic in two handouts), coloured text (bold instead), and superscript ordinals in Joy & Meditation (written as "8th").
