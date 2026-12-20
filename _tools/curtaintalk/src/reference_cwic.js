'use strict';
// Game export of a reference publication (src/reference.js) for Hearts of Iron IV.
//
// Article text stays text: it is laid out at build time in each machine's bitmap font and
// written to localisation, and the reader's text boxes pick their page by scripted
// localisation. Measured on 1.20.1 (2026-12-20): 2,000 pages in flat tables cost no
// measurable frame time, and a box one pixel wider than its widest line never wraps.
//
// Only permanent values are kept in a save: the article number (ARTICLE n) and the page
// index. The edition and the revision are read from the game date each frame, so a save
// opens the same article after any rebuild, and a revision appears on its own day.
//
// A machine profile describes one window:
//   {key, size:[w,h], background:'GFX_...', font:{name, fnt}, ink:'P', link:'A',
//    text:{x,y,w,lines,lineHeight}, title:{x,y,w}, page:{x,y,w},
//    links:{x,y,w,slots,dy}, index:{x,y,w,rows,dy},
//    buttons:{prev:{x,y,sprite}, next:{...}, index:{...}, close:{...}}}
// `fnt` is the built .fnt (src/font.js) used for measuring.
const F = require('./font');
const P = require('./reference');

const CRLF = lines => lines.join('\r\n') + '\r\n';
const GAME_DATE = n => {
  const d = new Date(n * 86400000);
  return d.getUTCFullYear() + '.' + (d.getUTCMonth() + 1) + '.' + d.getUTCDate();
};

// Break paragraphs into lines no wider than `width` pixels in the given font. Links keep
// their colour code across the break. Returns lines of {text (with colour codes), plain}.
function layout(paragraphs, fnt, width, {link = 'A'} = {}) {
  const lines = [];
  for (const [n, p] of paragraphs.entries()) {
    if (n) lines.push({text: '', plain: ''});
    // Words carry whether they belong to a link.
    const words = p.parts.flatMap(part => part.text.split(/(\s+)/).filter(Boolean).map(w => ({w, to: part.to || null})));
    let current = [], width_ = 0;
    const flush = () => {
      while (current.length && /^\s+$/.test(current.at(-1).w)) current.pop();
      if (!current.length) return;
      let text = '', open = false;
      for (const {w, to} of current) {
        if (to && !open && /\S/.test(w)) { text += '\u00a7' + link; open = true; }
        if (!to && open) { text += '\u00a7!'; open = false; }
        text += w;
      }
      if (open) text += '\u00a7!';
      lines.push({text, plain: current.map(x => x.w).join('')});
      current = []; width_ = 0;
    };
    for (const word of words) {
      if (/^\s+$/.test(word.w)) { if (current.length) { current.push({w: ' ', to: word.to}); width_ += F.measure(fnt, ' '); } continue; }
      const ww = F.measure(fnt, word.w);
      if (ww > width) throw new Error('The word "' + word.w + '" is wider than the text column.');
      if (width_ + ww > width && current.length) flush();
      current.push(word); width_ += ww;
    }
    flush();
  }
  return lines;
}

// Cut lines into pages of `count` lines; a page never starts with a blank line.
function paginate(lines, count) {
  const pages = [];
  let page = [];
  for (const l of lines) {
    if (!page.length && !l.plain) continue;
    page.push(l);
    if (page.length === count) { pages.push(page); page = []; }
  }
  if (page.length) pages.push(page);
  return pages;
}

// Localisation text: quotes and backslashes escaped, lines joined by \n.
const locText = lines => lines.map(l => l.text).join('\\n').replace(/"/g, '\\"');

function build(pub, {machines, prefix = 'cwic_ref', blocTrigger = null}) {
  const files = {}, loc = [], sloc = [], fx = [];
  const v = name => prefix + '_' + name;                  // variable and effect names
  const K = name => prefix.toUpperCase() + '_' + name;     // localisation keys
  const byName = new Map(pub.articles.map(a => [a.name, a]));
  const report = {pages: 0, editions: {}};

  // The date window of each revision: from its date to the day before the next one.
  const windows = a => a.revisions.map((r, i) => ({r, from: r.from, until: i + 1 < a.revisions.length ? a.revisions[i + 1].from - 1 : null}));
  const blocTest = e => blocTrigger ? (e.bloc === 'east' ? blocTrigger + ' = yes ' : 'NOT = { ' + blocTrigger + ' = yes } ') : '';
  const dateTest = (from, until) => 'date > ' + GAME_DATE(from - 1) + ' ' + (until !== null && until !== undefined ? 'date < ' + GAME_DATE(until + 1) + ' ' : '');

  for (const e of pub.editions) {
    const m = machines[e.machine];
    if (!m) throw new P.Diagnostic(e.file, e.line, 'No machine profile named ' + e.machine + '.');
    const eTest = dateTest(e.from, e.until) + blocTest(e);
    const pageText = [], titleText = [], pageNo = [], linkLabel = [...Array(m.links.slots)].map(() => []), linkGo = [...Array(m.links.slots)].map(() => []);
    let pages = 0;
    const lasts = [];
    report.editions[e.key] = {pages: 0, last: lasts};
    for (const a of pub.articles) for (const {r, from, until} of windows(a)) {
      // A revision outside the edition's dates is never seen through it.
      if (until !== null && until < e.from) continue;
      if (from > e.until) continue;
      const lo = Math.max(from, e.from), hi = until === null ? e.until : Math.min(until, e.until);
      const shown = paginate(layout(r.paragraphs, m.font.fnt, m.text.w - 1, {link: m.link}), m.text.lines);
      // Links: inline links first, then SEE, without repeats.
      const targets = [...new Set([...r.paragraphs.flatMap(p => p.parts.filter(x => x.to).map(x => x.to)), ...r.see.map(s => s.to)])];
      if (targets.length > m.links.slots) throw new P.Diagnostic(r.file, r.line, 'This revision links to ' + targets.length + ' articles; the ' + m.key + ' window has room for ' + m.links.slots + '.');
      const when = 'check_variable = { ' + v('article') + ' = ' + a.id + ' } ' + dateTest(lo, hi) + blocTest(e);
      shown.forEach((lines, i) => {
        const key = K(e.key + '_' + a.id + '_' + r.from + '_' + i);
        loc.push(' ' + key + ':0 "' + locText(lines) + '"');
        pageText.push('\ttext = { trigger = { ' + when + 'check_variable = { ' + v('page') + ' = ' + i + ' } } localization_key = ' + key + ' }');
        pages++;
      });
      const titleKey = K('title_' + a.id);
      titleText.push('\ttext = { trigger = { ' + when + '} localization_key = ' + titleKey + ' }');
      const countKey = K('pages_' + shown.length);
      pageNo.push('\ttext = { trigger = { ' + when + '} localization_key = ' + countKey + ' }');
      targets.forEach((to, k) => {
        linkLabel[k].push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('title_' + byName.get(to).id) + ' }');
        linkGo[k].push('\t\tif = { limit = { ' + when + '} set_variable = { ' + v('target') + ' = ' + byName.get(to).id + ' } }');
      });
      // Turning the page stops at this revision's last page.
      fx.push('# ' + e.key + ' ' + a.name + ' ' + P.dateText(r.from) + ': ' + shown.length + ' page(s)');
      lasts.push({id: a.id, from: lo, until: hi, pages: shown.length});
    }
    report.editions[e.key].pages = pages;
    report.pages += pages;
    const dt = (name, entries, fallback) => sloc.push('defined_text = {', '\tname = ' + name, ...entries, '\ttext = { localization_key = ' + fallback + ' }', '}');
    dt(v(e.key + '_text'), pageText, K('blank'));
    dt(v(e.key + '_title'), titleText, K('blank'));
    dt(v(e.key + '_pages'), pageNo, K('blank'));
    linkLabel.forEach((list, k) => dt(v(e.key + '_link' + k), list, K('blank')));
    fx.push(v(e.key + '_follow') + ' = {', '\t# Follow the link slot in ' + v('slot') + ' on the page in view.',
      ...linkGo.flatMap((list, k) => ['\tif = { limit = { check_variable = { ' + v('slot') + ' = ' + k + ' } }', ...list, '\t}']), '}');
    // The last page index of the article in view, for the next-page button.
    fx.push(v(e.key + '_last') + ' = {', '\tset_variable = { ' + v('last') + ' = 0 }',
      ...lasts.map(x => '\tif = { limit = { check_variable = { ' + v('article') + ' = ' + x.id + ' } ' + dateTest(x.from, x.until) + blocTest(e) + '} set_variable = { ' + v('last') + ' = ' + (x.pages - 1) + ' } }'), '}');
  }

  // Titles and page counts, shared by all editions.
  for (const a of pub.articles) loc.push(' ' + K('title_' + a.id) + ':0 "' + a.title.replace(/"/g, '\\"') + '"');
  const most = Math.max(1, ...Object.values(report.editions).flatMap(x => x.last.map(y => y.pages)));
  for (let n = 1; n <= most; n++) loc.push(' ' + K('pages_' + n) + ':0 "page [?' + v('page') + '|0] of ' + n + '"');
  loc.push(' ' + K('blank') + ':0 ""');
  // Page numbers start at 0 in the variable; show them from 1.
  fx.unshift(
    // No $parameters$: CWIC notes they fail to load in this engine build. Callers set
    // the variable first: target (an article number) for go, slot for follow.
    v('go') + ' = {', '\t# Open the article numbered in ' + v('target') + ' at its first page.', '\tset_variable = { ' + v('article') + ' = ' + v('target') + ' }', '\tset_variable = { ' + v('page') + ' = 0 }', '}',
    v('next') + ' = {', ...pub.editions.map(e => '\tif = { limit = { ' + dateTest(e.from, e.until) + blocTest(e) + '} ' + v(e.key + '_last') + ' = yes }'),
    '\tif = { limit = { check_variable = { ' + v('page') + ' < ' + v('last') + ' } } add_to_variable = { ' + v('page') + ' = 1 } }', '}',
    v('prev') + ' = {', '\tif = { limit = { check_variable = { ' + v('page') + ' > 0 } } subtract_from_variable = { ' + v('page') + ' = 1 } }', '}',
    v('follow') + ' = {', '\t# Follow the link in the slot numbered in ' + v('slot') + '.', '\tset_variable = { ' + v('target') + ' = 0 }',
    ...pub.editions.map(e => '\tif = { limit = { ' + dateTest(e.from, e.until) + blocTest(e) + '} ' + v(e.key + '_follow') + ' = yes }'),
    '\tif = { limit = { check_variable = { ' + v('target') + ' > 0 } } ' + v('go') + ' = yes }', '}');
  files['common/scripted_localisation/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.', ...sloc]);
  files['common/scripted_effects/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.', ...fx]);
  files['localisation/english/' + prefix + '_l_english.yml'] = '\ufeffl_english:\r\n' + CRLF(loc);
  return {files, report};
}

module.exports = {layout, paginate, build, GAME_DATE};
