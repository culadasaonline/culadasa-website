/* Topics: a word cloud and a search ranked by relevance.
   Rule (Darin, 29 Nov 2026, replacing "mentions only" of 24 Nov): within each kind, the most relevant and useful
   first. Score = mentions, with each further mention adding less (k = 1.2) and long sources counted down against the
   average length of their kind (b = 0.4), the standard BM25 weighting; times 3 when the searched words are in the
   title or in a question asked in an AMA video. Teacher-pinned results, when there are any, go first. See rank()
   below and docs/SEARCH_RANKING.md.  Matching: case-insensitive, accents and apostrophe styles
   ignored ("jhana" finds "jhāna"), at the start of a word, so "compassion"
   also counts "compassionate".  Several words match as a phrase. */
(function () {
  var $ = function (id) { return document.getElementById(id); };
  var form = $('topic-form'), input = $('q'), cloudEl = $('cloud'), statusEl = $('status'), resultsEl = $('results'), filtersEl = $('filters');
  var DATA = null, SEL = {}, LIMIT = 60;   // SEL: the parts of the site switched on; none switched on = the whole site
  // Scoped search (D, 25 Nov 2026): one box, and pills that each switch a part of the site on or off, independently,
  // so Writings and AMA sessions can be searched together. Clear switches them all off, which searches everything.
  // The count and the status line follow the choice. Writings = handouts and essays. The Lineage page is searched when nothing is switched on.
  var KINDS = [['video', 'Videos'], ['audio', 'Audio'], ['ama', 'AMA'], ['writings', 'Writings'], ['book', 'The Book']];   // the Library order (D, 25 Nov 2026)
  var SCOPE_NAME = { writings: 'the Writings', ama: 'the AMA videos', video: 'the videos', audio: 'the audio recordings', book: 'The Mind Illuminated' };
  function selected() { return KINDS.map(function (k) { return k[0]; }).filter(function (k) { return SEL[k]; }); }
  function scopeText() {
    var s = selected().map(function (k) { return SCOPE_NAME[k]; });
    if (!s.length) return 'across the site';
    return 'in ' + (s.length === 1 ? s[0] : s.slice(0, -1).join(', ') + ' and ' + s[s.length - 1]);
  }
  // Pāli and Sanskrit forms of the same word find each other (D, 25 Nov 2026): Culadasa mostly said the Pāli,
  // sometimes the Sanskrit (nirvana, karma, dharma, arhat), and the transcripts keep what he said.
  var SYN = [['jhana', 'dhyana', 'jana', 'jhanna', 'janna'], ['metta', 'maitri', 'meta'], ['piti', 'priti', 'peeti'], ['sukha', 'suka', 'sukka'], ['dukkha', 'dukha', 'dukka'], ['samadhi', 'samadi'], ['nimitta', 'nimita'], ['upekkha', 'upeka', 'upekha'], ['sampajanna', 'sampajana'], ['nibbana', 'nirvana', 'nibana'], ['kamma', 'karma'], ['dhamma', 'dharma'],
    ['arahant', 'arhat'], ['anatta', 'anatman', 'anata'], ['dukkha', 'duhkha'], ['vipassana', 'vipashyana', 'vipasyana', 'vipasana'], ['samatha', 'shamatha', 'samata'],
    ['sotapanna', 'srotapanna'], ['sunnata', 'sunyata', 'shunyata'], ['khandha', 'skandha'], ['sutta', 'sutra'], ['bodhisatta', 'bodhisattva'],
    ['tanha', 'trishna'], ['sankhara', 'samskara'], ['kilesa', 'klesha', 'klesa'], ['sila', 'shila'], ['panna', 'prajna'], ['avijja', 'avidya'],
    ['practice', 'practise']];
  // After "stage" or "stages", a number and its word are the same ("stage 4" also finds "stage four", which is how the
  // video captions write it), but only there, so "one" elsewhere does not find every "1" (D, 26 Nov 2026)
  var NUMW = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
  function wordRe(arr, i) {
    var w = arr[i], prev = i > 0 ? arr[i - 1] : '';
    if (/^stages?$/.test(prev)) {
      var n = /^(10|[1-9])$/.test(w) ? +w : NUMW.indexOf(w) + 1;
      if (n >= 1 && n <= 10) return '(?:' + n + '|' + NUMW[n - 1] + ')';
    }
    var e = w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
    if (alts(e) !== e) return alts(e);
    return forms(w) || e;
  }
  // Other forms of a word find each other (D, 30 Dec 2026): a searched word with an ending (wanders, wandering, wandered,
  // emotions, bodies) is cut back to its base, and the base is matched with the regular endings. "Mind wanders" then
  // finds "mind wandering", which is how he says it. A word without an ending is matched as before: it and whatever
  // follows it in the same word. Words under five letters are left as typed. See docs/SEARCH_RANKING.md.
  var ENDS = "(?:s|es|d|ed|ing|ings|'s)?(?![a-z0-9À-ɏḀ-ỿ])";
  var NOFORM = {};
  'during morning evening nothing something anything everything always perhaps besides sometimes towards series species means news'.split(' ').forEach(function (w) { NOFORM[w] = 1; });
  function forms(w) {
    if (w.length < 5 || !/^[a-z]+$/.test(w) || NOFORM[w]) return null;
    var m, b, dbl = false, L = '[a-z0-9À-ɏḀ-ỿ]';
    // a word ending in e (meditate): as before, it and whatever follows it in the same word; also its -ing form.
    // Not -ion: "meditation" is another word, and "meditate" would find every one of them.
    if ((m = /^(.{4,}[^aeiou])e$/.exec(w))) return m[1] + '(?:e' + L + '*|ings?(?!' + L + '))';
    if ((m = /^(.{2,}[^aeiou])ies$/.exec(w))) return m[1] + '(?:y|ie)' + ENDS;
    if ((m = /^(.{3,})ings?$/.exec(w))) b = m[1];
    else if ((m = /^(.{3,})ed$/.exec(w)) && !/eed$/.test(w)) b = m[1];
    else if ((m = /^(.{3,}(?:s|x|z|ch|sh))es$/.exec(w))) b = m[1];
    else if ((m = /^(.{3,})s$/.exec(w)) && !/(?:ss|us|is)$/.test(w)) b = m[1];
    else return null;
    if (/([bdgmnprt])\1$/.test(b)) { b = b.slice(0, -1); dbl = true; }           // sitting: sit
    var known = alts(b);
    if (known !== b) return known + ENDS;                                       // jhanas: jhana and its other spellings
    var last = b.slice(-1);
    return b + (/[aeiou][bdgmnprt]$/.test(b) ? '(?:' + last + ')?' : '') + (dbl ? '' : 'e?') + ENDS;
  }
  function alts(w) { for (var i = 0; i < SYN.length; i++) if (SYN[i].indexOf(w) >= 0) return '(?:' + SYN[i].join('|') + ')'; return w; }
  // The Mind Illuminated (D, 25 Nov 2026): the book is not on this site. Its index gives, for any word, the pages it is on;
  // for a set list of teaching terms also the chapter, heading, paragraph and line, and at most three short phrases,
  // one per page (the limits of Google Books' snippet view). Loaded only when a search covers the book.
  var BOOK = null, bookLoading = false;
  var OPEN = {}, OPENROW = {}, lastQ = '';   // sections the reader opened; kept when late data (book, transcripts) redraws the same search
  var GROUP = { video: [0, 'Videos'], ama: [1, 'AMA videos'], writings: [2, 'Writings'], about: [2, 'Writings'], all: [2, 'Writings'], audio: [3, 'Audio'], book: [4, 'The Book'] };   // the same kinds as the lozenges
  var TR = null, trLoading = false;   // the video transcripts: loaded only when a search needs them
  var TYPE_OF = { 'Handout': 'writings', 'Essay': 'writings', 'Q&A': 'ama', 'Interview': 'all', 'Lineage': 'about', 'Video': 'video', 'Audio': 'audio' };
  var ALIAS = { 'tmi': 'book', 'the-book': 'book', 'mind-illuminated': 'book', 'qa': 'ama', 'q&a': 'ama', 'handout': 'writings', 'handouts': 'writings', 'essay': 'writings', 'essays': 'writings', 'videos': 'video', 'audios': 'audio', 'recordings': 'audio' };

  function esc(s) { return String(s).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }
  // Fold accents and apostrophes, one character in, one out, so positions stay aligned with the original text.
  function fold(s) {
    var out = '';
    for (var i = 0; i < s.length; i++) {
      var c = s[i];
      if (c === '’' || c === '‘') { out += "'"; continue; }
      var d = c.normalize('NFD').replace(/[̀-ͯ]/g, '');
      out += d.length === 1 ? d.toLowerCase() : c.toLowerCase().slice(0, 1);
    }
    return out;
  }
  // AMA results say "Open the video" and open it on YouTube, at the first mention when the transcript has one (D, 25 Nov 2026);
  // a second link opens the session's questions on the AMA sessions page.
  // Links that leave the site, and PDFs, open in a new tab (D, 24 Nov 2026).
  function nt(u) { return /^https?:/.test(u) || /\.pdf$/i.test(u) ? ' target="_blank" rel="noopener"' : ''; }
  function isLetter(ch) { return /[a-z0-9À-ɏḀ-ỿ]/i.test(ch || ''); }
  // Find matches in folded text: word-start boundary checked by hand (no lookbehind, so older Safari works).
  function matcher(q) {
    var words = fold(q.trim()).split(/\s+/).map(function (w, i, arr) { return wordRe(arr, i); });
    var re = new RegExp(words.join("[\\s\\-–—]+") + "[a-z0-9À-ɏḀ-ỿ]*", 'g');
    return function (text, folded, max) {
      var hits = [], m;
      re.lastIndex = 0;
      while ((m = re.exec(folded))) {
        if (m[0] === '') { re.lastIndex++; continue; }
        if (!isLetter(folded[m.index - 1])) hits.push([m.index, m.index + m[0].length]);
        if (max && hits.length >= max) break;
      }
      return hits;
    };
  }
  // All the words close together (within about 200 characters), in any order. Each place counts once.
  var STOP = {};
  ('a an the and or but of to in on at for with from by as is are was were be been am it its this that these those what which ' +
   'how why when where who whom do does did doing i you he she we they me my your his her our their can could would should ' +
   'will about if not no so there here than then just very into out up any some all more most such have has had ' +
   'while during each every between also much many them us keep get got really').split(' ').forEach(function (w) { STOP[w] = 1; });
  // miss = 1 (D, 30 Dec 2026): a place counts when all but one of the words are close together. Used for videos only,
  // when no video has them all; with three words or more. The word left out is never the rarest one (the one said
  // least often in the texts given as corpus): in "pain in my knees while sitting" that is "knees", and a place with
  // only "pain" and "sitting" is not about the question.
  function nearMatcher(q, miss, corpus) {
    var all = fold(q).split(/\s+/).filter(Boolean), words = all.filter(function (w) { return !STOP[w.replace(/['’]/g, '')]; });
    if (!words.length) words = all;
    if (words.length < 2) { var one = matcher(words.join(' ')); one.words = words; return words.length ? one : null; }
    var res = words.map(function (w, i, arr) { return new RegExp(wordRe(arr, i) + "[a-z0-9À-ɏḀ-ỿ]*", 'g'); });
    var W = 200, need = words.length - (miss && words.length >= 3 ? miss : 0);
    function nearest(L, at) {            // the hit in L nearest to position at, if within W: the lists are in text order
      var lo = 0, hi = L.length - 1, best = null;
      while (lo < hi) { var mid = (lo + hi) >> 1; if (L[mid][0] < at) lo = mid + 1; else hi = mid; }
      [L[lo - 1], L[lo]].forEach(function (h) { if (h && Math.abs(h[0] - at) <= W && (!best || Math.abs(h[0] - at) < Math.abs(best[0] - at))) best = h; });
      return best;
    }
    var must = -1;
    if (need < words.length && corpus) {
      var tot = words.map(function () { return 0; });
      corpus.forEach(function (t) { res.forEach(function (r, i) { var m; r.lastIndex = 0; while ((m = r.exec(t))) { if (m[0] === '') { r.lastIndex++; continue; } if (!isLetter(t[m.index - 1])) tot[i]++; } }); });
      tot.forEach(function (n, i) { if (must < 0 || n < tot[must]) must = i; });
    }
    var f = function (text, folded) {
      var lists = [];
      for (var i = 0; i < res.length; i++) {
        var l = [], m; res[i].lastIndex = 0;
        while ((m = res[i].exec(folded))) { if (m[0] === '') { res[i].lastIndex++; continue; } if (!isLetter(folded[m.index - 1])) l.push([m.index, m.index + m[0].length]); }
        if (!l.length && (need === res.length || i === must)) return [];
        lists.push(l);
      }
      if (need < res.length) {
        // every way of leaving one word out: the places where the rest are all close together, each place once
        var wins = [];
        for (var k = 0; k < lists.length; k++) {
          if (k === must) continue;
          var sub = lists.filter(function (_, x) { return x !== k; });
          if (!sub.every(function (L) { return L.length; })) continue;
          sub.sort(function (a, b) { return a.length - b.length; });
          sub[0].forEach(function (a) {
            var win = [a];
            for (var j = 1; j < sub.length; j++) { var h = nearest(sub[j], a[0]); if (!h) return; win.push(h); }
            var extra = lists[k].length ? nearest(lists[k], a[0]) : null;      // the word left out, when it is there too
            if (extra) win.push(extra);
            wins.push(win);
          });
        }
        var lo_ = function (w) { return Math.min.apply(null, w.map(function (h) { return h[0]; })); };
        wins.sort(function (a, b) { return lo_(a) - lo_(b); });
        var out = [], n = 0, end = -1;
        wins.forEach(function (w) {
          if (lo_(w) < end) return;
          n++; end = Math.max.apply(null, w.map(function (h) { return h[1]; }));
          out = out.concat(w);
        });
        out.sort(function (a, b) { return a[0] - b[0]; });
        out = out.filter(function (h, i) { return !i || h[0] !== out[i - 1][0]; });
        out.count = n;
        return n ? out : [];
      }
      lists.sort(function (a, b) { return a.length - b.length; });   // walk the rarest word
      var flat = [], count = 0, lastEnd = -1;
      lists[0].forEach(function (a) {
        if (a[0] < lastEnd) return;
        var win = [a];
        for (var j = 1; j < lists.length; j++) {
          var L = lists[j], lo = 0, hi = L.length - 1;   // nearest by binary search: the lists are in text order
          while (lo < hi) { var mid = (lo + hi) >> 1; if (L[mid][0] < a[0]) lo = mid + 1; else hi = mid; }
          var best = null;
          [L[lo - 1], L[lo]].forEach(function (h) { if (h && Math.abs(h[0] - a[0]) <= W && (!best || Math.abs(h[0] - a[0]) < Math.abs(best[0] - a[0]))) best = h; });
          if (!best) return;
          win.push(best);
        }
        count++;
        lastEnd = Math.max.apply(null, win.map(function (h) { return h[1]; }));
        flat = flat.concat(win);
      });
      flat.sort(function (a, b) { return a[0] - b[0]; });
      flat = flat.filter(function (h, i) { return !i || h[0] !== flat[i - 1][0]; });
      flat.count = count;
      return count ? flat : [];
    };
    f.words = words;
    f.need = need;
    f.must = must < 0 ? null : words[must];
    return f;
  }
  function snippet(text, hits, at) {
    var a = Math.max(0, hits[at][0] - 110), b = Math.min(text.length, hits[at][1] + 140), out = a > 0 ? '…' : '', pos = a;
    hits.forEach(function (h) {
      if (h[0] < a || h[1] > b) return;
      out += esc(text.slice(pos, h[0]).replace(/\s+/g, ' ')) + '<mark>' + esc(text.slice(h[0], h[1])) + '</mark>';
      pos = h[1];
    });
    return out + esc(text.slice(pos, b).replace(/\s+/g, ' ')) + (b < text.length ? '…' : '');
  }
  function snippets(text, hits, max) {
    var out = [], last = -999;
    for (var i = 0; i < hits.length && out.length < max; i++) {
      if (hits[i][0] - last < 260) continue;
      last = hits[i][0]; out.push(snippet(text, hits, i));
    }
    return out;
  }

  function cnt(h) { return h.count != null ? h.count : h.length; }
  // Relevance (D, 29 Nov 2026): BM25 weighting of the mentions (k = 1.2, b = 0.4), lengths compared within each kind,
  // times 3 for a match in the title or in an AMA question; pinned results first. All the results of one search share
  // the same searched words, so the words' rarity, the other half of BM25, would not change the order and is left out.
  // From 29 Dec 2026 a video in which he keeps to the searched words also counts for more: up to twice, for a part of the
  // video in which they are said in ten or more of its minutes (docs/SEARCH_RANKING.md, docs/CHAPTERS.md).
  var K1 = 1.2, B = 0.4, TITLE_BOOST = 3, STAY_BOOST = 1, STAY_CAP = 10, PINS = window.CULADASA_PINS || {};
  var TUNE = window.CULADASA_TUNE || {};   // set only by tools/search_score.js, to compare settings
  var tune = function (k, d) { return TUNE[k] != null ? TUNE[k] : d; };
  var SUBJ_BOOST = tune('boost', 3), SUBJ_FRAC = tune('frac', 0.8), SUBJ_MAX = tune('max', 5), SUBJ_MIN = tune('min', 1);
  var SUBJ_WQ = tune('wq', 1), SUBJ_WS = tune('ws', 0.3), SUBJ_TAU = tune('tau', 0.6), SUBJ_PREC = tune('prec', 0.5), SUBJ_LIGHT = tune('light', 0.3), SUBJ_WO = tune('wo', 0.3), SUBJ_OPEN = tune('open', 700), SUBJ_CURVE = tune('curve', 0), SUBJ_TOP = SUBJ_WQ + SUBJ_WS + SUBJ_WO;
  function rank(items) {
    var tot = {}, num = {};
    items.forEach(function (i) { var g = (GROUP[i.kind] || [9])[0]; if (i.len) { tot[g] = (tot[g] || 0) + i.len; num[g] = (num[g] || 0) + 1; } });
    items.forEach(function (i) {
      var g = (GROUP[i.kind] || [9])[0], avg = num[g] ? tot[g] / num[g] : 0, norm = i.len && avg ? 1 - B + B * i.len / avg : 1;
      var n = i.n || (i.subj ? 1 : 0);
      i.score = n * (K1 + 1) / (n + K1 * norm);
      if (i.titleHit || (i.qa && i.qa.length)) i.score *= TITLE_BOOST;
      if (i.stay > 1) i.score *= 1 + STAY_BOOST * Math.min(i.stay, STAY_CAP) / STAY_CAP;
      if (i.cs) i.score *= 1 + SUBJ_BOOST * (SUBJ_CURVE ? Math.pow(Math.max(0, i.cs - SUBJ_TAU) / (SUBJ_TOP - SUBJ_TAU), SUBJ_CURVE) : i.cs);
      if (PINS[i.url] || PINS[i.title]) i.score += 1000;
    });
  }
  function collect(find, onlyVideos) {
    var items = [];
    if (!onlyVideos) DATA.docs.forEach(function (d) {
      var hits = find(d.text, d.f);
      if (hits.length) items.push({ kind: TYPE_OF[d.type], label: d.type === 'Q&A' ? 'AMA' : d.type, title: d.title, url: d.url, n: cnt(hits), len: d.text.length, credit: d.credit, snips: snippets(d.text, hits, 3), titleHit: find(d.title, fold(d.title)).length > 0 });
    });
    if (!onlyVideos) DATA.qna.forEach(function (s) {
      var list = [], n = 0, len = 0;
      s.items.forEach(function (it) { len += it.text.length; var h = find(it.text, it.f); if (h.length) { n += cnt(h); list.push({ it: it, hits: h }); } });
      if (n) items.push({ kind: 'ama', label: 'AMA', title: s.title, url: s.video ? vpage(s.video) : s.url, n: n, len: len, qa: list, titleHit: find(s.title, fold(s.title)).length > 0 });
    });
    // Video transcripts (YouTube's automatic captions, Pāli terms corrected): each result links into the video at the moment it is said.
    var wantVideo = !selected().length || SEL.video || SEL.ama;
    if (wantVideo && !TR) loadTranscripts();
    if (TR && (wantVideo || onlyVideos)) {
      var byVid = {};
      items.forEach(function (i) { var m = /[?&]v=([\w-]{11})/.exec(i.url || ''); if (m && i.kind === 'video') byVid[m[1]] = i; });
      // AMA session recordings count as AMA sessions: the title opens the session on the AMA page, the times open the video (D, 25 Nov 2026)
      var amaTitle = {}, amaItem = {};
      DATA.qna.forEach(function (q) { if (q.video) amaTitle[q.video] = q.title; });
      items.forEach(function (i) { var m = /\/videos\/([\w-]{11})\/$/.exec(i.url || ''); if (m && i.kind === 'ama') amaItem[m[1]] = i; });
      TR.forEach(function (v) {
        var hits = find(v.text, v.f);
        if (!hits.length) return;
        var pl = places(v, hits), stay = 0;
        var snips = pl.map(function (x) {
          if (x.m > stay) stay = x.m;
          return '<a class="tstamp" href="' + vpage(v.id, x.t) + '" aria-label="Play from ' + hms(x.t) + '">' + hms(x.t) + '</a> ' + snippet(v.text, hits, x.k) +
            (x.m > 1 ? ' <span class="stay">Said in ' + x.m + ' of the next ' + x.n + ' minutes.</span>' : '');
        });
        var first = vpage(v.id, pl[0].t), plt = pl.map(function (x) { return x.t; });
        if (amaTitle[v.id]) {
          var a = amaItem[v.id];
          if (a) { a.n += cnt(hits); a.len += v.text.length; a.snips = snips; a.first = first; a.stay = stay; a.vid = v.id; a.plt = plt; }
          else items.push({ kind: 'ama', label: 'AMA', title: amaTitle[v.id], url: vpage(v.id), n: cnt(hits), len: v.text.length, credit: 'Transcript', snips: snips, first: first, stay: stay, vid: v.id, plt: plt, titleHit: find(amaTitle[v.id], fold(amaTitle[v.id])).length > 0 });
          return;
        }
        var it = byVid[v.id];
        if (it) { it.n += cnt(hits); it.len += v.text.length; it.snips = snips; it.label = 'Video'; it.url = first; it.stay = stay; it.vid = v.id; it.plt = plt; }
        else items.push({ kind: 'video', label: 'Video', title: v.title, url: first, n: cnt(hits), len: v.text.length, credit: 'Transcript', snips: snips, stay: stay, vid: v.id, plt: plt, titleHit: find(v.title, fold(v.title)).length > 0 });
      });
    }
    return items;
  }

  function search(q) {
    resultsEl.innerHTML = '';
    var clean = (q || '').trim();
    if (!clean) { statusEl.textContent = 'Type a word or a question, or choose one from the cloud.'; drawFilters({}); return; }
    if (!/[A-Za-zÀ-ɏḀ-ỿ]/.test(clean) || fold(clean).replace(/[^a-z0-9]/g, '').length < 2) { statusEl.textContent = 'Type at least two letters.'; drawFilters({}); return; }
    // Several words: first the exact phrase; if that finds nothing anywhere, passages where all the words
    // (common ones like "what" and "the" left out) appear close together (D, 25 Nov 2026). Punctuation is ignored.
    var qm = clean.replace(/[^\p{L}\p{N}\s'’\-]/gu, ' ').replace(/\s+/g, ' ').trim() || clean;
    var items = collect(matcher(qm)), near = null;
    if (!items.length && qm.split(' ').length > 1) { near = nearMatcher(qm); if (near) items = collect(near); }
    // A question of several words that finds no video (D, 30 Dec 2026): the videos are searched again for all its words
    // close together, and if no video has them all, for all but one of them. Those videos are marked, and the line
    // above the results says which rule found them. See docs/SEARCH_RANKING.md.
    var vnear = null, isVid = function (i) { return i.kind === 'video' || i.kind === 'ama'; };
    if (TR && (!selected().length || SEL.video || SEL.ama) && qm.split(' ').length > 1 && !items.some(isVid)) {
      var nm = near || nearMatcher(qm), more = [];
      if (nm && nm.words.length > 1) {
        if (!near) more = collect(nm, true);
        if (!more.length && nm.words.length >= 3) { nm = nearMatcher(qm, 1, TR.map(function (v) { return v.f; })); more = collect(nm, true); }
        if (more.length) { vnear = nm; more.forEach(function (i) { i.vnear = true; }); items = items.concat(more); }
      }
    }
    if (TR && SUBJ_BOOST >= 0 && (!selected().length || SEL.video || SEL.ama)) addBySubject(items, qm);
    var wantBook = !selected().length || SEL.book;
    if (wantBook && !BOOK) loadBook();
    if (BOOK) { var bi = bookItem(qm); if (bi) items.push(bi); }
    var wantVideo = !selected().length || SEL.video || SEL.ama;
    // grouped by kind (D, 25 Nov 2026): videos, AMA sessions, writings, audio, then the book; most relevant first within each (D, 29 Nov 2026)
    rank(items);
    items.sort(function (a, b) { return (GROUP[a.kind] || [9])[0] - (GROUP[b.kind] || [9])[0] || b.score - a.score || b.n - a.n || a.title.localeCompare(b.title); });
    var counts = { all: items.length }; items.forEach(function (i) { counts[i.kind] = (counts[i.kind] || 0) + 1; });
    drawFilters(counts);
    var on = selected(), shown = on.length ? items.filter(function (i) { return SEL[i.kind]; }) : items;
    var extraShown = shown.filter(function (i) { return i.vnear; }), subjShown = shown.filter(function (i) { return i.subj && !i.vnear; });
    var mainShown = shown.filter(function (i) { return !i.vnear && !i.subj; });
    var total = mainShown.reduce(function (s, i) { return s + i.n; }, 0);
    var quoted = function (ws) { return ws.map(function (w) { return '“' + w + '”'; }).join(', '); };
    var extraText = !extraShown.length ? '' : ' Videos: none has ' + (vnear.need === vnear.words.length ? 'the exact words' : 'all the words close together') + ', so ' +
      (extraShown.length === 1 ? 'this is the one' : 'these are the ' + extraShown.length) + ' where ' +
      (vnear.need === vnear.words.length ? quoted(vnear.words) + ' all appear close together.'
        : (function (rest) { return '“' + vnear.must + '” is said close to ' + (rest.length === 2 ? rest.map(function (w) { return '“' + w + '”'; }).join(' or ') : 'all but one of ' + quoted(rest)) + '.'; })(vnear.words.filter(function (w) { return w !== vnear.must; })));
    // videos found only by their subject are not counted as mentions; they get a line of their own only when nothing else was found
    var subjText = !subjShown.length || mainShown.length || extraShown.length ? '' : ' ' + (subjShown.length === 1 ? 'This video is' : 'These ' + subjShown.length + ' videos are') + ' the closest in subject.';
    if ((extraShown.length || subjShown.length) && !mainShown.length) statusEl.textContent = 'The exact words “' + clean + '” are not in the teachings.' + extraText + subjText;
    else statusEl.textContent = (near && mainShown.length ? 'The exact words “' + clean + '” are not in the teachings, so these are passages ' + (near.words.length === 1 ? 'with “' + near.words[0] + '”. ' : 'where ' + near.words.map(function (w) { return '“' + w + '”'; }).join(', ') + ' all appear close together. ') : '') + (mainShown.length ? ((wantVideo && !TR) || (wantBook && !BOOK) ? 'Still searching… ' : '') + total + (near ? ' place' + (total === 1 ? '' : 's') : ' mention' + (total === 1 ? '' : 's') + ' of “' + clean + '”') + ' in ' + mainShown.length + ' source' + (mainShown.length === 1 ? '' : 's') + ' ' + scopeText() + ', most relevant first.' + extraText + subjText
      : ((wantVideo && !TR) || (wantBook && !BOOK) ? 'Searching the video transcripts and the book… ' : '') + 'No mentions of “' + clean + '” ' + scopeText() + '.' + (on.length && items.length ? ' Press Clear to see ' + items.length + ' source' + (items.length === 1 ? '' : 's') + ' across the site.' : ' Try a shorter or different word.'));
    // Nested results (D, 25 Nov 2026): one section per kind, the same kinds as the lozenges, in the order videos, AMA sessions,
    // writings, audio, the book. Each shows its three strongest results; its title or "See all" opens the rest, and
    // "Show fewer" at the bottom closes it again. With one kind chosen, its section opens in full.
    // Each source is one title row (D, 25 Nov 2026): click it to see where the word appears in it, click again to close.
    // The link to the source itself sits inside, as the title now opens and closes the row.
    var OPEN_LABEL = { video: 'Open the video page', ama: 'Open the video page', writings: 'Open', about: 'Open the page', all: 'Open', audio: 'Open the recording', book: 'About the book' };
    function openLinks(i) {
      if (i.kind === 'ama' || i.kind === 'video') return '<a href="' + esc(i.first || ytToPage(i.url)) + '">Open the video page: ' + (i.kind === 'ama' ? 'its questions and transcript' : 'its transcript') + ' →</a>';
      return '<a href="' + esc(i.url) + '"' + nt(i.url) + '>' + esc(OPEN_LABEL[i.kind] || 'Open') + ' →</a>';
    }
    function card(i) {
      var said = (i.snips || []).map(function (s) { return '<p>' + s + '</p>'; }).join('');
      var body = i.qa
        ? '<ol class="qlist">' + i.qa.slice(0, 6).map(function (x) { return '<li><a class="t" href="' + esc(ytToPage(x.it.url)) + '" aria-label="Play from ' + esc(x.it.t) + '">' + esc(x.it.t) + '</a> <span class="qsnip">' + snippet(x.it.text, x.hits, 0) + '</span></li>'; }).join('') + '</ol>' + (i.qa.length > 6 ? '<p class="small muted">and ' + (i.qa.length - 6) + ' more questions in this video</p>' : '') + (said ? '<p class="small muted said">In the recording:</p>' + said : '')
        : (i.html || said);
      var key = i.kind + '|' + i.title, open = !!OPENROW[key];
      var meta = i.n ? i.n + (near || i.vnear ? (i.n === 1 ? ' place' : ' places') : (i.n === 1 ? ' mention' : ' mentions')) + (i.credit ? ' · ' + i.credit : '') : (i.credit || '');
      return '<article class="result rrow' + (i.kind === 'book' ? ' result-book' : '') + (open ? ' open' : '') + '" data-key="' + esc(key) + '">' +
        '<h3><button type="button" class="rr-title" aria-expanded="' + open + '"><span class="rr-name">' + esc(i.title) + '</span><span class="rr-meta">' + esc(meta) + '</span></button></h3>' +
        '<div class="rr-body">' + body + '<p class="rr-open">' + openLinks(i) + '</p></div></article>';
    }
    var groups = [];
    shown.forEach(function (i) {
      var g = GROUP[i.kind] || [9, 'More'];
      var last = groups[groups.length - 1];
      if (!last || last.name !== g[1]) groups.push(last = { name: g[1], items: [] });
      last.items.push(i);
    });
    var single = selected().length === 1;
    if (clean !== lastQ) {   // coming back to the same search keeps what was open (28 Nov 2026)
      var kept = null; try { kept = JSON.parse(sessionStorage.getItem('culadasa-open') || 'null'); } catch (e) {}
      OPEN = kept && kept.q === clean ? kept.open : {}; OPENROW = kept && kept.q === clean ? kept.row : {}; lastQ = clean;
    }
    resultsEl.innerHTML = siteLinks(clean) + stageLink(clean) + (groups.length ? '<p class="rr-hint">Select a title to see where it’s mentioned.</p>' : '') + groups.map(function (g, gi) {
      var m = g.items.reduce(function (s, i) { return s + i.n; }, 0), extra = g.items.length - 4, open = single || extra <= 0 || !!OPEN[g.name];
      return '<section class="rgroup' + (open ? ' open' : '') + '" data-g="' + gi + '" data-name="' + esc(g.name) + '">' +
        '<h2 class="result-group"><button type="button" class="rg-toggle" aria-expanded="' + open + '">' + esc(g.name) + ' <span class="rg-count">' + g.items.length + ' source' + (g.items.length === 1 ? '' : 's') + ' · ' + m + (near ? (m === 1 ? ' place' : ' places') : (m === 1 ? ' mention' : ' mentions')) + '</span></button></h2>' +
        g.items.map(function (i, k) { return k < 4 ? card(i) : '<div class="rg-more">' + card(i) + '</div>'; }).join('') +
        (extra > 0 ? '<p class="rg-foot"><button type="button" class="linklike rg-all">Show all ' + g.items.length + ' in ' + esc(g.name) + '</button><button type="button" class="linklike rg-less">Show fewer</button></p>' : '') +
        '</section>';
    }).join('');
  }

  // A search for a stage ("stage 4", "stage four", "fourth stage") or for "ten stages" first offers that stage's page,
  // with a video to start with and all of Culadasa’s teachings on the topic (D, 25 Nov 2026; wording D, 4 Dec 2026)
  var STAGE_NAMES = ['Establishing a practice', 'Overcoming mind-wandering', 'Overcoming forgetting', 'Overcoming gross distraction and strong dullness',
    'Overcoming subtle dullness and increasing mindfulness', 'Subduing subtle distractions', 'Unifying the mind', 'Pacifying the senses',
    'Calming the intensity of meditative joy', 'Tranquility and equanimity'];   // named by what each stage achieves (D, 26 Nov 2026)
  var SW = ['one', 'two', 'three', 'four', 'five', 'six', 'seven', 'eight', 'nine', 'ten'];
  var SO = ['first', 'second', 'third', 'fourth', 'fifth', 'sixth', 'seventh', 'eighth', 'ninth', 'tenth'];
  // "On this site": pages of the site that match the search, above the results (D, 28 Nov 2026)
  function siteLinks(q) {
    var S = window.CULADASA_SITE || [], f = ' ' + fold(q).replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim() + ' ', hits = [];
    var base = location.pathname.indexOf('/topics/') >= 0 ? '../' : '';
    S.forEach(function (p) { if (p.w.some(function (w) { return f.indexOf(' ' + w + ' ') >= 0; }) && hits.length < 4) hits.push(p); });
    return hits.length ? '<p class="site-links"><span class="label">On this site</span> ' + hits.map(function (p) { return '<a href="' + base + p.u + '">' + esc(p.t) + ' →</a>'; }).join(' · ') + '</p>' : '';
  }
  function stageLink(q) {
    var f = fold(q).replace(/[^a-z0-9 ]/g, ' ').replace(/\s+/g, ' ').trim(), n = 0, m;
    if ((m = /^stage (10|[1-9]|[a-z]+)$/.exec(f))) n = /\d/.test(m[1]) ? +m[1] : SW.indexOf(m[1]) + 1;
    else if ((m = /^(?:the )?([a-z]+) stage$/.exec(f))) n = SO.indexOf(m[1]) + 1;
    var base = location.pathname.indexOf('/topics/') >= 0 || location.pathname.indexOf('/the-book/') >= 0 ? '../' : '';
    if (n >= 1 && n <= 10) {
      var W = SW[n - 1].charAt(0).toUpperCase() + SW[n - 1].slice(1);
      return '<p class="stage-callout"><a href="' + base + 'ten-stages/stage-' + n + '/"><strong>Stage ' + W + ': ' + esc(STAGE_NAMES[n - 1]) + '</strong> - a video to start with, and all of Culadasa’s teachings on this stage →</a></p>';
    }
    var T = window.CULADASA_TOPICS || {}, key = f.replace(/-/g, ' ').replace(/^the /, '');   // a topic word offers its page (28 Nov 2026)
    var tp = T[key] || (/s$/.test(key) && T[key.slice(0, -1)]) || (/es$/.test(key) && T[key.slice(0, -2)]);   // plurals too
    if (tp) return '<p class="stage-callout"><a href="' + base + 'learn/topics/' + tp[0] + '/"><strong>' + esc(tp[1]) + '</strong> - a video to start with, and all of Culadasa’s teachings on the topic →</a></p>';
    if (/^(the )?(10|ten) stages?$/.test(f)) return '<p class="stage-callout"><a href="' + base + 'ten-stages/"><strong>The ten stages</strong> - each stage with a video to start with, and all of Culadasa’s teachings on the stage →</a></p>';
    return '';
  }

  // Every video has its own page (D, 28 Nov 2026): results open it at the moment, and it plays there.
  function vpage(id, t) { return '../videos/' + id + '/' + (t ? '?t=' + t : ''); }
  function ytSecs(t) { if (/^\d+$/.test(t)) return +t; var s = 0; (t.match(/\d+[hms]/g) || []).forEach(function (p) { s += parseInt(p, 10) * { h: 3600, m: 60, s: 1 }[p.slice(-1)]; }); return s; }
  function ytToPage(u) { var m = /[?&]v=([\w-]{11})(?:.*?[?&]t=([0-9hms]+))?/.exec(u || ''); return m ? vpage(m[1], m[2] ? ytSecs(m[2]) : 0) : u; }

  function hms(s) { var h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60; return (h ? h + ':' + (m < 10 ? '0' : '') : '') + m + ':' + (x < 10 ? '0' : '') + x; }
  // the time stamp in force at a place in a transcript (marks: [position in text, seconds], in order)
  function timeAt(v, pos) {
    var lo = 0, hi = v.marks.length - 1;
    while (lo < hi) { var mid = (lo + hi + 1) >> 1; if (v.marks[mid][0] <= pos) lo = mid; else hi = mid - 1; }
    return v.marks.length ? v.marks[lo][1] : 0;
  }
  // Which places in a video a result shows (D, 29 Dec 2026; docs/CHAPTERS.md). Each video is divided into parts by subject
  // (v.ch: [start, end] in seconds; greetings and other housekeeping left out). The three parts in which the searched words
  // are said in the most minutes are shown, best first, each from the first time they are said in it. m: the minutes in
  // which they are said from there to the end of the part; n: how many minutes that is. Without parts: the first three places.
  var SNAP = 90;   // seconds
  function places(v, hits) {
    var out = [], last = -999, k, t;
    if (!v.ch || !v.ch.length) {
      for (k = 0; k < hits.length && out.length < 3; k++) {
        if (hits[k][0] - last < 260) continue;
        last = hits[k][0]; out.push({ k: k, t: timeAt(v, hits[k][0]), m: 1, n: 0 });
      }
      return out;
    }
    var by = {}, c = 0;
    for (k = 0; k < hits.length; k++) {
      t = timeAt(v, hits[k][0]);
      while (c < v.ch.length - 1 && t >= v.ch[c][1]) c++;
      var inside = t >= v.ch[c][0] && t < v.ch[c][1], g = inside ? by[c] : null;
      if (!inside) {   // said during housekeeping: a place of its own, as before
        if (hits[k][0] - last < 260) continue;
        last = hits[k][0]; out.push({ k: k, t: t, m: 1, n: 0 }); continue;
      }
      if (!g) {
        // The part's play point is where he begins the question or the subject (D, 30 Dec 2026; docs/CHAPTERS.md). When
        // the words are first said within a minute and a half of it, the place starts there, so the listener hears
        // the question from its first words; otherwise it starts where the words are said. The times in the
        // transcript are about ten seconds apart, hence the ten seconds' allowance.
        var pp = v.ch[c][2], from = (pp != null && t >= pp - 10 && t - pp <= SNAP) ? pp : t;
        g = by[c] = { k: k, t: from, m: 0, n: Math.max(1, Math.ceil((v.ch[c][1] - from) / 60)), mins: {} }; out.push(g);
      }
      var mn = Math.floor(Math.max(0, t - g.t) / 60);
      if (!g.mins[mn]) { g.mins[mn] = 1; g.m++; }
    }
    out.sort(function (a, b) { return b.m - a.m || a.t - b.t; });
    return out.slice(0, 3);
  }
  // Search by subject (D, 30 Dec 2026; docs/SEARCH_RANKING.md). A question is often asked in words he does not use
  // ("sleepy" for his "dullness"), so the videos are also searched by what each part is about. For each part the data
  // holds two lists of words, neither of them his words (docs/CHAPTERS.md): v.ch[c][4], the words of the part's label,
  // summary and subjects from the chapter readings; and v.ch[c][5], the words of each search that the part was judged
  // the right answer to (tools/data/chapters_questions.json), the searches separated by "|".
  // Each word of the question (common ones left out) counts by its rarity among the parts. A part's score is
  //   SUBJ_WQ x the best match with one of its searches  +  SUBJ_WS x the share of the question found in its summary words,
  // where a match with a search is the share of the question found in it, times the square root of the share of the
  // search's own words that the question has. Parts scoring SUBJ_TAU or more count; those within SUBJ_FRAC of the
  // best, in at most SUBJ_MAX videos, are used.
  // A word of the question matches itself and its regular endings here, not every longer word that begins with it:
  // "count" must not find "counterpart".
  function subjRe(arr, i) {
    var w = arr[i], r = wordRe(arr, i), f = forms(w), m;
    if (f && r === f) return r;
    if (r === w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') && /^[a-z]+$/.test(w)) {
      if ((m = /^(.+[^aeiou])y$/.exec(w))) return m[1] + '(?:y|ies|ied)(?![a-z0-9À-ɏḀ-ỿ])';        // body: bodies
      if (/[^aeiou][aeiou][bdgmnprt]$/.test(w)) return w + '(?:' + w.slice(-1) + ')?' + ENDS;      // sit: sitting
    }
    return r + ENDS;
  }
  var LIGHT = {};
  ('deal dealing know need needs use using feel feeling feels like okay ok best good better way ways make making makes help helps work works ' +
   'stop going coming come comes thing things lot bit want wants try trying mean means happen happens happening take takes long right').split(' ').forEach(function (w) { LIGHT[w] = 1; });
  function bySubject(qm) {
    var words = fold(qm).split(/\s+/).filter(function (w) { return w && !STOP[w.replace(/['’]/g, '')]; });
    if (words.length < SUBJ_MIN) return [];
    var res = words.map(function (w, i, arr) { return new RegExp(subjRe(arr, i), 'g'); });
    var has = function (r, f) { var m; r.lastIndex = 0; while ((m = r.exec(f))) { if (m[0] === '') { r.lastIndex++; continue; } if (!isLetter(f[m.index - 1])) return true; } return false; };
    var rows = [], df = words.map(function () { return 0; });
    TR.forEach(function (v) {
      (v.ch || []).forEach(function (c, ci) {
        if (c[4] == null) return;
        if (c.f == null) { c.f = fold(c[4]); c.q = c[5] ? fold(c[5]).split('|').map(function (g) { return { f: g, n: g.split(' ').length }; }) : []; }
        if (c.o == null) c.o = c[3] >= 0 ? v.f.substr(c[3], SUBJ_OPEN) : '';
        var inS = res.map(function (r) { return has(r, c.f); }), inO = res.map(function (r) { return has(r, c.o); }), any = inS.slice();
        var qs = c.q.map(function (g) { var h = res.map(function (r) { return has(r, g.f); }); h.forEach(function (x, i) { if (x) any[i] = true; }); return h; });
        any.forEach(function (x, i) { if (x) df[i]++; });
        rows.push({ v: v, c: ci, inS: inS, inO: inO, qs: qs });
      });
    });
    if (!rows.length) return [];
    // a word of the question counts by its rarity among the parts; a general word ("deal", "need", "help") for SUBJ_LIGHT of that
    var N = rows.length, idf = df.map(function (n, i) { return Math.log(1 + (N - n + .5) / (n + .5)) * (LIGHT[words[i]] ? SUBJ_LIGHT : 1); }), tot = idf.reduce(function (a, b) { return a + b; }, 0), out = [];
    rows.forEach(function (r) {
      var cov = 0, open = 0, best = 0;
      r.inS.forEach(function (x, i) { if (x) cov += idf[i]; });
      r.inO.forEach(function (x, i) { if (x) open += idf[i]; });
      r.qs.forEach(function (h, k) {
        var rec = 0, m = 0; h.forEach(function (x, i) { if (x) { rec += idf[i]; m++; } });
        if (m) best = Math.max(best, rec / tot * Math.pow(Math.min(1, m / r.v.ch[r.c].q[k].n), SUBJ_PREC));
      });
      r.score = SUBJ_WQ * best + SUBJ_WS * cov / tot + SUBJ_WO * open / tot;
      if (r.score >= SUBJ_TAU) out.push(r);
    });
    out.sort(function (a, b) { return b.score - a.score || a.v.id.localeCompare(b.v.id) || a.c - b.c; });
    return out;
  }
  if (TUNE.debug) window.CULADASA_SUBJECT = function (q) { return bySubject(q).slice(0, 6).map(function (r) { return [r.v.id, r.v.ch[r.c][2], +r.score.toFixed(3)]; }); };
  function idOf(i) { var m; return i.vid || ((m = /\/videos\/([\w-]{11})\//.exec(i.url || '') || /[?&]v=([\w-]{11})/.exec(i.url || '')) ? m[1] : null); }
  // The parts found by subject become places in their videos: first in the video's list, from the part's play point,
  // with his words from there. A video with no mention of the searched words is added as a result of its own.
  function addBySubject(items, qm) {
    var found = bySubject(qm); if (!found.length) return;
    var best = found[0].score, byVid = {}, amaTitle = {}, seen = {}, nv = 0;
    items.forEach(function (i) { var id = (i.kind === 'video' || i.kind === 'ama') && idOf(i); if (id) byVid[id] = i; });
    DATA.qna.forEach(function (q) { if (q.video) amaTitle[q.video] = q.title; });
    found.forEach(function (r) {
      if (r.score < SUBJ_FRAC * best) return;
      var v = r.v, c = v.ch[r.c], id = v.id, t = c[2], it = byVid[id];
      if (seen[id] === undefined) { if (nv >= SUBJ_MAX) return; nv++; seen[id] = 0; }
      if (seen[id] >= 2) return;
      var at = seen[id]++;   // the video's best part goes first, its second-best after it
      if (!it) {
        it = byVid[id] = { kind: amaTitle[id] ? 'ama' : 'video', label: amaTitle[id] ? 'AMA' : 'Video', title: amaTitle[id] || v.title, url: vpage(id, amaTitle[id] ? 0 : t),
          n: 0, len: v.text.length, credit: 'Transcript', snips: [], plt: [], vid: id, subj: true, titleHit: false };
        items.push(it);
      }
      it.snips = it.snips || []; it.plt = it.plt || [];
      var k = it.plt.indexOf(t), html;
      if (k >= 0) { html = it.snips[k]; it.snips.splice(k, 1); it.plt.splice(k, 1); }   // already a place: it keeps its marked words
      else {
        var pos = c[3] >= 0 ? c[3] : 0;
        if (c[3] < 0) for (var m = 0; m < v.marks.length && v.marks[m][1] <= t; m++) pos = v.marks[m][0];
        html = '<a class="tstamp" href="' + vpage(id, t) + '" aria-label="Play from ' + hms(t) + '">' + hms(t) + '</a> ' + esc(v.text.slice(pos, pos + 250).replace(/\s+/g, ' ')) + '…';
      }
      it.snips.splice(at, 0, html); it.plt.splice(at, 0, t);
      it.snips = it.snips.slice(0, 3); it.plt = it.plt.slice(0, 3);
      if (!at) { it.first = vpage(id, t); if (it.kind === 'video') it.url = it.first; it.cs = r.score; }
    });
  }
  function loadBook() {
    if (bookLoading) return; bookLoading = true;
    fetch('../data/book.json').then(function (r) { return r.json(); }).then(function (d) {
      d.keys = Object.keys(d.words).sort(); d.stopSet = {}; (d.stop || []).forEach(function (w) { d.stopSet[w] = 1; }); BOOK = d;
      if (input.value.trim()) search(input.value.trim());
    }).catch(function () { bookLoading = false; });
  }
  function bookPlace(l, full) {
    var p = BOOK.pages[l[0]], h = l[1] >= 0 ? BOOK.headings[l[1]] : '';
    var where = [p[1], p[2]].filter(Boolean).join(': ');
    return 'p. ' + esc(p[0]) + (where ? ' · ' + esc(where) : '') + (h && h !== p[2] ? ' · ' + esc(h) : '') + (full ? ' · paragraph ' + l[2] + ', line ' + l[3] : '');
  }
  function markIn(text, q) {
    var h = matcher(q)(text, fold(text)), out = '', pos = 0;
    h.forEach(function (x) { out += esc(text.slice(pos, x[0])) + '<mark>' + esc(text.slice(x[0], x[1])) + '</mark>'; pos = x[1]; });
    return out + esc(text.slice(pos));
  }
  var BOOK_STOP = { the: 1, and: 1, for: 1, are: 1, but: 1, not: 1, you: 1, all: 1, can: 1, was: 1, his: 1, her: 1, what: 1, how: 1, why: 1, when: 1, does: 1, with: 1, this: 1, that: 1, from: 1, into: 1, about: 1, there: 1, their: 1, which: 1, who: 1, will: 1, would: 1, should: 1, could: 1 };
  function bookItem(q) {
    var fq = fold(q).replace(/[^a-z0-9'\- ]/g, ' ').replace(/\s+/g, ' ').trim();
    if (!fq) return null;
    var item = { kind: 'book', label: 'The Mind Illuminated', title: 'The Mind Illuminated - in the book', url: '../the-book/', credit: 'Not on this site: find it in your copy · ' + 'first edition, 2015' };
    var term = null, tries = [fq];
    SYN.forEach(function (g) { if (g.indexOf(fq) >= 0) tries = tries.concat(g); });   // "jana" also tries jhana and dhyana
    BOOK.terms.forEach(function (t) { if (!term && t.f.some(function (f) { return tries.some(function (x) { return f === x || f + 's' === x || x + 's' === f; }); })) term = t; });
    if (term) {
      var ph = term.ph.map(function (x) { return '<p class="bookph">“' + markIn(x[1], q) + '”<br><span class="small muted">' + bookPlace(term.loc[x[0]], true) + '</span></p>'; }).join('');
      var all = term.loc.slice(0, 40).map(function (l) { return '<span title="' + bookPlace(l, true).replace(/"/g, '&quot;') + '">' + esc(BOOK.pages[l[0]][0]) + '</span>'; }).join(', ');
      item.n = term.n;
      item.html = ph + '<p class="small bookall"><strong>All ' + term.n + ' places, by page:</strong> ' + all + (term.n > 40 ? ' and ' + (term.n - 40) + ' more' : '') + '.</p>';
      return item;
    }
    // common words ("what", "between") are not in the book's index, so they are left out of the search, as they are elsewhere
    var words = fq.split(' ').filter(function (w) { return w.length > 2 && !BOOK_STOP[w] && !BOOK.stopSet[w]; });
    if (!words.length) return null;
    var pages = null;
    for (var i = 0; i < words.length; i++) {
      var w = words[i], set = {};
      // word start, like the rest of the search: "awaken" also finds "awakening"
      var lo = 0, hi = BOOK.keys.length;
      while (lo < hi) { var mid = (lo + hi) >> 1; if (BOOK.keys[mid] < w) lo = mid + 1; else hi = mid; }
      for (var k = lo; k < BOOK.keys.length && BOOK.keys[k].indexOf(w) === 0; k++) BOOK.words[BOOK.keys[k]].forEach(function (p) { set[p] = 1; });
      var list = Object.keys(set).map(Number);
      pages = pages === null ? list : pages.filter(function (p) { return set[p]; });
      if (!pages.length) return null;
    }
    pages.sort(function (a, b) { return a - b; });
    item.n = pages.length;
    item.html = '<p class="small bookall"><strong>On ' + pages.length + ' page' + (pages.length === 1 ? '' : 's') + ':</strong> ' +
      pages.slice(0, 40).map(function (p) { var P = BOOK.pages[p]; return esc(P[0]) + (P[2] || P[1] ? ' <span class="muted">(' + esc(P[2] || P[1]) + ')</span>' : ''); }).join(', ') +
      (pages.length > 40 ? ' and ' + (pages.length - 40) + ' more' : '') + '.</p>';
    return item;
  }

  function loadTranscripts() {
    if (trLoading) return; trLoading = true;
    fetch('../data/transcripts.json').then(function (r) { return r.json(); }).then(function (d) {
      d.videos.forEach(function (v) { v.f = fold(v.text); });
      TR = d.videos;
      if (input.value.trim()) search(input.value.trim());
    }).catch(function () { trLoading = false; });
  }

  function keep() { try { sessionStorage.setItem('culadasa-open', JSON.stringify({ q: lastQ, open: OPEN, row: OPENROW })); } catch (e) {} }
  resultsEl.addEventListener('click', function (e) { setTimeout(keep, 0); });
  resultsEl.addEventListener('click', function (e) {
    var t = e.target.closest('.rr-title');
    if (t) { var row = t.closest('.rrow'), o = !row.classList.contains('open'); row.classList.toggle('open', o); t.setAttribute('aria-expanded', o); OPENROW[row.getAttribute('data-key')] = o; return; }
    var b = e.target.closest('.rg-toggle, .rg-all, .rg-less'); if (!b) return;
    var sec = b.closest('.rgroup'), open = b.classList.contains('rg-less') ? false : b.classList.contains('rg-all') ? true : !sec.classList.contains('open');
    sec.classList.toggle('open', open);
    OPEN[sec.getAttribute('data-name')] = open;
    sec.querySelector('.rg-toggle').setAttribute('aria-expanded', open);
    var target = b.classList.contains('rg-all') ? sec.querySelector('.rg-more .rr-title') : b.classList.contains('rg-less') ? sec.querySelector('.rg-all') : null; if (target) target.focus({ preventScroll: true });   // round 2, 27 Nov 2026
    if (!open) sec.scrollIntoView({ block: 'start', behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth' });
  });

  function drawFilters(counts) {
    var had = document.activeElement && filtersEl.contains(document.activeElement) ? document.activeElement.getAttribute('data-k') : null;
    var searched = counts.all !== undefined;   // before a search the pills show without numbers
    filtersEl.innerHTML = '<button type="button" class="scope-all" data-k="all" aria-pressed="' + !selected().length + '">All' + (searched ? ' <span class="muted">' + counts.all + '</span>' : '') + '</button>' + KINDS.map(function (k) {
      return '<button type="button" data-k="' + k[0] + '" aria-pressed="' + !!SEL[k[0]] + '">' + esc(k[1]) + (searched ? ' <span class="muted">' + (counts[k[0]] || 0) + '</span>' : '') + '</button>';
    }).join('') + '<button type="button" class="scope-clear" data-k="clear">Clear</button>';
    if (had) { var again = filtersEl.querySelector('[data-k="' + had + '"]'); if (again) again.focus(); }
    if (window.culadasaMarkScroll) window.culadasaMarkScroll();
  }
  filtersEl.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    var k = b.getAttribute('data-k');
    if (k === 'all') SEL = {}; else if (k === 'clear') { SEL = {}; input.value = ''; } else SEL[k] = !SEL[k];   // All: the whole site; Clear: start again
    go(false);
  });

  function drawCloud() {
    var nums = DATA.cloud.map(function (w) { return w[1]; }), max = Math.max.apply(null, nums), min = Math.min.apply(null, nums);
    var words = DATA.cloud.slice().sort(function (a, b) { return a[0].localeCompare(b[0]); });
    cloudEl.innerHTML = words.map(function (w) {
      var t = (Math.sqrt(w[1]) - Math.sqrt(min)) / (Math.sqrt(max) - Math.sqrt(min));
      var size = Math.round(15 + t * 31), tone = t > .55 ? 't3' : t > .25 ? 't2' : '';
      return '<button type="button" class="' + tone + '" style="font-size:' + size + 'px" title="' + w[1] + ' mentions">' + esc(w[0]) + '</button>';
    }).join(' ');
  }
  cloudEl.addEventListener('click', function (e) {
    var b = e.target.closest('button'); if (!b) return;
    input.value = b.textContent; go(true);
  });

  function go(scroll) {
    var q = input.value.trim(); LIMIT = 60;
    try { history.replaceState(null, '', q ? '?q=' + encodeURIComponent(q) + selected().map(function (k) { return '&type=' + k; }).join('') : location.pathname); } catch (e) {}
    search(q);
    if (q && scroll) resultsEl.scrollIntoView({ behavior: 'smooth', block: 'start' });
  }
  form.addEventListener('submit', function (e) { e.preventDefault(); go(true); });   // the chosen scope stays

  fetch('../data/topics.json').then(function (r) { return r.json(); }).then(function (d) {
    d.docs.forEach(function (x) { x.f = fold(x.text); });
    d.qna.forEach(function (s) { s.items.forEach(function (i) { i.f = fold(i.text); }); });
    DATA = d; drawCloud();
    var p = new URLSearchParams(location.search);
    p.getAll('type').join(',').toLowerCase().split(',').forEach(function (t) {
      t = ALIAS[t.trim()] || t.trim();
      if (KINDS.some(function (k) { return k[0] === t; })) SEL[t] = true;   // 'all' or unknown values leave the search site-wide
    });
    if (p.get('q')) { input.value = p.get('q'); search(p.get('q')); } else search('');
  }).catch(function () { statusEl.textContent = 'The teachings could not be loaded. Please reload the page.'; });
})();
