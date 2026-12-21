'use strict';
// CurtainTalk reference publications: a library of dated articles read through period
// machines. The grammar is in LANGUAGE.md ("Reference publications"). Input is data only:
// files named by INCLUDE are read through the `read` callback the caller supplies.
//
//   PUBLICATION reference
//   INCLUDE history.ctp
//   EDITION print1949 FROM 1949-01-01 UNTIL 1973-01-31 ON bound_set BLOC west
//   SOURCE natotext "The North Atlantic Treaty" | https://www.nato.int/... | Article 5
//   RETIRED 5 6
//   ARTICLE 17 history.nato "A treaty across the Atlantic"
//     SECTION History
//     TAG USA
//     REVISION 1949-04-04
//       TEXT Twelve governments signed the treaty in Washington. ^natotext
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
const Reference = (() => {
  const LINK = /\[\[([a-z0-9_.-]+)(?:\|([^\]\n]+))?\]\]/g;
  const CITE = /(?:^|\s)\^([a-z][a-z0-9_]*)/g;
  const NAME = /^[a-z][a-z0-9_.-]*$/;
  const DATE = /^(\d{4})-(\d{2})-(\d{2})$/;
  const BLOCS = ['west', 'east'];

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

  // Parse a publication. `read(name)` returns the text of an included file.
  function compile(source, {file = '', read = null} = {}) {
    const pub = {name: '', editions: [], sources: {}, articles: [], retired: new Set(), tours: {}};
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
          case 'RETIRED':
            if (!words.length || words.some(w => !/^[1-9]\d*$/.test(w))) fail('RETIRED lists article numbers no longer in use.');
            words.forEach(w => pub.retired.add(Number(w)));
            break;
          case 'ARTICLE': {
            // ARTICLE number name "Title"
            const m = /^([1-9]\d*)\s+([a-z][a-z0-9_.-]*)\s+"((?:[^"\\]|\\.)+)"$/.exec(rest);
            if (article) fail('Close article ' + article.name + ' with END ARTICLE first.');
            if (!m) fail('Write ARTICLE number name "Title". The number is permanent: never reuse or renumber it.');
            article = {id: Number(m[1]), name: m[2], title: m[3].replace(/\\(.)/g, '$1'), section: '', tag: '', revisions: [], ...where};
            if (/[^\x20-\x7e]/.test(article.title)) fail('Titles are printable ASCII (house style).');
            revision = null;
            break;
          }
          case 'SECTION':
          case 'TAG':
            if (!article || revision) fail(op + ' belongs at the head of an article, before its first REVISION.');
            if (op === 'SECTION') article.section = rest;
            else { if (!/^[A-Z0-9]{3}$/.test(rest)) fail('TAG is a three-character country tag.'); article.tag = rest; }
            break;
          case 'REVISION': {
            if (!article) fail('REVISION belongs inside an article.');
            const from = day(rest, fail);
            const last = article.revisions.at(-1);
            if (last && from <= last.from) fail('Revisions follow each other in date order.');
            revision = {from, paragraphs: [], see: [], ...where};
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
          case 'END':
            if (rest !== 'ARTICLE' || !article) fail('END ARTICLE closes an open article.');
            if (!article.revisions.length) fail('Article ' + article.name + ' has no REVISION.');
            for (const r of article.revisions) if (!r.paragraphs.length) throw new Diagnostic(name, r.line, 'A revision needs at least one TEXT paragraph.');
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

  return {compile, at, day, dateText, Diagnostic};
})();
if (typeof module !== 'undefined') module.exports = Reference;
