'use strict';
// Game export of a reference publication (src/reference.js) for Hearts of Iron IV.
//
// Article text stays text: it is laid out at build time in each machine's bitmap font and
// written to localisation, and the reader's text boxes pick their page by scripted
// localisation. Measured on 1.20.1 (2026-12-20): 2,000 pages in flat tables cost no
// measurable frame time, and a box one pixel wider than its widest line never wraps.
//
// Only permanent values are kept in a save: the article number (ARTICLE n), page index,
// and bounded back-history slots (back0..back5). The edition and the revision are read
// from the game date each frame, so a save opens the same article after any rebuild, and
// a revision appears on its own day.
//
// A machine profile describes one window:
//   {key, size:[w,h], background:'GFX_...', font:{name, fnt, dds?}, ink:'P', link:'A',
//    text:{x,y,w,lines,lineHeight}, title:{x,y,w}, page:{x,y,w},
//    section?:{x,y,w}, sources?:{x,y,w,lines}, media?:{x,y,w,h},
//    links:{x,y,w,slots,dy,sprite}, index:{x,y,w,rows,dy,sprite},
//    buttons:{prev:{x,y,sprite}, next:{...}, index:{...}, close:{...},
//             back?:{...}, sources?:{...}, tour_prev?:{...}, tour_next?:{...}}}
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
  const parsed = F.parseFnt(fnt);
  const spaceW = F.measure(parsed, ' ');
  const lines = [];
  for (const [n, p] of paragraphs.entries()) {
    if (n) lines.push({text: '', plain: ''});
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
      if (/^\s+$/.test(word.w)) { if (current.length) { current.push({w: ' ', to: word.to}); width_ += spaceW; } continue; }
      const ww = F.measure(parsed, word.w);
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

// Localisation text: quotes escaped, lines joined by \n.
const locText = lines => lines.map(l => l.text).join('\\n').replace(/"/g, '\\"');
const escLoc = s => String(s || '').replace(/"/g, '\\"');

function formatCitations(pub, revision) {
  const keys = [...new Set(revision.paragraphs.flatMap(p => p.cites))];
  const parts = keys.map(k => {
    const s = pub.sources[k];
    if (!s) return k;
    return s.detail ? s.title + ' (' + s.detail + ')' : s.title;
  });
  return parts.length ? 'Sources: ' + parts.join('; ') : '';
}

function build(pub, {machines, prefix = 'cwic_ref', blocTrigger = null, closeEffect = null, backDepth = 6, mediaBase = null, includeFonts = false} = {}) {
  if (machines?.mac1987 && Object.keys(machines).length === 1) return require('./mac_reference_cwic').build(pub, arguments[1]);
  const files = {}, loc = [], sloc = [], fx = [], gui = [], sgui = [], gfx = [], sounds = [];
  const fontDefs = [], emittedFonts = new Set(), emittedSprites = new Map(), emittedAudio = new Map(), loadedMedia = new Map();
  const v = name => prefix + '_' + name;
  const K = name => prefix.toUpperCase() + '_' + name;
  const byName = new Map(pub.articles.map(a => [a.name, a]));
  const report = {pages: 0, editions: {}, media: [], tours: [], fonts: []};
  const tourList = Object.values(pub.tours || {});
  const depth = Math.max(0, Math.floor(backDepth));

  const windows = a => a.revisions.map((r, i) => ({r, from: r.from, until: i + 1 < a.revisions.length ? a.revisions[i + 1].from - 1 : null}));
  const blocTest = e => blocTrigger ? (e.bloc === 'east' ? blocTrigger + ' = yes ' : 'NOT = { ' + blocTrigger + ' = yes } ') : '';
  const dateTest = (from, until) => 'date > ' + GAME_DATE(from - 1) + ' ' + (until !== null && until !== undefined ? 'date < ' + GAME_DATE(until + 1) + ' ' : '');
  const inEdition = e => dateTest(e.from, e.until) + blocTest(e);
  const gfxName = s_ => s_.startsWith('GFX_') ? s_ : 'GFX_' + s_;
  const dt = (name, entries, fallback) => sloc.push('defined_text = {', '\tname = ' + name, ...entries, '\ttext = { localization_key = ' + fallback + ' }', '}');

  let Media = null;
  if (mediaBase) Media = require('./media');

  function registerSprite(bytes, film = null, button = false) {
    const hash = Media.hash(bytes) + '/' + JSON.stringify(film) + '/' + button;
    if (emittedSprites.has(hash)) return emittedSprites.get(hash);
    const serial = emittedSprites.size;
    const name = 'GFX_' + prefix + '_m' + serial;
    const rel = 'gfx/interface/' + prefix + '/m' + serial + '.png';
    files[rel] = bytes;
    emittedSprites.set(hash, name);
    gfx.push(
      '\t' + (film ? 'frameAnimatedSpriteType' : 'spriteType') + ' = {',
      '\t\tname = "' + name + '"',
      '\t\ttexturefile = "' + rel + '"',
      ...(film ? ['\t\tnoOfFrames = ' + film.count, '\t\tanimation_rate_fps = ' + film.rate + '.0', '\t\tlooping = no', '\t\tplay_on_show = yes', '\t\tpause_on_loop = 0.0'] : []),
      ...(button ? ['\t\teffectFile = "gfx/FX/buttonstate.lua"'] : []),
      '\t}'
    );
    return name;
  }

  function registerAudio(asset, from = 0, ms = 0) {
    const bytes = Media.sound(asset, from, ms);
    const hash = Media.hash(bytes);
    if (!emittedAudio.has(hash)) {
      const name = prefix + '_a' + emittedAudio.size;
      const rel = 'events/' + name + '.wav';
      emittedAudio.set(hash, name);
      files['sound/' + rel] = bytes;
      sounds.push(
        'soundeffect = { name = ' + name + ' sounds = { sound = ' + name + ' } volume = 1.0 }',
        'sound = { name = "' + name + '" file = "' + rel + '" }'
      );
    }
    return emittedAudio.get(hash);
  }

  function getMedia(key) {
    if (!loadedMedia.has(key)) {
      const mObj = pub.media[key];
      const adapted = {...mObj, id: mObj.key};
      loadedMedia.set(key, Media.load(mediaBase, adapted));
    }
    return loadedMedia.get(key);
  }

  // Track all revision media slots across the publication for reporting even without mediaBase.
  for (const a of pub.articles) {
    for (const r of a.revisions) {
      for (const slot of r.media || []) {
        const asset = pub.media[slot.key];
        report.media.push({article: a.id, name: a.name, from: P.dateText(r.from), key: slot.key, kind: asset?.kind || '', file: asset?.file || '', caption: slot.caption || ''});
      }
    }
  }

  for (const e of pub.editions) {
    const m = machines[e.machine];
    if (!m) throw new P.Diagnostic(e.file, e.line, 'No machine profile named ' + e.machine + '.');
    const parsedFont = F.parseFnt(m.font.fnt);
    if (includeFonts && m.font.dds && !emittedFonts.has(m.font.name)) {
      emittedFonts.add(m.font.name);
      files['gfx/fonts/' + m.font.name + '.fnt'] = Buffer.isBuffer(m.font.fnt) ? m.font.fnt : Buffer.from(m.font.fnt, 'ascii');
      files['gfx/fonts/' + m.font.name + '.dds'] = m.font.dds;
      fontDefs.push(
        '\tbitmapfont = {',
        '\t\tname = "' + m.font.name + '"',
        '\t\tpath = "gfx/fonts/' + m.font.name + '"',
        '\t\tcolor = 0xffffffff',
        '\t}'
      );
      report.fonts.push(m.font.name);
    }

    const eTest = dateTest(e.from, e.until) + blocTest(e);
    const pageText = [], titleText = [], sectionText = [], sourcesText = [], pageNo = [];
    const linkLabel = [...Array(m.links.slots)].map(() => []);
    const linkGo = [...Array(m.links.slots)].map(() => []);
    const linkWhen = [...Array(m.links.slots)].map(() => []);
    const mediaIcons = [], mediaTriggers = [], mediaButtons = [], mediaClicks = [];
    const mediaSeen = new Set();
    let pages = 0;
    const lasts = [];
    report.editions[e.key] = {pages: 0, last: lasts};

    for (const a of pub.articles) for (const {r, from, until} of windows(a)) {
      if (until !== null && until < e.from) continue;
      if (from > e.until) continue;
      const lo = Math.max(from, e.from), hi = until === null ? e.until : Math.min(until, e.until);
      const shown = paginate(layout(r.paragraphs, parsedFont, m.text.w - 1, {link: m.link}), m.text.lines);
      const targets = [...new Set([...r.paragraphs.flatMap(p => p.parts.filter(x => x.to).map(x => x.to)), ...r.see.map(s => s.to)])];
      if (targets.length > m.links.slots) {
        throw new P.Diagnostic(r.file, r.line, 'This revision links to ' + targets.length + ' articles; the ' + m.key + ' window has room for ' + m.links.slots + '.');
      }
      const when = 'check_variable = { ' + v('article') + ' = ' + a.id + ' } ' + dateTest(lo, hi) + blocTest(e);
      shown.forEach((lines, i) => {
        const key = K(e.key + '_' + a.id + '_' + r.from + '_' + i);
        loc.push(' ' + key + ':0 "' + locText(lines) + '"');
        pageText.push('\ttext = { trigger = { ' + when + 'check_variable = { ' + v('page') + ' = ' + i + ' } } localization_key = ' + key + ' }');
        pages++;
      });
      titleText.push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('title_' + a.id) + ' }');
      sectionText.push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('section_' + a.id) + ' }');
      pageNo.push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('pages_' + shown.length) + ' }');

      const citeStr = formatCitations(pub, r);
      const citeKey = K(e.key + '_' + a.id + '_' + r.from + '_cites');
      if (m.sources) {
        const citeLines = paginate(layout([{parts: [{text: citeStr}]}], parsedFont, m.sources.w - 1, {link: m.link}), m.sources.lines || 2)[0] || [];
        loc.push(' ' + citeKey + ':0 "' + locText(citeLines) + '"');
      } else {
        loc.push(' ' + citeKey + ':0 "' + escLoc(citeStr) + '"');
      }
      sourcesText.push('\ttext = { trigger = { ' + when + '} localization_key = ' + citeKey + ' }');

      targets.forEach((to, k) => {
        linkLabel[k].push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('title_' + byName.get(to).id) + ' }');
        linkGo[k].push('\t\tif = { limit = { ' + when + '} set_variable = { ' + v('target') + ' = ' + byName.get(to).id + ' } }');
        linkWhen[k].push('AND = { ' + when + '}');
      });

      // Optional media rendering when caller passes `mediaBase` and profile specifies `m.media`.
      if (Media && m.media && (r.media || []).length) {
        const slot = r.media[0];
        const tagKey = 'media_' + a.id + '_' + r.from;
        if (!mediaSeen.has(tagKey)) {
          mediaSeen.add(tagKey);
          const asset = getMedia(slot.key);
          const {x: mx, y: my, w: mw, h: mh} = m.media;
          if (asset.m.kind === 'PHOTO') {
            const spr = registerSprite(Media.image(asset, mw, mh));
            mediaIcons.push('\t\ticonType = { name = "' + tagKey + '" spriteType = "' + spr + '" position = { x = ' + mx + ' y = ' + my + ' } alwaystransparent = yes }');
            mediaTriggers.push('\t\t\t' + tagKey + '_visible = { ' + when + '}');
          } else if (asset.m.kind === 'AUDIO') {
            const snd = registerAudio(asset);
            const spr = m.media.playSprite ? gfxName(m.media.playSprite) : gfxName(m.links.sprite);
            mediaButtons.push('\t\tbuttonType = { name = "' + tagKey + '" position = { x = ' + mx + ' y = ' + my + ' } quadTextureSprite = "' + spr + '" buttonText = "Play Audio" buttonFont = "' + m.font.name + '" clicksound = click_default }');
            mediaTriggers.push('\t\t\t' + tagKey + '_visible = { ' + when + '}');
            mediaClicks.push('\t\t\t' + tagKey + '_click = { scoped_sound_effect = ' + snd + ' }');
          } else if (asset.m.kind === 'MOVIE') {
            const ch = asset.m.chapters[0] || {ms: 0};
            const dur = (asset.m.chapters[1]?.ms || Math.round(asset.duration / 100) * 100) - ch.ms;
            const film = Media.strip(asset, ch.ms, dur, mw, mh);
            const spr = registerSprite(film.data, film);
            mediaIcons.push('\t\ticonType = { name = "' + tagKey + '" spriteType = "' + spr + '" position = { x = ' + mx + ' y = ' + my + ' } alwaystransparent = yes }');
            mediaTriggers.push('\t\t\t' + tagKey + '_visible = { ' + when + '}');
          }
        }
      }

      fx.push('# ' + e.key + ' ' + a.name + ' ' + P.dateText(r.from) + ': ' + shown.length + ' page(s)');
      lasts.push({id: a.id, from: lo, until: hi, pages: shown.length});
    }

    report.editions[e.key].pages = pages;
    report.pages += pages;
    dt(v(e.key + '_text'), pageText, K('blank'));
    dt(v(e.key + '_title'), titleText, K('blank'));
    dt(v(e.key + '_section'), sectionText, K('blank'));
    dt(v(e.key + '_sources'), sourcesText, K('blank'));
    dt(v(e.key + '_pages'), pageNo, K('blank'));
    linkLabel.forEach((list, k) => dt(v(e.key + '_link' + k), list, K('blank')));
    fx.push(v(e.key + '_follow') + ' = {', '\t# Follow the link slot in ' + v('slot') + ' on the page in view.',
      ...linkGo.flatMap((list, k) => ['\tif = { limit = { check_variable = { ' + v('slot') + ' = ' + k + ' } }', ...list, '\t}']), '}');
    fx.push(v(e.key + '_last') + ' = {', '\tset_variable = { ' + v('last') + ' = 0 }',
      ...lasts.map(x => '\tif = { limit = { check_variable = { ' + v('article') + ' = ' + x.id + ' } ' + dateTest(x.from, x.until) + blocTest(e) + '} set_variable = { ' + v('last') + ' = ' + (x.pages - 1) + ' } }'), '}');

    // The index: the articles that exist on a day, in title order, a page of rows at a time.
    const firsts = pub.articles.map(a => a.revisions[0].from);
    const turns = [...new Set([e.from, ...firsts.filter(d => d > e.from && d <= e.until)])].sort((x, y) => x - y);
    const rows = m.index.rows;
    const rowLabel = [...Array(rows)].map(() => []);
    const rowGo = [...Array(rows)].map(() => []);
    const rowWhen = [...Array(rows)].map(() => []);
    const ilast = [];
    turns.forEach((lo, t) => {
      const hi = t + 1 < turns.length ? turns[t + 1] - 1 : e.until;
      const listed = pub.articles.filter(a => a.revisions[0].from <= lo).sort((x, y) => x.title.localeCompare(y.title, 'en'));
      const span = dateTest(lo, hi) + blocTest(e);
      for (let at = 0; at < listed.length; at++) {
        const page = Math.floor(at / rows), row = at % rows, a = listed[at];
        const when = span + 'check_variable = { ' + v('ipage') + ' = ' + page + ' } ';
        rowLabel[row].push('\ttext = { trigger = { ' + when + '} localization_key = ' + K('title_' + a.id) + ' }');
        rowGo[row].push('\t\tif = { limit = { ' + when + '} set_variable = { ' + v('target') + ' = ' + a.id + ' } }');
        rowWhen[row].push('AND = { ' + when + '}');
      }
      ilast.push('\tif = { limit = { ' + span + '} set_variable = { ' + v('last') + ' = ' + Math.max(0, Math.ceil(listed.length / rows) - 1) + ' } }');
    });
    rowLabel.forEach((list, j) => dt(v(e.key + '_row' + j), list, K('blank')));
    fx.push(v(e.key + '_pick') + ' = {', ...rowGo.flatMap((list, j) => ['\tif = { limit = { check_variable = { ' + v('slot') + ' = ' + j + ' } }', ...list, '\t}']), '}');
    fx.push(v(e.key + '_ilast') + ' = {', '\tset_variable = { ' + v('last') + ' = 0 }', ...ilast, '}');

    // Date-aware guided tours for this edition.
    if (tourList.length) {
      for (const dir of ['next', 'prev']) {
        const lines = [];
        tourList.forEach((tObj, ti) => {
          const tId = ti + 1;
          lines.push('\tif = { limit = { check_variable = { ' + v('tour') + ' = ' + tId + ' } }');
          turns.forEach((lo, t) => {
            const hi = t + 1 < turns.length ? turns[t + 1] - 1 : e.until;
            const span = dateTest(lo, hi) + blocTest(e);
            const stops = tObj.stops.map(n => byName.get(n)).filter(a => a && a.revisions[0].from <= lo);
            if (!stops.length) return;
            lines.push('\t\tif = { limit = { ' + span + '}');
            stops.forEach((a, idx) => {
              const step = dir === 'next' ? (idx + 1) % stops.length : (idx - 1 + stops.length) % stops.length;
              lines.push('\t\t\t' + (idx ? 'else_if' : 'if') + ' = { limit = { check_variable = { ' + v('article') + ' = ' + a.id + ' } } set_variable = { ' + v('target') + ' = ' + stops[step].id + ' } }');
            });
            const fallback = dir === 'next' ? stops[0].id : stops.at(-1).id;
            lines.push('\t\t\telse = { set_variable = { ' + v('target') + ' = ' + fallback + ' } }', '\t\t}');
          });
          lines.push('\t}');
        });
        fx.push(v(e.key + '_tour_' + dir) + ' = {', ...lines, '}');
      }
      const startLines = [];
      tourList.forEach((tObj, ti) => {
        const tId = ti + 1;
        startLines.push('\tif = { limit = { check_variable = { ' + v('tour') + ' = ' + tId + ' } }');
        turns.forEach((lo, t) => {
          const hi = t + 1 < turns.length ? turns[t + 1] - 1 : e.until;
          const span = dateTest(lo, hi) + blocTest(e);
          const first = tObj.stops.map(n => byName.get(n)).find(a => a && a.revisions[0].from <= lo);
          if (first) startLines.push('\t\tif = { limit = { ' + span + '} set_variable = { ' + v('target') + ' = ' + first.id + ' } }');
        });
        startLines.push('\t}');
      });
      fx.push(v(e.key + '_tour_start') + ' = {', ...startLines, '}');
    }

    // The window of this edition. One scripted window per edition: the game ignores
    // _visible on nested windows (measured 2026-12-15), so nothing here is nested.
    const name = prefix + '_' + e.key;
    const box = (id, at, w, h, text) => [
      '\t\tinstantTextboxType = {', '\t\t\tname = "' + id + '"', '\t\t\tposition = { x = ' + at.x + ' y = ' + at.y + ' }',
      '\t\t\tfont = "' + m.font.name + '"', '\t\t\ttext = "' + text + '"', '\t\t\tmaxWidth = ' + w, '\t\t\tmaxHeight = ' + h,
      '\t\t\tformat = left', '\t\t\talwaystransparent = yes', '\t\t}',
    ];
    const button = (id, at, sprite, text) => [
      '\t\tbuttonType = {', '\t\t\tname = "' + id + '"', '\t\t\tposition = { x = ' + at.x + ' y = ' + at.y + ' }',
      '\t\t\tquadTextureSprite = "' + gfxName(sprite) + '"',
      ...(text ? ['\t\t\tbuttonText = "' + text + '"', '\t\t\tbuttonFont = "' + m.font.name + '"'] : []),
      '\t\t\tclicksound = click_default', '\t\t}',
    ];
    const lh = m.text.lineHeight;
    const optionalBoxes = [
      ...(m.section ? box('section', m.section, m.section.w, lh + 2, '[' + v(e.key + '_section') + ']') : []),
      ...(m.sources ? box('sources', m.sources, m.sources.w, (m.sources.lines || 2) * lh + 2, '[' + v(e.key + '_sources') + ']') : []),
    ];
    const optionalButtons = [
      ...(['back', 'sources', 'tour_prev', 'tour_next'].filter(b => m.buttons[b]).flatMap(b => button(b, m.buttons[b], m.buttons[b].sprite))),
    ];
    gui.push(
      '\tcontainerWindowType = {', '\t\tname = "' + name + '"',
      '\t\tposition = { x = ' + (m.position?.x ?? -Math.floor(m.size[0] / 2)) + ' y = ' + (m.position?.y ?? -Math.floor(m.size[1] / 2)) + ' }',
      '\t\torientation = ' + (m.orientation || 'CENTER'),
      '\t\tsize = { width = ' + m.size[0] + ' height = ' + m.size[1] + ' }',
      '\t\tmoveable = yes',
      '\t\tbackground = { name = "background" quadTextureSprite = "' + gfxName(m.background) + '" }',
      ...box('title', m.title, m.title.w, lh + 2, '[' + v(e.key + '_title') + ']'),
      ...box('heading', m.title, m.title.w, lh + 2, K('index_heading')),
      ...box('text', m.text, m.text.w, m.text.lines * lh + 2, '[' + v(e.key + '_text') + ']'),
      ...box('pageno', m.page, m.page.w, lh + 2, '[' + v(e.key + '_pages') + ']'),
      ...optionalBoxes,
      ...mediaIcons,
      ...mediaButtons,
      ...[...Array(m.links.slots)].flatMap((_, k) => button('link' + k, {x: m.links.x, y: m.links.y + k * m.links.dy}, m.links.sprite, '[' + v(e.key + '_link' + k) + ']')),
      ...[...Array(rows)].flatMap((_, j) => button('row' + j, {x: m.index.x, y: m.index.y + j * m.index.dy}, m.index.sprite, '[' + v(e.key + '_row' + j) + ']')),
      ...['prev', 'next', 'index', 'close'].flatMap(b => button(b, m.buttons[b], m.buttons[b].sprite)),
      ...optionalButtons,
      '\t}'
    );

    const inIndex = 'check_variable = { ' + v('article') + ' = 0 }';
    const inArticle = 'check_variable = { ' + v('article') + ' > 0 }';
    const any = list => list.length ? 'OR = { ' + list.join(' ') + ' }' : 'always = no';
    const sourcesVis = m.buttons.sources ? inArticle + ' has_country_flag = ' + v('show_sources') : inArticle;
    sgui.push(
      '\t' + name + ' = {', '\t\tcontext_type = player_context', '\t\tai_enabled = { always = no }', '\t\twindow_name = "' + name + '"',
      '\t\tvisible = { is_ai = no has_country_flag = ' + v('open') + ' ' + eTest + '}',
      '\t\ttriggers = {',
      '\t\t\ttitle_visible = { ' + inArticle + ' }',
      '\t\t\ttext_visible = { ' + inArticle + ' }',
      '\t\t\tpageno_visible = { ' + inArticle + ' }',
      ...(m.section ? ['\t\t\tsection_visible = { ' + inArticle + ' }'] : []),
      ...(m.sources ? ['\t\t\tsources_visible = { ' + sourcesVis + ' }'] : []),
      '\t\t\theading_visible = { ' + inIndex + ' }',
      '\t\t\tindex_visible = { ' + inArticle + ' }',
      ...(m.buttons.back && depth > 0 ? ['\t\t\tback_visible = { check_variable = { ' + v('back0') + ' > 0 } }'] : []),
      ...(m.buttons.tour_prev ? ['\t\t\ttour_prev_visible = { check_variable = { ' + v('tour') + ' > 0 } }'] : []),
      ...(m.buttons.tour_next ? ['\t\t\ttour_next_visible = { check_variable = { ' + v('tour') + ' > 0 } }'] : []),
      ...linkWhen.map((list, k) => '\t\t\tlink' + k + '_visible = { ' + inArticle + ' ' + any(list) + ' }'),
      ...rowWhen.map((list, j) => '\t\t\trow' + j + '_visible = { ' + inIndex + ' ' + any(list) + ' }'),
      ...mediaTriggers,
      '\t\t}',
      '\t\teffects = {',
      ...[...Array(m.links.slots)].map((_, k) => '\t\t\tlink' + k + '_click = { set_variable = { ' + v('slot') + ' = ' + k + ' } ' + v('follow') + ' = yes }'),
      ...[...Array(rows)].map((_, j) => '\t\t\trow' + j + '_click = { set_variable = { ' + v('slot') + ' = ' + j + ' } set_variable = { ' + v('target') + ' = 0 } ' + v(e.key + '_pick') + ' = yes if = { limit = { check_variable = { ' + v('target') + ' > 0 } } ' + v('go') + ' = yes } }'),
      '\t\t\tprev_click = { ' + v('prev') + ' = yes }',
      '\t\t\tnext_click = { ' + v('next') + ' = yes }',
      '\t\t\tindex_click = { ' + v('index') + ' = yes }',
      ...(m.buttons.back && depth > 0 ? ['\t\t\tback_click = { ' + v('back') + ' = yes }'] : []),
      ...(m.buttons.sources ? ['\t\t\tsources_click = { if = { limit = { has_country_flag = ' + v('show_sources') + ' } clr_country_flag = ' + v('show_sources') + ' } else = { set_country_flag = ' + v('show_sources') + ' } }'] : []),
      ...(m.buttons.tour_prev && tourList.length ? ['\t\t\ttour_prev_click = { ' + v('tour_prev') + ' = yes }'] : []),
      ...(m.buttons.tour_next && tourList.length ? ['\t\t\ttour_next_click = { ' + v('tour_next') + ' = yes }'] : []),
      '\t\t\tclose_click = { ' + (closeEffect ? closeEffect + ' = yes' : 'clr_country_flag = ' + v('open')) + ' }',
      ...mediaClicks,
      '\t\t}',
      '\t}'
    );
  }

  // Titles, sections and page counts, shared by all editions.
  for (const a of pub.articles) {
    loc.push(' ' + K('title_' + a.id) + ':0 "' + escLoc(a.title) + '"');
    loc.push(' ' + K('section_' + a.id) + ':0 "' + escLoc(a.section) + '"');
  }
  const most = Math.max(1, ...Object.values(report.editions).flatMap(x => x.last.map(y => y.pages)));
  for (let n = 1; n <= most; n++) loc.push(' ' + K('pages_' + n) + ':0 "page [?' + v('shown') + '|0] of ' + n + '"');
  loc.push(' ' + K('blank') + ':0 ""');
  loc.push(' ' + K('index_heading') + ':0 "Index"');
  tourList.forEach((tObj, ti) => {
    report.tours.push({id: ti + 1, key: tObj.key, stops: tObj.stops});
    loc.push(' ' + K('tour_' + (ti + 1)) + ':0 "' + escLoc(tObj.key) + '"');
  });

  const shownLines = ['\tset_variable = { ' + v('shown') + ' = ' + v('page') + ' }', '\tadd_to_variable = { ' + v('shown') + ' = 1 }'];
  const pushBackLines = [];
  if (depth > 0) {
    pushBackLines.push('\tif = { limit = { check_variable = { ' + v('article') + ' > 0 } NOT = { check_variable = { ' + v('article') + ' = ' + v('target') + ' } } }');
    for (let i = depth - 1; i >= 1; i--) {
      pushBackLines.push('\t\tset_variable = { ' + v('back' + i) + ' = ' + v('back' + (i - 1)) + ' }');
    }
    pushBackLines.push('\t\tset_variable = { ' + v('back0') + ' = ' + v('article') + ' }', '\t}');
  }

  const topEffects = [
    v('go') + ' = {', '\t# Open the article numbered in ' + v('target') + ' at its first page.',
    ...pushBackLines,
    '\tset_variable = { ' + v('article') + ' = ' + v('target') + ' }', '\tset_variable = { ' + v('page') + ' = 0 }', ...shownLines, '}',
    v('index') + ' = {', '\tset_variable = { ' + v('article') + ' = 0 }', '}',
    ...(depth > 0 ? [
      v('back') + ' = {',
      '\tif = { limit = { check_variable = { ' + v('back0') + ' > 0 } }',
      '\t\tset_variable = { ' + v('article') + ' = ' + v('back0') + ' }',
      ...Array.from({length: depth - 1}, (_, i) => '\t\tset_variable = { ' + v('back' + i) + ' = ' + v('back' + (i + 1)) + ' }'),
      '\t\tset_variable = { ' + v('back' + (depth - 1)) + ' = 0 }',
      '\t\tset_variable = { ' + v('page') + ' = 0 }',
      ...shownLines.map(l => '\t' + l),
      '\t}',
      '}',
    ] : []),
    v('next') + ' = {',
    '\tif = { limit = { check_variable = { ' + v('article') + ' = 0 } }', ...pub.editions.map(e => '\t\tif = { limit = { ' + inEdition(e) + '} ' + v(e.key + '_ilast') + ' = yes }'),
    '\t\tif = { limit = { check_variable = { ' + v('ipage') + ' < ' + v('last') + ' } } add_to_variable = { ' + v('ipage') + ' = 1 } }', '\t}',
    '\telse = {', ...pub.editions.map(e => '\t\tif = { limit = { ' + inEdition(e) + '} ' + v(e.key + '_last') + ' = yes }'),
    '\t\tif = { limit = { check_variable = { ' + v('page') + ' < ' + v('last') + ' } } add_to_variable = { ' + v('page') + ' = 1 } }', '\t}', ...shownLines, '}',
    v('prev') + ' = {',
    '\tif = { limit = { check_variable = { ' + v('article') + ' = 0 } check_variable = { ' + v('ipage') + ' > 0 } } subtract_from_variable = { ' + v('ipage') + ' = 1 } }',
    '\telse_if = { limit = { check_variable = { ' + v('article') + ' > 0 } check_variable = { ' + v('page') + ' > 0 } } subtract_from_variable = { ' + v('page') + ' = 1 } }', ...shownLines, '}',
    v('follow') + ' = {', '\t# Follow the link in the slot numbered in ' + v('slot') + '.', '\tset_variable = { ' + v('target') + ' = 0 }',
    ...pub.editions.map(e => '\tif = { limit = { ' + inEdition(e) + '} ' + v(e.key + '_follow') + ' = yes }'),
    '\tif = { limit = { check_variable = { ' + v('target') + ' > 0 } } ' + v('go') + ' = yes }', '}',
  ];

  if (tourList.length) {
    for (const op of ['tour_start', 'tour_next', 'tour_prev']) {
      topEffects.push(
        v(op) + ' = {',
        '\tset_variable = { ' + v('target') + ' = 0 }',
        ...pub.editions.map(e => '\tif = { limit = { ' + inEdition(e) + '} ' + v(e.key + '_' + op) + ' = yes }'),
        '\tif = { limit = { check_variable = { ' + v('target') + ' > 0 } } ' + v('go') + ' = yes }',
        '}'
      );
    }
  }

  const tagged = pub.articles.filter(a => a.tag);
  if (tagged.length) {
    topEffects.push(
      v('open_country') + ' = {',
      '\tset_variable = { ' + v('target') + ' = 0 }',
      ...tagged.map(a => '\tif = { limit = { original_tag = ' + a.tag + ' date > ' + GAME_DATE(a.revisions[0].from - 1) + ' } set_variable = { ' + v('target') + ' = ' + a.id + ' } }'),
      '\tif = { limit = { check_variable = { ' + v('target') + ' > 0 } } ' + v('go') + ' = yes }',
      '}'
    );
  }

  fx.unshift(...topEffects);
  files['interface/' + prefix + '.gui'] = CRLF(['guiTypes = {', ...gui, '}']);
  files['common/scripted_guis/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.', 'scripted_gui = {', ...sgui, '}']);
  files['common/scripted_localisation/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.', ...sloc]);
  files['common/scripted_effects/' + prefix + '.txt'] = CRLF(['# Generated by _tools/curtaintalk (src/reference_cwic.js). Do not edit.', ...fx]);
  files['localisation/english/' + prefix + '_l_english.yml'] = '\ufeffl_english:\r\n' + CRLF(loc);
  if (gfx.length) files['interface/' + prefix + '.gfx'] = CRLF(['spriteTypes = {', ...gfx, '}']);
  if (sounds.length) files['sound/' + prefix + '.asset'] = CRLF(['category = { name = "Effects" soundeffects = { ' + [...emittedAudio.values()].join(' ') + ' } }', ...sounds]);
  if (fontDefs.length) files['interface/' + prefix + '_fonts.gfx'] = CRLF(['bitmapfonts = {', ...fontDefs, '}']);
  return {files, report};
}

module.exports = {layout, paginate, build, formatCitations, GAME_DATE};
