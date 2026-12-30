'use strict';
// CurtainTalk reference publications: a library of dated articles read through period
// machines. The grammar is in LANGUAGE.md ("Reference publications"). Input is data only:
// files named by INCLUDE are read through the `read` callback the caller supplies.
//
//   PUBLICATION reference
//   INCLUDE history.ctp
//   EDITION print1949 FROM 1949-01-01 UNTIL 1973-01-31 ON bound_set BLOC west
//   SOURCE natotext "The North Atlantic Treaty" | https://www.nato.int/... | Article 5
//   PHOTO nato_sign "media/nato.webp" "NARA" "Public domain"
//   RETIRED 5 6
//   ARTICLE 17 history.nato "A treaty across the Atlantic"
//     SECTION History
//     TAG USA
//     REVISION 1949-04-04
//       TEXT Twelve governments signed the treaty in Washington. ^natotext
//       MEDIA nato_sign "Signing ceremony, 4 April 1949"
//       SEE country.usa
//     REVISION 1952-02-20
//       TEXT ... [[history.korea|the war in Korea]] ... ^natotext ^nato52
//   END ARTICLE
//   TOUR main history.nato history.korea
//
// What the checks guarantee, because the game and the period depend on them:
// - Article numbers are permanent: unique, positive, never a RETIRED number. A save keeps
//   the number, so reordering or adding articles never sends a reader elsewhere.
// - Every paragraph cites at least one declared SOURCE.
// - A revision shows from its date. A link or SEE in a revision may only name an article
//   that already has a revision on or before that date: no edition knows its future.
// - Text is printable ASCII, the house style (the game's fonts lack typographic dashes).
// - Editions of one bloc follow each other without gaps or overlaps.
// - Optional PHOTO/AUDIO/MOVIE cast entries use safe project-relative paths, and every
//   revision MEDIA/PLAY slot refers to a declared cast entry.
const Reference = (() => {
  const LINK = /\[\[([a-z0-9_.-]+)(?:\|([^\]\n]+))?\]\]/g;
  const CITE = /(?:^|\s)\^([a-z][a-z0-9_]*)/g;
  const NAME = /^[a-z][a-z0-9_.-]*$/;
  const MEDIA_KEY = /^[a-z][a-z0-9_]{0,47}$/;
  const DATE = /^(\d{4})-(\d{2})-(\d{2})$/;
  const BLOCS = ['west', 'east'];
  const MEDIA_KINDS = ['PHOTO', 'AUDIO', 'MOVIE'];

  const is = s => /^\uFEFF?(?:\s*(?:#[^\n]*)?\r?\n)*\s*PUBLICATION\s+[a-z][a-z0-9_.-]*\s*(?:#[^\n]*)?(?:\r?\n|$)/.test(s || '');

  class Diagnostic extends Error {
    constructor(file, line, message) {
      super((file ? file + ' ' : '') + 'line ' + line + ' · ' + message);
      this.name = 'CurtainTalkError';
      this.file = file;
      this.line = line;
    }
  }

  // A date as a day number, so dates compare as integers (proleptic Gregorian).
  function day(text, fail) {
    const m = DATE.exec(text || '');
    if (!m) fail('Expected a date written YYYY-MM-DD, not "' + (text || '') + '".');
    const [y, mo, d] = m.slice(1).map(Number);
    const t = Date.UTC(y, mo - 1, d);
    const back = new Date(t);
    if (back.getUTCFullYear() !== y || back.getUTCMonth() !== mo - 1 || back.getUTCDate() !== d) fail('No such date: ' + text + '.');
    return Math.round(t / 86400000);
  }
  const dateText = n => new Date(n * 86400000).toISOString().slice(0, 10);

  // Split a quoted-string line prefix into tokens while preserving escapes.
  function scanTokens(row, fail) {
    const out = [], re = /\s*(?:("(?:\\.|[^"\\])*")|([^\s"#]+)|(#.*$))/gy;
    while (re.lastIndex < row.trimEnd().length) {
      const m = re.exec(row);
      if (!m) fail('Check the quoted string.');
      if (m[3]) break;
      let value = m[2];
      if (m[1]) {
        try { value = JSON.parse(m[1]); }
        catch { fail('Use valid JSON string escapes.'); }
      }
      out.push(value);
    }
    return out;
  }

  // Split a paragraph into plain text and links, and collect its citations.
  function paragraph(text, fail) {
    const cites = [...text.matchAll(CITE)].map(m => m[1]);
    const body = text.replace(CITE, '').trim();
    if (!cites.length) fail('Every paragraph cites a source: end it with ^key.');
    if (!body) fail('A paragraph needs text before its citations.');
    if (/[^\x20-\x7e]/.test(body)) {
      const bad = [...body].find(c => /[^\x20-\x7e]/.test(c));
      fail('Text is printable ASCII (house style): found U+' + bad.codePointAt(0).toString(16).toUpperCase().padStart(4, '0') + '.');
    }
    const parts = [];
    let at = 0;
    for (const m of body.matchAll(LINK)) {
      if (at < m.index) parts.push({text: body.slice(at, m.index)});
      parts.push({text: m[2] || m[1], to: m[1]});
      at = m.index + m[0].length;
    }
    if (at < body.length) parts.push({text: body.slice(at)});
    if (parts.some(p => !p.to && /\[\[|\]\]/.test(p.text))) fail('A link is written [[article.name]] or [[article.name|words]].');
    return {parts, cites};
  }

  function validRelPath(p) {
    return !!p && !/[:\\\x00-\x1f]/.test(p) && p.split('/').every(seg => seg && seg !== '.' && seg !== '..');
  }

  function asciiCheck(str, label, fail) {
    if (/[^\x20-\x7e]/.test(str)) {
      const bad = [...str].find(c => /[^\x20-\x7e]/.test(c));
      fail(label + ' must be printable ASCII (house style): found U+' + bad.codePointAt(0).toString(16).toUpperCase().padStart(4, '0') + '.');
    }
  }

  // Parse a publication. `read(name)` returns the text of an included file.
  function compile(source, {file = '', read = null} = {}) {
    const pub = {name: '', editions: [], sources: {}, media: {}, articles: [], retired: new Set(), tours: {}};
    const seenFiles = new Set();
    parseFile(source, file, true);
    check(pub);
    return pub;

    function parseFile(text, name, top) {
      if (seenFiles.has(name)) throw new Diagnostic(name, 1, 'This file is included twice.');
      seenFiles.add(name);
      let article = null, revision = null, n = 0;
      const lines = text.replace(/^\uFEFF/, '').split(/\r\n?|\n/);
      for (const raw of lines) {
        n++;
        const line = n;
        const fail = message => { throw new Diagnostic(name, line, message); };
        const s = raw.trim();
        if (!s || s.startsWith('#')) continue;
        const [op, ...words] = s.split(/\s+/);
        const rest = s.slice(op.length).trim();
        const where = {file: name, line};
        switch (op) {
          case 'PUBLICATION':
            if (!top || pub.name) fail('PUBLICATION comes once, as the first command of the main file.');
            if (!NAME.test(rest)) fail('Name the publication in lower case letters, digits, dots and underscores.');
            pub.name = rest;
            break;
          case 'INCLUDE': {
            if (!pub.name) fail('Start the main file with PUBLICATION.');
            if (article) fail('INCLUDE goes between articles.');
            if (!read) fail('This tool cannot read included files.');
            if (!/^[\w./-]+\.ctp$/.test(rest) || rest.includes('..')) fail('Include a .ctp file beside or below this one.');
            const sub = name.includes('/') ? name.replace(/[^/]+$/, '') + rest : rest;
            parseFile(read(sub), sub, false);
            break;
          }
          case 'EDITION': {
            // EDITION key FROM date UNTIL date ON machine [BLOC west|east]
            const m = /^([a-z][a-z0-9_]*) FROM (\S+) UNTIL (\S+) ON ([a-z][a-z0-9_]*)(?: BLOC (\w+))?$/.exec(rest);
            if (!m) fail('Write EDITION key FROM YYYY-MM-DD UNTIL YYYY-MM-DD ON machine, optionally BLOC west or east.');
            const bloc = m[5] || 'west';
            if (!BLOCS.includes(bloc)) fail('BLOC is west or east.');
            const from = day(m[2], fail), until = day(m[3], fail);
            if (until < from) fail('An edition ends after it begins.');
            if (pub.editions.some(e => e.key === m[1])) fail('Edition ' + m[1] + ' is declared twice.');
            pub.editions.push({key: m[1], from, until, machine: m[4], bloc, ...where});
            break;
          }
          case 'SOURCE': {
            // SOURCE key "Title" | locator-or-url | detail
            const m = /^([a-z][a-z0-9_]*)\s+"((?:[^"\\]|\\.)+)"\s*(?:\|\s*(.*))?$/.exec(rest);
            if (!m) fail('Write SOURCE key "Title" | where to find it | page or detail.');
            if (pub.sources[m[1]]) fail('Source ' + m[1] + ' is declared twice.');
            const [where_, detail] = (m[3] || '').split(/\s*\|\s*/);
            if (!where_) fail('Say where the source can be found: a URL, an archive reference or a repository path.');
            pub.sources[m[1]] = {key: m[1], title: m[2].replace(/\\(.)/g, '$1'), where: where_, detail: detail || '', ...where};
            break;
          }
          case 'PHOTO':
          case 'AUDIO':
          case 'MOVIE': {
            if (article) fail(op + ' goes between articles.');
            const tok = scanTokens(rest, fail);
            const expectedMin = 4, expectedMax = op === 'PHOTO' ? 4 : 6;
            if (tok.length < expectedMin || tok.length > expectedMax) {
              fail(op === 'PHOTO'
                ? 'Write PHOTO key "path" "credit" "rights".'
                : 'Write ' + op + ' key "path" "credit" "rights" [startMs [endMs]].');
            }
            const [key, mediaPath, credit, rights, startRaw = '0', endRaw = '0'] = tok;
            if (!MEDIA_KEY.test(key || '')) fail('Invalid media key ' + key + '.');
            if (pub.media[key]) fail('Media ' + key + ' is declared twice.');
            if (!validRelPath(mediaPath)) fail('Use a project-relative media path.');
            if (!credit || !rights) fail('Include credit and rights for ' + key + '.');
            if (!/^\d+$/.test(String(startRaw)) || !/^\d+$/.test(String(endRaw))) fail('Media trim times must be integers in milliseconds.');
            const start = Number(startRaw), end = Number(endRaw);
            if (end && end <= start) fail('Media end time must exceed start time.');
            pub.media[key] = {key, kind: op, file: mediaPath, credit, rights, start, end, chapters: [], fileLoc: name, line};
            break;
          }
          case 'CHAPTER': {
            if (article) fail('CHAPTER goes between articles.');
            const tok = scanTokens(rest, fail);
            if (tok.length !== 4) fail('Write CHAPTER movieKey ms "Title" "Caption".');
            const [key, msRaw, title, caption] = tok;
            const mObj = pub.media[key];
            if (!mObj || mObj.kind !== 'MOVIE') fail('CHAPTER requires a declared MOVIE key.');
            if (!/^\d+$/.test(String(msRaw))) fail('Chapter time must be an integer in milliseconds.');
            const ms = Number(msRaw);
            const prev = mObj.chapters.at(-1);
            if (prev ? ms <= prev.ms : ms !== 0) fail('Chapters must increase from 0 ms.');
            asciiCheck(title, 'Chapter title', fail);
            asciiCheck(caption, 'Chapter caption', fail);
            mObj.chapters.push({ms, title, caption, file: name, line});
            break;
          }
          case 'RETIRED':
            if (!words.length || words.some(w => !/^[1-9]\d*$/.test(w))) fail('RETIRED lists article numbers no longer in use.');
            words.forEach(w => pub.retired.add(Number(w)));
            break;
          case 'ARTICLE': {
            // ARTICLE number name "Title"
            const m = /^([1-9]\d*)\s+([a-z][a-z0-9_.-]*)\s+"((?:[^"\\]|\\.)+)"$/.exec(rest);
            if (article) fail('Close article ' + article.name + ' with END ARTICLE first.');
            if (!m) fail('Write ARTICLE number name "Title". The number is permanent: never reuse or renumber it.');
            article = {id: Number(m[1]), name: m[2], title: m[3].replace(/\\(.)/g, '$1'), section: '', tag: '', revisions: [], end: line, ...where};
            asciiCheck(article.title, 'Titles', fail);
            revision = null;
            break;
          }
          case 'SECTION':
          case 'TAG':
            if (!article || revision) fail(op + ' belongs at the head of an article, before its first REVISION.');
            if (op === 'SECTION') { asciiCheck(rest, 'SECTION', fail); article.section = rest; }
            else { if (!/^[A-Z0-9]{3}$/.test(rest)) fail('TAG is a three-character country tag.'); article.tag = rest; }
            break;
          case 'REVISION': {
            if (!article) fail('REVISION belongs inside an article.');
            const from = day(rest, fail);
            const last = article.revisions.at(-1);
            if (last && from <= last.from) fail('Revisions follow each other in date order.');
            if (last) last.end = line - 1;
            revision = {from, paragraphs: [], see: [], media: [], end: line, ...where};
            article.revisions.push(revision);
            break;
          }
          case 'TEXT':
            if (!revision) fail('TEXT belongs inside a REVISION.');
            revision.paragraphs.push({...paragraph(rest, fail), ...where});
            break;
          case 'SEE':
            if (!revision) fail('SEE belongs inside a REVISION.');
            if (!words.length || words.some(w => !NAME.test(w))) fail('SEE lists article names.');
            revision.see.push(...words.map(to => ({to, ...where})));
            break;
          case 'MEDIA':
          case 'PLAY': {
            if (!revision) fail(op + ' belongs inside a REVISION.');
            const tok = scanTokens(rest, fail);
            if (tok.length < 1 || tok.length > (op === 'PLAY' ? 1 : 2)) {
              fail(op === 'PLAY' ? 'Write PLAY key.' : 'Write MEDIA key ["Caption"].');
            }
            const [key, caption = ''] = tok;
            if (!MEDIA_KEY.test(key || '')) fail('Invalid media key ' + key + '.');
            if (caption) asciiCheck(caption, 'Media caption', fail);
            revision.media.push({key, caption, shorthand: op === 'PLAY', ...where});
            break;
          }
          case 'END':
            if (rest !== 'ARTICLE' || !article) fail('END ARTICLE closes an open article.');
            if (!article.revisions.length) fail('Article ' + article.name + ' has no REVISION.');
            for (const r of article.revisions) if (!r.paragraphs.length) throw new Diagnostic(name, r.line, 'A revision needs at least one TEXT paragraph.');
            article.revisions.at(-1).end = line - 1;
            article.end = line;
            pub.articles.push(article);
            article = revision = null;
            break;
          case 'TOUR':
            if (article) fail('TOUR goes between articles.');
            if (words.length < 3 || !/^[a-z][a-z0-9_]*$/.test(words[0])) fail('Write TOUR key and at least two article names.');
            if (pub.tours[words[0]]) fail('Tour ' + words[0] + ' is declared twice.');
            pub.tours[words[0]] = {key: words[0], stops: words.slice(1), ...where};
            break;
          default:
            fail('Unknown command ' + op + '.');
        }
      }
      if (article) throw new Diagnostic(name, article.line, 'Article ' + article.name + ' has no END ARTICLE.');
      if (top && !pub.name) throw new Diagnostic(name, 1, 'Start the main file with PUBLICATION.');
    }
  }

  function check(pub) {
    const at = (o, message) => { throw new Diagnostic(o.file, o.line, message); };
    const byName = new Map(), byId = new Map();
    for (const a of pub.articles) {
      if (byName.has(a.name)) at(a, 'Article name ' + a.name + ' is used twice.');
      if (byId.has(a.id)) at(a, 'Article number ' + a.id + ' is used twice (also ' + byId.get(a.id).name + ').');
      if (pub.retired.has(a.id)) at(a, 'Article number ' + a.id + ' is retired. Take a new number.');
      byName.set(a.name, a); byId.set(a.id, a);
    }
    const firstSeen = name => byName.get(name)?.revisions[0].from;
    for (const a of pub.articles) for (const r of a.revisions) {
      const targets = [...r.paragraphs.flatMap(p => p.parts.filter(x => x.to).map(x => ({to: x.to, file: p.file, line: p.line}))), ...r.see];
      for (const t of targets) {
        if (!byName.has(t.to)) at(t, 'Unknown article ' + t.to + '.');
        if (t.to === a.name) at(t, 'An article does not link to itself.');
        if (firstSeen(t.to) > r.from) at(t, 'A revision of ' + dateText(r.from) + ' links to ' + t.to + ', which first appears on ' + dateText(firstSeen(t.to)) + '.');
      }
      for (const p of r.paragraphs) for (const c of p.cites) if (!pub.sources[c]) at(p, 'Unknown source ^' + c + '.');
      for (const m of r.media || []) {
        const entry = pub.media[m.key];
        if (!entry) at(m, 'Unknown media ' + m.key + '.');
        if (m.shorthand && entry.kind === 'PHOTO') at(m, 'PLAY expects AUDIO or MOVIE, not PHOTO ' + m.key + '.');
      }
    }
    for (const bloc of BLOCS) {
      const list = pub.editions.filter(e => e.bloc === bloc).sort((x, y) => x.from - y.from);
      for (let i = 1; i < list.length; i++) {
        if (list[i].from <= list[i - 1].until) at(list[i], 'Edition ' + list[i].key + ' overlaps ' + list[i - 1].key + '.');
        if (list[i].from > list[i - 1].until + 1) at(list[i], 'There is a gap before edition ' + list[i].key + '.');
      }
    }
    for (const t of Object.values(pub.tours)) for (const stop of t.stops) if (!byName.has(stop)) at(t, 'Tour ' + t.key + ' stops at unknown article ' + stop + '.');
    const used = new Set(pub.articles.flatMap(a => a.revisions.flatMap(r => r.paragraphs.flatMap(p => p.cites))));
    pub.unusedSources = Object.keys(pub.sources).filter(k => !used.has(k));
  }

  // What a reader sees on a given day: the edition in force and, per article, the latest
  // revision on or before that day. Articles without one yet are absent.
  function at(pub, date, bloc = 'west') {
    const d = typeof date === 'number' ? date : day(date, m => { throw new Error(m); });
    const edition = pub.editions.find(e => e.bloc === bloc && e.from <= d && d <= e.until) || null;
    const articles = [];
    for (const a of pub.articles) {
      const r = a.revisions.filter(x => x.from <= d).at(-1);
      if (r) articles.push({article: a, revision: r});
    }
    return {edition, articles};
  }

  function nextArticleId(pub) {
    return Math.max(0, ...pub.articles.map(a => a.id), ...pub.retired) + 1;
  }

  function dates(pub, bloc = 'west') {
    const set = new Set();
    for (const e of pub.editions) if (!bloc || e.bloc === bloc) set.add(e.from);
    for (const a of pub.articles) for (const r of a.revisions) set.add(r.from);
    return [...set].sort((x, y) => x - y);
  }

  function splitWithEol(source) {
    const eol = source.includes('\r\n') ? '\r\n' : source.includes('\r') ? '\r' : '\n';
    const hasTrailing = /(\r\n|\n|\r)$/.test(source);
    const lines = source.split(/\r\n|\n|\r/);
    if (hasTrailing) lines.pop();
    return {lines, eol, hasTrailing};
  }

  function replaceLine(source, line, newLine) {
    const {lines, eol, hasTrailing} = splitWithEol(source);
    if (!Number.isInteger(line) || line < 1 || line > lines.length) {
      throw new Diagnostic('', line || 0, 'Line ' + line + ' is out of range.');
    }
    lines[line - 1] = newLine;
    return lines.join(eol) + (hasTrailing ? eol : '');
  }

  function insertLines(source, beforeLine, newLines) {
    const {lines, eol, hasTrailing} = splitWithEol(source);
    const list = Array.isArray(newLines) ? newLines : [newLines];
    if (!Number.isInteger(beforeLine) || beforeLine < 1 || beforeLine > lines.length + 1) {
      throw new Diagnostic('', beforeLine || 0, 'Line ' + beforeLine + ' is out of range.');
    }
    lines.splice(beforeLine - 1, 0, ...list);
    return lines.join(eol) + (hasTrailing ? eol : '');
  }

  function session(pub, options = {}) {
    const saved = options.saved || {};
    const toDay = v => {
      if (typeof v === 'number' && Number.isFinite(v)) return Math.floor(v);
      if (typeof v === 'string' && DATE.test(v)) return day(v, m => { throw new Error(m); });
      return null;
    };
    let bloc = BLOCS.includes(saved.bloc) ? saved.bloc : BLOCS.includes(options.bloc) ? options.bloc : 'west';
    const defaultDate = () => {
      const ed = pub.editions.filter(e => e.bloc === bloc).sort((a, b) => a.from - b.from)[0];
      if (ed) return ed.from;
      const revDates = pub.articles.map(a => a.revisions[0]?.from).filter(Number.isFinite).sort((a, b) => a - b);
      return revDates[0] ?? day('1949-01-01', m => { throw new Error(m); });
    };
    let date = toDay(saved.date) ?? toDay(options.date) ?? defaultDate();
    const byId = new Map(pub.articles.map(a => [a.id, a]));
    const byName = new Map(pub.articles.map(a => [a.name, a]));
    let article = null, page = 0, ipage = 0, section = '', tour = null;
    let back = [], forward = [];
    const bookmarks = new Set((saved.bookmarks || []).filter(id => byId.has(id)));
    if (saved.tour && pub.tours[saved.tour]) tour = saved.tour;
    if (Number.isInteger(saved.article) && byId.has(saved.article)) {
      const visible = at(pub, date, bloc).articles.some(x => x.article.id === saved.article);
      if (visible) {
        article = saved.article;
        page = Math.max(0, Math.floor(saved.page || 0));
      }
    }
    ipage = Math.max(0, Math.floor(saved.ipage || 0));

    const pushBack = () => {
      back.push({article, page});
      if (back.length > 32) back.shift();
    };
    const resolveArticle = idOrName => {
      if (typeof idOrName === 'number') return byId.get(idOrName) || null;
      if (typeof idOrName === 'string' && /^\d+$/.test(idOrName)) return byId.get(Number(idOrName)) || null;
      return byName.get(idOrName) || null;
    };
    const existsOn = (a, d = date, b = bloc) => !!a && at(pub, d, b).articles.some(x => x.article.id === a.id);

    function view() {
      const snap = at(pub, date, bloc);
      const visibleMap = new Map(snap.articles.map(x => [x.article.id, x]));
      const allSorted = snap.articles.slice().sort((a, b) => a.article.title.localeCompare(b.article.title, 'en'));
      const sections = [...new Set(snap.articles.map(x => x.article.section).filter(Boolean))].sort((a, b) => a.localeCompare(b, 'en'));
      const articles = section ? allSorted.filter(x => x.article.section === section) : allSorted;
      const current = article !== null ? visibleMap.get(article) || null : null;
      let links = [], citations = [], media = [];
      if (current) {
        const rawLinks = [...new Set([
          ...current.revision.paragraphs.flatMap(p => p.parts.filter(x => x.to).map(x => x.to)),
          ...current.revision.see.map(s => s.to),
        ])];
        links = rawLinks.map(name => byName.get(name)).filter(a => a && visibleMap.has(a.id));
        const citeKeys = [...new Set(current.revision.paragraphs.flatMap(p => p.cites))];
        citations = citeKeys.map(k => pub.sources[k]).filter(Boolean);
        media = (current.revision.media || []).map(slot => ({
          ...slot,
          asset: pub.media[slot.key] || null,
        })).filter(m => m.asset);
      }
      const tourObj = tour ? pub.tours[tour] || null : null;
      const tourStops = tourObj ? tourObj.stops.map(n => byName.get(n)).filter(a => a && visibleMap.has(a.id)) : [];
      const tourIndex = current && tourStops.length ? tourStops.findIndex(a => a.id === current.article.id) : -1;
      return {
        date, dateText: dateText(date), bloc, edition: snap.edition,
        articles, sections, section, current, links, citations, media,
        page, ipage, tour, tourStops, tourIndex, bookmarks: [...bookmarks],
        canBack: back.length > 0, canForward: forward.length > 0,
      };
    }

    function setDate(newDate, newBloc = bloc) {
      const d = toDay(newDate);
      if (d === null) throw new Error('Expected a valid date YYYY-MM-DD.');
      if (!BLOCS.includes(newBloc)) throw new Error('BLOC must be west or east.');
      date = d;
      bloc = newBloc;
      ipage = 0;
      if (article !== null && !existsOn(byId.get(article))) {
        article = null;
        page = 0;
        return {switchedToIndex: true};
      }
      page = 0;
      return {switchedToIndex: false};
    }

    function open(idOrName) {
      const target = resolveArticle(idOrName);
      if (!target) return false;
      if (!existsOn(target)) return false;
      if (article === target.id) { page = 0; return true; }
      pushBack();
      forward = [];
      article = target.id;
      page = 0;
      return true;
    }

    function goIndex() {
      if (article !== null) {
        pushBack();
        forward = [];
        article = null;
        page = 0;
      }
      return true;
    }

    function stepHistory(from, to) {
      while (from.length) {
        const entry = from.pop();
        if (entry.article === null || existsOn(byId.get(entry.article))) {
          to.push({article, page});
          if (to.length > 32) to.shift();
          article = entry.article;
          page = entry.article === null ? 0 : Math.max(0, entry.page || 0);
          return true;
        }
      }
      return false;
    }

    function startTour(key) {
      if (!pub.tours[key]) return false;
      tour = key;
      const snap = at(pub, date, bloc);
      const visible = new Set(snap.articles.map(x => x.article.name));
      const first = pub.tours[key].stops.find(n => visible.has(n));
      return first ? open(first) : false;
    }

    function stepTour(delta = 1) {
      const activeKey = tour || Object.keys(pub.tours)[0];
      if (!activeKey || !pub.tours[activeKey]) return false;
      tour = activeKey;
      const snap = at(pub, date, bloc);
      const visible = new Set(snap.articles.map(x => x.article.name));
      const stops = pub.tours[activeKey].stops.filter(n => visible.has(n));
      if (!stops.length) return false;
      const curName = article !== null ? byId.get(article)?.name : null;
      const idx = curName ? stops.indexOf(curName) : -1;
      const nextIdx = idx < 0 ? (delta >= 0 ? 0 : stops.length - 1) : (idx + delta + stops.length) % stops.length;
      return open(stops[nextIdx]);
    }

    function setSection(sec = '') {
      section = sec;
      ipage = 0;
    }

    function setPage(p) { page = Math.max(0, Math.floor(p || 0)); }
    function setIndexPage(p) { ipage = Math.max(0, Math.floor(p || 0)); }

    function toggleBookmark() {
      if (article === null) return false;
      if (bookmarks.has(article)) { bookmarks.delete(article); return false; }
      bookmarks.add(article);
      return true;
    }

    function save() {
      return {date, bloc, article, page, ipage, tour, bookmarks: [...bookmarks]};
    }

    return {
      get date() { return date; },
      get dateText() { return dateText(date); },
      get bloc() { return bloc; },
      get article() { return article; },
      get page() { return page; },
      get ipage() { return ipage; },
      get section() { return section; },
      get tour() { return tour; },
      bookmarks,
      view, setDate, open, goIndex,
      back: () => stepHistory(back, forward),
      forward: () => stepHistory(forward, back),
      startTour, stepTour, setSection, setPage, setIndexPage, toggleBookmark, save,
    };
  }

  return {
    compile, at, day, dateText, Diagnostic, is,
    session, nextArticleId, dates, replaceLine, insertLines,
    BLOCS, MEDIA_KINDS,
  };
})();
if (typeof module !== 'undefined') module.exports = Reference;
