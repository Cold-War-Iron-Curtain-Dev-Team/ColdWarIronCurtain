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
//   {key, size:[w,h], background:'GFX_...', font:{name, fnt}, ui:{name, fnt}, ink:'P', link:'A',
//    text:{x,y,w,lines,lineHeight}, title:{x,y,w,format}, page:{x,y,w,format},
//    links:{x,y,w,slots,dy}, index:{x,y,w,rows,dy},
//    buttons:{prev:{x,y,sprite}, next:{...}, index:{...}, close:{...}},
//    boot:{x, y, sprite, sound}}  (optional)
// `boot` is a start-up cover: a one-shot strip defined twice, as sprite + 'a' and + 'b', that
// plays over the window the first time a country opens that edition and ends in a hole.
// Naming the other definition is the only way to restart a strip (measured 2026-12-16), and
// its transparencecheck holds clicks while a frame is opaque.
// `fnt` is the built .fnt (src/font.js) used for measuring. `font` sets the article text;
// `ui` (optional, else `font`) sets the title and page number; `label` (optional, else `ui`)
// sets the link and index buttons. Every title must fit its box and buttons.
const F = require('./font');
const P = require('./reference');

const CRLF = lines => lines.join('\r\n') + '\r\n';
const GAME_DATE = n => {
  const d = new Date(n * 86400000);
  return d.getUTCFullYear() + '.' + (d.getUTCMonth() + 1) + '.' + d.getUTCDate();
};

// Break paragraphs into lines no wider than `width` pixels in the given font. Links keep
// their colour code across the break; with no link colour (a 1-bit screen) they stay plain
// and are reached by the link buttons. Returns lines of {text (with colour codes), plain}.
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
        if (to && link && !open && /\S/.test(w)) { text += '\u00a7' + link; open = true; }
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

// Match CWIC's expanded layout for generated scripted GUI blocks.
function scriptLines(rows) {
  let depth=0;
  const output=[];
  for(const line of rows){
    if(line.startsWith('#')){output.push(line);continue}
    const tokens=line.match(/"[^"]*"|[{}]|[^\s{}]+/g)||[];
    for(let i=0;i<tokens.length;){
      let part=tokens[i++];
      if(part==='}')depth--;
      else{
        if(i+1>=tokens.length)throw Error('Incomplete scripted GUI expression: '+line);
        part+=' '+tokens[i++]+' '+tokens[i++];
      }
      output.push('\t'.repeat(depth)+part);
      if(part.endsWith('{'))depth++;
    }
  }
  if(depth)throw Error('Unbalanced scripted GUI');
  return output;
}

function build(pub, {machines, prefix = 'cwic_ref', blocTrigger = null, closeEffect = null, expanded = false}) {
  const files = {}, loc = [], sloc = [], fx = [], gui = [], sgui = [], boots = [];
  const v = name => prefix + '_' + name;                  // variable and effect names
  const K = name => prefix.toUpperCase() + '_' + name;     // localisation keys
  const byName = new Map(pub.articles.map(a => [a.name, a]));
  const report = {pages: 0, indexPages: 0, editions: {}};
  // Sections, in the order of their lowest article number (About 13, History 101, ...). With
  // two or more, the index is a contents card of sections and then a paged list per section,
  // so a long library is never one alphabetical run; with one, the index is that list.
  const lowest = name => Math.min(...pub.articles.filter(a => a.section === name).map(a => a.id));
  const sections = [...new Set(pub.articles.map(a => a.section))].sort((x, y) => lowest(x) - lowest(y));
  const flat = sections.length < 2;
  const inSection = s => flat ? '' : 'check_variable = { ' + v('section') + ' = ' + s + ' } ';

  // The date window of each revision: from its date to the day before the next one.
  const windows = a => a.revisions.map((r, i) => ({r, from: r.from, until: i + 1 < a.revisions.length ? a.revisions[i + 1].from - 1 : null}));
  const blocTest = e => blocTrigger ? (e.bloc === 'east' ? blocTrigger + ' = yes ' : 'NOT = { ' + blocTrigger + ' = yes } ') : '';
  // From hour 0 of `from` to the last hour of `until`: the game date moves every hour, so
  // "date > the day before" would already hold during that day.
  const dateTest = (from, until) => 'NOT = { date < ' + GAME_DATE(from) + ' } ' + (until !== null && until !== undefined ? 'date < ' + GAME_DATE(until + 1) + ' ' : '');

  for (const e of pub.editions) {
    const m = machines[e.machine];
    if (!m) throw new P.Diagnostic(e.file, e.line, 'No machine profile named ' + e.machine + '.');
    const eTest = dateTest(e.from, e.until) + blocTest(e);
    const ui = m.ui || m.font;
    const label = m.label || ui;
    const fits = (text, font, w, where) => { if (F.measure(font.fnt, text) > w - 1) throw new P.Diagnostic(where.file, where.line, 'The title "' + text + '" is wider than the ' + m.key + ' window\'s ' + w + ' px buttons and titles.'); };
    const pageText = [], titleText = [], pageNo = [], linkLabel = [...Array(m.links.slots)].map(() => []), linkGo = [...Array(m.links.slots)].map(() => []), linkWhen = [...Array(m.links.slots)].map(() => []);
    let pages = 0;
    const lasts = [];
    report.editions[e.key] = {pages: 0, last: lasts};
    for (const a of pub.articles) for (const {r, from, until} of windows(a)) {
      // A revision outside the edition's dates is never seen through it.
      if (until !== null && until < e.from) continue;
      if (from > e.until) continue;
      const lo = Math.max(from, e.from), hi = until === null ? e.until : Math.min(until, e.until);
      fits(a.title, ui, m.title.w, a);
      fits(a.title, label, Math.min(m.links.w, m.index.w), a);
      const shown = paginate(layout(r.paragraphs, m.font.fnt, m.text.w - 1, {link: m.link === undefined ? 'A' : m.link}), m.text.lines);
      // Links: inline links first, then SEE, without repeats.
      const targets = [...new Set([...r.paragraphs.flatMap(p => p.parts.filter(x => x.to).map(x => x.to)), ...r.see.map(s => s.to)])];
      if (targets.length > m.links.slots) throw new P.Diagnostic(r.file, r.line, 'This revision links to ' + targets.length + ' articles; the ' + m.key + ' window has room for ' + m.links.slots + '.');
      const when = 'check_variable = { ' + v('article') + ' = ' + a.id + ' } ' + dateTest(lo, hi) + blocTest(e);
      // The last page also answers for a page index past the end, which a revision with
      // fewer pages leaves behind when it replaces a longer one.
      shown.forEach((lines, i) => {
        const key = K(e.key + '_' + a.id + '_' + P.dateText(r.from).replace(/-/g, '') + '_' + i);
        const onPage = i === shown.length - 1 ? (i ? 'check_variable = { ' + v('page') + ' > ' + (i - 1) + ' } ' : '') : 'check_variable = { ' + v('page') + ' = ' + i + ' } ';
        loc.push(' ' + key + ':0 "' + locText(lines) + '"');
        pageText.push('\ttext = { trigger = { ' + when + onPage + '} localization_key = ' + key + ' }');
        pageNo.push('\ttext = { trigger = { ' + when + onPage + '} localization_key = ' + K('page_' + (i + 1) + '_of_' + shown.length) + ' }');
        pages++;
      });
      const titleKey = K('title_' + a.id);
      titleText.push('\ttext = { trigger = { ' + when + '} localization_key = ' + titleKey + ' }');
      targets.forEach((to, k) => {
        linkLabel[k].push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('title_' + byName.get(to).id) + ' }');
        linkGo[k].push('\t\tif = { limit = { ' + when + '} set_variable = { ' + v('target') + ' = ' + byName.get(to).id + ' } }');
        linkWhen[k].push('AND = { ' + when + '}');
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
    linkLabel.forEach((list, k) => dt(v(e.key + '_link' + k), list, K('blank')));
    fx.push(v(e.key + '_follow') + ' = {', '\t# Follow the link slot in ' + v('slot') + ' on the page in view.',
      ...linkGo.flatMap((list, k) => ['\tif = { limit = { check_variable = { ' + v('slot') + ' = ' + k + ' } }', ...list, '\t}']), '}');
    // The last page index of the article in view, for the next-page button.
    fx.push(v(e.key + '_last') + ' = {', '\tset_variable = { ' + v('last') + ' = 0 }',
      ...lasts.map(x => '\tif = { limit = { check_variable = { ' + v('article') + ' = ' + x.id + ' } ' + dateTest(x.from, x.until) + blocTest(e) + '} set_variable = { ' + v('last') + ' = ' + (x.pages - 1) + ' } }'), '}');

    // The index: what exists on a day, a page of rows at a time. A list changes only on the
    // days one of its entries first appears, so there is one table per such span. The span
    // tables of a section list cover only that section, so adding an article copies one list.
    const rows = m.index.rows, rowLabel = [...Array(rows)].map(() => []), rowGo = [...Array(rows)].map(() => []), rowWhen = [...Array(rows)].map(() => []), ilast = [];
    const spans = days => { const t = [...new Set([e.from, ...days.filter(d => d > e.from && d <= e.until)])].sort((x, y) => x - y); return t.map((lo, i) => [lo, i + 1 < t.length ? t[i + 1] - 1 : e.until]); };
    const firstOf = list => Math.min(...list.map(a => a.revisions[0].from));
    if (!flat) {
      // The contents card (section 0): one row per section that has an article on the day.
      for (const [lo, hi] of spans(sections.map(s => firstOf(pub.articles.filter(a => a.section === s))))) {
        const listed = sections.filter(s => firstOf(pub.articles.filter(a => a.section === s)) <= lo);
        if (listed.length > rows) throw new P.Diagnostic(pub.editions[0].file, pub.editions[0].line, 'The library has ' + listed.length + ' sections; the ' + m.key + ' contents card has room for ' + rows + '.');
        listed.forEach((s, row) => {
          const when = dateTest(lo, hi) + blocTest(e) + 'check_variable = { ' + v('section') + ' = 0 } ';
          const n = sections.indexOf(s) + 1;
          rowLabel[row].push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('section_' + n) + ' }');
          rowGo[row].push('\t\tif = { limit = { ' + when + '} set_variable = { ' + v('pick_section') + ' = ' + n + ' } }');
          rowWhen[row].push('AND = { ' + when + '}');
        });
      }
    }
    sections.forEach((name_, si) => {
      const s = si + 1, members = pub.articles.filter(a => a.section === name_);
      for (const [lo, hi] of spans(members.map(a => a.revisions[0].from))) {
        const listed = members.filter(a => a.revisions[0].from <= lo).sort((x, y) => x.title.localeCompare(y.title, 'en'));
        if (!listed.length) continue;
        const span = dateTest(lo, hi) + blocTest(e) + inSection(s);
        const count = Math.ceil(listed.length / rows);
        for (let at = 0; at < listed.length; at++) {
          const page = Math.floor(at / rows), row = at % rows, a = listed[at];
          const when = span + 'check_variable = { ' + v('ipage') + ' = ' + page + ' } ';
          rowLabel[row].push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('title_' + a.id) + ' }');
          rowGo[row].push('\t\tif = { limit = { ' + when + '} set_variable = { ' + v('target') + ' = ' + a.id + ' } }');
          rowWhen[row].push('AND = { ' + when + '}');
          if (row === 0) pageNo.push('\ttext = { trigger = { check_variable = { ' + v('article') + ' = 0 } ' + when + '} localization_key = ' + K('page_' + (page + 1) + '_of_' + count) + ' }');
        }
        report.indexPages = Math.max(report.indexPages, count);
        ilast.push('\tif = { limit = { ' + span + '} set_variable = { ' + v('last') + ' = ' + (count - 1) + ' } }');
      }
    });
    dt(v(e.key + '_pages'), pageNo, K('blank'));
    rowLabel.forEach((list, j) => dt(v(e.key + '_row' + j), list, K('blank')));
    fx.push(v(e.key + '_pick') + ' = {', ...rowGo.flatMap((list, j) => ['\tif = { limit = { check_variable = { ' + v('slot') + ' = ' + j + ' } }', ...list, '\t}']), '}');
    fx.push(v(e.key + '_ilast') + ' = {', '\tset_variable = { ' + v('last') + ' = 0 }', ...ilast, '}');

    // The window of this edition. One scripted window per edition: the game ignores
    // _visible on nested windows (measured 2026-12-15), so nothing here is nested.
    const name = prefix + '_' + e.key, gfxName = s_ => s_.startsWith('GFX_') ? s_ : 'GFX_' + s_;
    const box = (id, at, w, h, text, font = m.font, format = 'left') => ['\t\tinstantTextboxType = {', '\t\t\tname = "' + id + '"', '\t\t\tposition = { x = ' + at.x + ' y = ' + at.y + ' }',
      '\t\t\tfont = "' + font.name + '"', '\t\t\ttext = "' + text + '"', '\t\t\tmaxWidth = ' + w, '\t\t\tmaxHeight = ' + h, '\t\t\tformat = ' + format, '\t\t\talwaystransparent = yes', '\t\t}'];
    const button = (id, at, sprite, text, font = label) => ['\t\tbuttonType = {', '\t\t\tname = "' + id + '"', '\t\t\tposition = { x = ' + at.x + ' y = ' + at.y + ' }',
      '\t\t\tquadTextureSprite = "' + gfxName(sprite) + '"', ...(text ? ['\t\t\tbuttonText = "' + text + '"', '\t\t\tbuttonFont = "' + font.name + '"'] : []), '\t\t\tclicksound = click_default', '\t\t}'];
    const lh = m.text.lineHeight;
    gui.push('\tcontainerWindowType = {', '\t\tname = "' + name + '"', '\t\tposition = { x = ' + (m.position?.x ?? -Math.floor(m.size[0] / 2)) + ' y = ' + (m.position?.y ?? -Math.floor(m.size[1] / 2)) + ' }',
      '\t\torientation = ' + (m.orientation || 'CENTER'), '\t\tsize = { width = ' + m.size[0] + ' height = ' + m.size[1] + ' }', '\t\tmoveable = yes',
      '\t\tbackground = { name = "background" quadTextureSprite = "' + gfxName(m.background) + '" }',
      ...box('title', m.title, m.title.w, lh + 2, '[' + v(e.key + '_title') + ']', ui, m.title.format),
      ...box('heading', m.title, m.title.w, lh + 2, '[' + v('heading') + ']', ui, m.title.format),
      ...box('text', m.text, m.text.w, m.text.lines * lh + 2, '[' + v(e.key + '_text') + ']'),
      ...box('pageno', m.page, m.page.w, lh + 2, '[' + v(e.key + '_pages') + ']', ui, m.page.format),
      ...[...Array(m.links.slots)].flatMap((_, k) => button('link' + k, {x: m.links.x, y: m.links.y + k * m.links.dy}, m.links.sprite, '[' + v(e.key + '_link' + k) + ']')),
      ...[...Array(rows)].flatMap((_, j) => button('row' + j, {x: m.index.x, y: m.index.y + j * m.index.dy}, m.index.sprite, '[' + v(e.key + '_row' + j) + ']')),
      ...['prev', 'next', 'index', 'close'].flatMap(b => button(b, m.buttons[b], m.buttons[b].sprite)),
      // Declared last, so it draws over every other element of the window.
      ...(m.boot ? ['\t\ticonType = {', '\t\t\tname = "boot"', '\t\t\tposition = { x = ' + m.boot.x + ' y = ' + m.boot.y + ' }', '\t\t\tspriteType = "' + m.boot.sprite + 'a"', '\t\t}'] : []), '\t}');
    if (m.boot) {
      boots.push({e, m});
      sloc.push('defined_text = {', '\tname = ' + v(e.key + '_boot_img'), '\ttext = { trigger = { check_variable = { ' + v('boot_turn') + ' = 1 } } localization_key = ' + m.boot.sprite + 'b }',
        '\ttext = { localization_key = ' + m.boot.sprite + 'a }', '}');
    }
    const inIndex = 'check_variable = { ' + v('article') + ' = 0 }', inArticle = 'check_variable = { ' + v('article') + ' > 0 }';
    // One alternative a line: these lists grow with the library (a 250-article probe gave lines
    // of 190 KB written flat).
    const any = list => list.length ? 'OR = {\r\n\t\t\t\t' + list.join('\r\n\t\t\t\t') + '\r\n\t\t\t}' : 'always = no';
    // A section list has a page number and a way back to the contents card.
    const inList = flat ? null : 'check_variable = { ' + v('section') + ' > 0 }';
    const pageShown = flat ? '' : 'OR = { ' + inArticle + ' ' + inList + ' }';
    const backShown = flat ? inArticle : 'OR = { ' + inArticle + ' ' + inList + ' }';
    const rowPick = j => 'set_variable = { ' + v('slot') + ' = ' + j + ' } set_variable = { ' + v('target') + ' = 0 } ' + (flat ? '' : 'set_variable = { ' + v('pick_section') + ' = 0 } ') +
      v(e.key + '_pick') + ' = yes if = { limit = { check_variable = { ' + v('target') + ' > 0 } } ' + v('go') + ' = yes }' +
      (flat ? '' : ' else_if = { limit = { check_variable = { ' + v('pick_section') + ' > 0 } } set_variable = { ' + v('section') + ' = ' + v('pick_section') + ' } set_variable = { ' + v('ipage') + ' = 0 } }');
    sgui.push('\t' + name + ' = {', '\t\tcontext_type = player_context', '\t\tai_enabled = { always = no }', '\t\twindow_name = "' + name + '"',
      '\t\tvisible = { is_ai = no has_country_flag = ' + v('open') + ' ' + eTest + '}',
      '\t\ttriggers = {', '\t\t\ttitle_visible = { ' + inArticle + ' }', '\t\t\ttext_visible = { ' + inArticle + ' }', '\t\t\tpageno_visible = { ' + (flat ? 'always = yes' : pageShown) + ' }',
      '\t\t\theading_visible = { ' + inIndex + ' }', '\t\t\tindex_visible = { ' + backShown + ' }',
      ...linkWhen.map((list, k) => '\t\t\tlink' + k + '_visible = { ' + inArticle + ' ' + any(list) + ' }'),
      ...rowWhen.map((list, j) => '\t\t\trow' + j + '_visible = { ' + inIndex + ' ' + any(list) + ' }'),
      ...(m.boot ? ['\t\t\tboot_visible = { has_country_flag = ' + v('boot_' + e.key) + ' }'] : []), '\t\t}',
      '\t\teffects = {',
      ...[...Array(m.links.slots)].map((_, k) => '\t\t\tlink' + k + '_click = { set_variable = { ' + v('slot') + ' = ' + k + ' } ' + v('follow') + ' = yes }'),
      ...[...Array(rows)].map((_, j) => '\t\t\trow' + j + '_click = { ' + rowPick(j) + ' }'),
      '\t\t\tprev_click = { ' + v('prev') + ' = yes }', '\t\t\tnext_click = { ' + v('next') + ' = yes }', '\t\t\tindex_click = { ' + v('index') + ' = yes }',
      '\t\t\tclose_click = { ' + (closeEffect ? closeEffect + ' = yes' : v('close') + ' = yes') + ' }', '\t\t}',
      ...(m.boot ? ['\t\tproperties = { boot = { image = "[' + v(e.key + '_boot_img') + ']" } }'] : []), '\t}');
  }

  // Titles and page counts, shared by all editions.
  for (const a of pub.articles) loc.push(' ' + K('title_' + a.id) + ':0 "' + a.title.replace(/"/g, '\\"') + '"');
  const most = Math.max(1, report.indexPages, ...Object.values(report.editions).flatMap(x => x.last.map(y => y.pages)));
  // Section names, and the heading of the index: the section in view, else the contents card.
  if (!flat) {
    sections.forEach((s, i) => loc.push(' ' + K('section_' + (i + 1)) + ':0 "' + (s || 'Other').replace(/"/g, '\\"') + '"'));
    sloc.push('defined_text = {', '\tname = ' + v('heading'), ...sections.map((_, i) => '\ttext = { trigger = { ' + inSection(i + 1) + '} localization_key = ' + K('section_' + (i + 1)) + ' }'),
      '\ttext = { localization_key = ' + K('index_heading') + ' }', '}');
  } else sloc.push('defined_text = {', '\tname = ' + v('heading'), '\ttext = { localization_key = ' + K('index_heading') + ' }', '}');
  for (let n = 1; n <= most; n++) for (let i = 1; i <= n; i++) loc.push(' ' + K('page_' + i + '_of_' + n) + ':0 "' + i + ' of ' + n + '"');
  loc.push(' ' + K('blank') + ':0 ""');
  const inEdition = e => dateTest(e.from, e.until) + blocTest(e);
  // No $parameters$: CWIC notes they fail to load in this engine build. Callers set the
  // variable first: target (an article number) for go, slot for follow and the index rows.
  // Article 0 is the index; page is the article's page, ipage the index page.
  fx.unshift(
    v('go') + ' = {', '\t# Open the article numbered in ' + v('target') + ' at its first page.', '\tset_variable = { ' + v('article') + ' = ' + v('target') + ' }', '\tset_variable = { ' + v('page') + ' = 0 }', '}',
    // Index from an article opens the list of its section (at the first page if the reader
    // came from another section); Index from a section list opens the contents card.
    ...(flat ? [v('index') + ' = {', '\tset_variable = { ' + v('article') + ' = 0 }', '}'] : [v('index') + ' = {',
      '\tif = { limit = { check_variable = { ' + v('article') + ' > 0 } }', '\t\tset_temp_variable = { ' + v('was') + ' = ' + v('section') + ' }',
      ...sections.flatMap((s, i) => {
        const ids = pub.articles.filter(a => a.section === s).map(a => 'check_variable = { ' + v('article') + ' = ' + a.id + ' }');
        return ['\t\tif = { limit = { OR = { ' + ids.join(' ') + ' } } set_variable = { ' + v('section') + ' = ' + (i + 1) + ' } }'];
      }),
      '\t\tif = { limit = { NOT = { check_variable = { ' + v('section') + ' = ' + v('was') + ' } } } set_variable = { ' + v('ipage') + ' = 0 } }',
      '\t\tset_variable = { ' + v('article') + ' = 0 }', '\t}',
      '\telse = { set_variable = { ' + v('section') + ' = 0 } set_variable = { ' + v('ipage') + ' = 0 } }', '}']),
    v('next') + ' = {',
    '\tif = { limit = { check_variable = { ' + v('article') + ' = 0 } }', ...pub.editions.map(e => '\t\tif = { limit = { ' + inEdition(e) + '} ' + v(e.key + '_ilast') + ' = yes }'),
    '\t\tif = { limit = { check_variable = { ' + v('ipage') + ' < ' + v('last') + ' } } add_to_variable = { ' + v('ipage') + ' = 1 } }', '\t}',
    '\telse = {', ...pub.editions.map(e => '\t\tif = { limit = { ' + inEdition(e) + '} ' + v(e.key + '_last') + ' = yes }'),
    '\t\tif = { limit = { check_variable = { ' + v('page') + ' < ' + v('last') + ' } } add_to_variable = { ' + v('page') + ' = 1 } }', '\t}', '}',
    v('prev') + ' = {',
    '\tif = { limit = { check_variable = { ' + v('article') + ' = 0 } check_variable = { ' + v('ipage') + ' > 0 } } subtract_from_variable = { ' + v('ipage') + ' = 1 } }',
    '\telse_if = { limit = { check_variable = { ' + v('article') + ' > 0 } }',
    // A shorter revision may have left the page index past its end: come back from the last page.
    ...pub.editions.map(e => '\t\tif = { limit = { ' + inEdition(e) + '} ' + v(e.key + '_last') + ' = yes }'),
    '\t\tif = { limit = { check_variable = { ' + v('page') + ' > ' + v('last') + ' } } set_variable = { ' + v('page') + ' = ' + v('last') + ' } }',
    '\t\tif = { limit = { check_variable = { ' + v('page') + ' > 0 } } subtract_from_variable = { ' + v('page') + ' = 1 } }', '\t}', '}',
    v('follow') + ' = {', '\t# Follow the link in the slot numbered in ' + v('slot') + '.', '\tset_variable = { ' + v('target') + ' = 0 }',
    ...pub.editions.map(e => '\tif = { limit = { ' + inEdition(e) + '} ' + v(e.key + '_follow') + ' = yes }'),
    '\tif = { limit = { check_variable = { ' + v('target') + ' > 0 } } ' + v('go') + ' = yes }', '}');
  loc.push(' ' + K('index_heading') + ':0 "Index"');
  // Opening and closing. The first open of an edition by a country plays its start-up.
  fx.push(v('open') + ' = {', '\tset_country_flag = ' + v('open'),
    ...boots.flatMap(({e, m}) => ['\tif = {', '\t\tlimit = { ' + inEdition(e) + 'NOT = { has_country_flag = ' + v('seen_' + e.key) + ' } }',
      '\t\tset_country_flag = ' + v('seen_' + e.key), '\t\tset_country_flag = ' + v('boot_' + e.key),
      '\t\tif = { limit = { check_variable = { ' + v('boot_turn') + ' = 1 } } set_variable = { ' + v('boot_turn') + ' = 0 } }',
      '\t\telse = { set_variable = { ' + v('boot_turn') + ' = 1 } }', '\t\tset_variable = { ' + v('boot_day') + ' = global.num_days }',
      ...(m.boot.sound ? ['\t\tscoped_sound_effect = ' + m.boot.sound] : []), '\t}']), '}',
    v('close') + ' = {', '\tclr_country_flag = ' + v('open'), ...boots.map(({e}) => '\tclr_country_flag = ' + v('boot_' + e.key)), '}',
    v('toggle') + ' = {', '\tif = { limit = { has_country_flag = ' + v('open') + ' } ' + v('close') + ' = yes }', '\telse = { ' + v('open') + ' = yes }', '}');
  // True while some edition is in service: a host can fall back to something else before.
  const service = pub.editions.map(e => 'AND = { ' + inEdition(e) + '}');
  files['common/scripted_triggers/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.',
    v('in_service') + ' = {', '\tOR = { ' + (service.length ? service.join(' ') : 'always = no') + ' }', '}']);
  // A finished start-up is all hole, but a save loaded while its flag is set would play it
  // again (no on-action runs on load), so a daily tick puts it away after three game days.
  if (boots.length) files['common/on_actions/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.',
    'on_actions = {', '\ton_daily = {', '\t\teffect = {',
    ...boots.flatMap(({e}) => ['\t\t\tif = {', '\t\t\t\tlimit = { has_country_flag = ' + v('boot_' + e.key) + ' }',
      '\t\t\t\tset_temp_variable = { ' + v('boot_age') + ' = global.num_days }', '\t\t\t\tsubtract_from_temp_variable = { ' + v('boot_age') + ' = ' + v('boot_day') + ' }',
      '\t\t\t\tif = { limit = { check_variable = { ' + v('boot_age') + ' > 3 } } clr_country_flag = ' + v('boot_' + e.key) + ' }', '\t\t\t}']),
    '\t\t}', '\t}', '}']);
  files['interface/' + prefix + '.gui'] = CRLF(['guiTypes = {', ...gui, '}']);
  files['common/scripted_guis/' + prefix + '.txt'] = CRLF((expanded ? scriptLines : rows => rows)(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.', 'scripted_gui = {', ...sgui, '}']));
  files['common/scripted_localisation/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.', ...sloc]);
  files['common/scripted_effects/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.', ...fx]);
  files['localisation/english/' + prefix + '_l_english.yml'] = '\ufeffl_english:\r\n' + CRLF(loc);
  return {files, report};
}

module.exports = {layout, paginate, build, GAME_DATE};
