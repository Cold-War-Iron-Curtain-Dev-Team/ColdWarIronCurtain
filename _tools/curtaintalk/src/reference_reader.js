'use strict';
// Shared dated reference reader (.ctp) for HyperCurtain.html, Antigravity Workbench Studio,
// and self-contained offline HTML exports. Runs with zero dependencies and avoids DOM APIs
// that minimal test mocks omit (no classList, no new Option, guarded localStorage).
const ReferenceReader = (() => {
  function el(tag, parent, text, cls) {
    const node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text !== undefined) node.textContent = text;
    if (parent) parent.append(node);
    return node;
  }

  function btn(parent, label, onClick, cls, disabled) {
    const b = el('button', parent, label, cls);
    b.type = 'button';
    if (disabled) b.disabled = true;
    b.onclick = onClick;
    return b;
  }

  function option(select, value, label, selected) {
    const o = el('option', select, label);
    o.value = value;
    if (selected) o.selected = true;
    return o;
  }

  function wrapParagraphs(paragraphs, cols) {
    const max = Math.max(16, cols || 64);
    const lines = [];
    for (let pi = 0; pi < paragraphs.length; pi++) {
      if (pi) lines.push([]);
      let cur = [], len = 0;
      const parts = paragraphs[pi].parts || [];
      for (const part of parts) {
        const tokens = part.text.split(/(\s+)/).filter(Boolean);
        for (const tok of tokens) {
          if (/^\s+$/.test(tok)) {
            if (cur.length && len + 1 <= max) { cur.push({text: ' ', to: part.to || null}); len += 1; }
            continue;
          }
          if (len && len + tok.length > max) {
            lines.push(cur);
            cur = [];
            len = 0;
          }
          cur.push({text: tok, to: part.to || null});
          len += tok.length;
        }
      }
      if (cur.length) lines.push(cur);
    }
    return lines;
  }

  function paginateLines(lines, perPage) {
    const limit = Math.max(4, perPage || 14);
    const pages = [];
    let page = [];
    for (const line of lines) {
      if (!page.length && !line.length) continue;
      page.push(line);
      if (page.length === limit) { pages.push(page); page = []; }
    }
    if (page.length) pages.push(page);
    return pages.length ? pages : [[]];
  }

  function mount(host, pub, options = {}) {
    const cols = options.cols || 60;
    const perPage = options.lines || 13;
    const rowsPerPage = options.indexRows || 10;
    const mediaMap = options.media || {};
    const session = Reference.session(pub, {
      date: options.date,
      bloc: options.bloc || 'west',
      saved: options.saved,
    });
    let showSources = options.showSources !== false;
    let query = '';
    const root = el('div', host, undefined, 'ref-reader');

    function emitState() {
      const s = session.save();
      options.onState?.(s, session.view());
    }

    function render() {
      root.replaceChildren();
      const v = session.view();

      // Top era & machine bar
      const top = el('div', root, undefined, 'ref-top');
      const eraGroup = el('div', top, undefined, 'ref-era');
      el('label', eraGroup, 'Date ', 'ref-lbl');
      const dateInput = el('input', eraGroup, undefined, 'ref-date');
      dateInput.type = 'date';
      dateInput.value = v.dateText;
      dateInput.onchange = () => {
        if (!dateInput.value) return;
        try {
          session.setDate(dateInput.value, v.bloc);
          render();
          emitState();
        } catch {
          dateInput.value = v.dateText;
        }
      };

      const milestones = Reference.dates(pub, v.bloc);
      if (milestones.length) {
        const jump = el('select', eraGroup, undefined, 'ref-milestones');
        jump.setAttribute('aria-label', 'Jump to milestone date');
        option(jump, '', 'Milestones…', false);
        for (const d of milestones) {
          const dt = Reference.dateText(d);
          const ed = pub.editions.find(e => e.bloc === v.bloc && e.from === d);
          option(jump, dt, ed ? dt + ' · ' + ed.key : dt, dt === v.dateText);
        }
        jump.onchange = () => {
          if (!jump.value) return;
          session.setDate(jump.value, v.bloc);
          render();
          emitState();
        };
      }

      const blocGroup = el('div', top, undefined, 'ref-blocs');
      for (const b of Reference.BLOCS) {
        const bb = btn(blocGroup, b === 'west' ? 'West' : 'East', () => {
          session.setDate(v.dateText, b);
          render();
          emitState();
        }, v.bloc === b ? 'ref-bloc active' : 'ref-bloc');
        bb.setAttribute('aria-pressed', String(v.bloc === b));
      }

      const edLabel = v.edition ? v.edition.key + ' · ' + v.edition.machine : 'No edition on ' + v.dateText;
      el('span', top, edLabel, 'ref-edition');

      // Body area
      const body = el('div', root, undefined, 'ref-body');
      let totalPages = 1;

      if (!v.current) {
        // Index view
        const main = el('div', body, undefined, 'ref-main ref-index');
        const filterBar = el('div', main, undefined, 'ref-filter');
        const secSel = el('select', filterBar, undefined, 'ref-section-filter');
        secSel.setAttribute('aria-label', 'Filter by section');
        option(secSel, '', 'All sections', !v.section);
        for (const s of v.sections) option(secSel, s, s, v.section === s);
        secSel.onchange = () => { session.setSection(secSel.value); render(); };

        const search = el('input', filterBar, undefined, 'ref-search');
        search.type = 'search';
        search.placeholder = 'Filter articles…';
        search.value = query;
        search.oninput = () => { query = search.value; session.setIndexPage(0); render(); };

        const q = query.trim().toLowerCase();
        const filtered = q
          ? v.articles.filter(x =>
              x.article.title.toLowerCase().includes(q) ||
              x.article.name.toLowerCase().includes(q) ||
              (x.article.tag || '').toLowerCase().includes(q) ||
              (x.article.section || '').toLowerCase().includes(q))
          : v.articles;

        totalPages = Math.max(1, Math.ceil(filtered.length / rowsPerPage));
        const safePage = Math.min(v.ipage, totalPages - 1);
        if (safePage !== v.ipage) session.setIndexPage(safePage);
        const slice = filtered.slice(safePage * rowsPerPage, (safePage + 1) * rowsPerPage);

        const list = el('div', main, undefined, 'ref-list');
        if (!slice.length) {
          el('p', list, 'No articles exist on ' + v.dateText + (q ? ' matching "' + query + '".' : '.'), 'ref-empty');
        } else {
          for (const item of slice) {
            const a = item.article;
            const star = v.bookmarks.includes(a.id) ? '★ ' : '';
            const tag = a.tag ? ' [' + a.tag + ']' : '';
            const meta = (a.section ? a.section + ' · ' : '') + 'rev ' + Reference.dateText(item.revision.from);
            const row = btn(list, star + '#' + a.id + ' ' + a.title + tag + '  —  ' + meta, () => {
              session.open(a.id);
              options.onSelectArticle?.(a);
              render();
              emitState();
            }, 'ref-row');
            row.title = a.name;
          }
        }
        el('div', main, 'Index · page ' + (safePage + 1) + ' of ' + totalPages + ' (' + filtered.length + ' articles)', 'ref-pageinfo');
      } else {
        // Article view
        const {article: a, revision: rev} = v.current;
        const main = el('div', body, undefined, 'ref-main ref-article');
        const head = el('div', main, undefined, 'ref-article-head');
        const meta = el('div', head, undefined, 'ref-article-meta');
        el('span', meta, (a.section || 'Reference') + ' · #' + a.id + (a.tag ? ' · ' + a.tag : ''), 'ref-kicker');
        el('h2', head, a.title, 'ref-title');

        // Revision timeline indicator
        const revBar = el('div', head, undefined, 'ref-revbar');
        const pastRevs = a.revisions.filter(r => r.from <= v.date);
        const nextRev = a.revisions.find(r => r.from > v.date);
        el('span', revBar, 'Revision ' + Reference.dateText(rev.from) + ' (' + pastRevs.length + ' of ' + a.revisions.length + ')', 'ref-revlabel');
        if (nextRev) {
          btn(revBar, 'Next rev ' + Reference.dateText(nextRev.from) + ' →', () => {
            session.setDate(Reference.dateText(nextRev.from), v.bloc);
            render();
            emitState();
          }, 'ref-mini');
        }
        const isMarked = v.bookmarks.includes(a.id);
        btn(revBar, isMarked ? '★ Bookmarked' : '☆ Bookmark', () => {
          session.toggleBookmark();
          render();
          emitState();
        }, 'ref-mini');
        if (options.onJumpLine) {
          btn(revBar, 'Script', () => options.onJumpLine(rev.line), 'ref-mini');
        }

        const wrapped = wrapParagraphs(rev.paragraphs, cols);
        const pages = paginateLines(wrapped, perPage);
        totalPages = pages.length;
        const safePage = Math.min(v.page, totalPages - 1);
        if (safePage !== v.page) session.setPage(safePage);

        const textCol = el('div', main, undefined, 'ref-text');
        for (const line of pages[safePage]) {
          const lineEl = el('div', textCol, undefined, line.length ? 'ref-line' : 'ref-blank');
          for (const seg of line) {
            if (seg.to) {
              btn(lineEl, seg.text, () => {
                if (session.open(seg.to)) {
                  const next = session.view().current?.article;
                  if (next) options.onSelectArticle?.(next);
                  render();
                  emitState();
                }
              }, 'ref-link');
            } else {
              el('span', lineEl, seg.text);
            }
          }
        }
        el('div', main, 'page ' + (safePage + 1) + ' of ' + totalPages, 'ref-pageinfo');

        // Right rail: SEE links, media slots, and sources
        const rail = el('div', body, undefined, 'ref-rail');
        if (v.links.length) {
          const sec = el('div', rail, undefined, 'ref-box');
          el('h3', sec, 'See also');
          for (const target of v.links) {
            btn(sec, target.title, () => {
              session.open(target.id);
              options.onSelectArticle?.(target);
              render();
              emitState();
            }, 'ref-rail-link');
          }
        }
        if (v.media.length) {
          const sec = el('div', rail, undefined, 'ref-box');
          el('h3', sec, 'Media');
          for (const slot of v.media) {
            const card = el('div', sec, undefined, 'ref-media');
            const proxy = mediaMap[slot.key];
            if (proxy && slot.asset.kind === 'PHOTO') {
              const img = el('img', card);
              img.src = proxy.src;
              img.alt = slot.caption || slot.asset.credit;
            } else if (proxy && slot.asset.kind === 'AUDIO') {
              const au = el('audio', card);
              au.src = proxy.src;
              au.controls = true;
            } else if (proxy && slot.asset.kind === 'MOVIE') {
              const vid = el('video', card);
              vid.src = proxy.src;
              vid.controls = true;
            } else {
              el('div', card, '[' + slot.asset.kind + '] ' + slot.key + ' — ' + slot.asset.file, 'ref-media-stub');
            }
            if (slot.caption) el('div', card, slot.caption, 'ref-caption');
            el('div', card, slot.asset.credit, 'ref-credit');
          }
        }
        if (showSources && v.citations.length) {
          const sec = el('div', rail, undefined, 'ref-box ref-sources');
          el('h3', sec, 'Sources');
          for (const s of v.citations) {
            const item = el('div', sec, undefined, 'ref-source-item');
            el('b', item, '^' + s.key + ' ' + s.title);
            el('div', item, s.where + (s.detail ? ' · ' + s.detail : ''), 'ref-source-where');
          }
        }
      }

      // Bottom navigation bar
      const nav = el('div', root, undefined, 'ref-nav');
      btn(nav, 'Index', () => { session.goIndex(); render(); emitState(); }, undefined, !v.current);
      btn(nav, 'Back', () => { if (session.back()) { render(); emitState(); } }, undefined, !v.canBack);
      btn(nav, 'Forward', () => { if (session.forward()) { render(); emitState(); } }, undefined, !v.canForward);
      btn(nav, '< Prev', () => {
        if (!v.current) session.setIndexPage(Math.max(0, v.ipage - 1));
        else session.setPage(Math.max(0, v.page - 1));
        render();
        emitState();
      }, undefined, (!v.current ? v.ipage : v.page) <= 0);
      btn(nav, 'Next >', () => {
        if (!v.current) session.setIndexPage(Math.min(totalPages - 1, v.ipage + 1));
        else session.setPage(Math.min(totalPages - 1, v.page + 1));
        render();
        emitState();
      }, undefined, (!v.current ? v.ipage : v.page) >= totalPages - 1);

      const tourKeys = Object.keys(pub.tours || {});
      if (tourKeys.length) {
        const tourSel = el('select', nav, undefined, 'ref-tour-select');
        tourSel.setAttribute('aria-label', 'Guided tour');
        option(tourSel, '', 'Tours…', !v.tour);
        for (const k of tourKeys) option(tourSel, k, 'Tour: ' + k, v.tour === k);
        tourSel.onchange = () => {
          if (!tourSel.value) return;
          session.startTour(tourSel.value);
          render();
          emitState();
        };
        btn(nav, '< Tour', () => { if (session.stepTour(-1)) { render(); emitState(); } });
        btn(nav, 'Tour >', () => { if (session.stepTour(1)) { render(); emitState(); } });
      }

      btn(nav, showSources ? 'Hide sources' : 'Sources', () => {
        showSources = !showSources;
        render();
      });
    }

    render();
    return {
      session,
      render,
      setDate(d, b) { session.setDate(d, b); render(); emitState(); },
      open(idOrName) { const ok = session.open(idOrName); if (ok) { render(); emitState(); } return ok; },
      destroy() { root.remove(); },
    };
  }

  function css() {
    return [
      '.ref-reader{width:100%;height:100%;min-height:420px;display:flex;flex-direction:column;background:#101b30;color:#fff4da;font:13px/1.4 "Courier New",monospace;border:2px solid #558583;overflow:hidden}',
      '.ref-top{display:flex;flex-wrap:wrap;align-items:center;gap:8px;padding:6px 10px;background:#203d58;border-bottom:1px solid #558583;font:12px Arial,sans-serif}',
      '.ref-era,.ref-blocs{display:flex;align-items:center;gap:4px}',
      '.ref-edition{margin-left:auto;color:#9fe5cf;font-weight:bold}',
      '.ref-reader button,.ref-reader select,.ref-reader input{background:#233f59;color:#fff4da;border:1px solid #619b9a;padding:3px 7px;font:12px Arial,sans-serif}',
      '.ref-reader button{cursor:pointer}.ref-reader button:hover:not(:disabled){background:#315774}',
      '.ref-reader button:disabled{opacity:.45;cursor:default}',
      '.ref-bloc.active{background:#c29c46;color:#121f35;border-color:#ffcf7a;font-weight:bold}',
      '.ref-body{flex:1;display:flex;min-height:0;overflow:hidden}',
      '.ref-main{flex:1;display:flex;flex-direction:column;padding:12px 14px;overflow:auto;min-width:0}',
      '.ref-filter{display:flex;gap:6px;margin-bottom:8px}.ref-search{flex:1}',
      '.ref-list{flex:1;display:flex;flex-direction:column;gap:4px;overflow:auto}',
      '.ref-row{text-align:left;padding:6px 8px;background:#172a44;border-color:#3d657f}',
      '.ref-article-head{border-bottom:1px solid #355873;padding-bottom:6px;margin-bottom:8px}',
      '.ref-kicker{font:11px Arial,sans-serif;color:#9fe5cf;text-transform:uppercase;letter-spacing:.6px}',
      '.ref-title{margin:2px 0 4px;font:bold 19px Georgia,serif;color:#ffcf7a}',
      '.ref-revbar{display:flex;flex-wrap:wrap;align-items:center;gap:6px;font:11px Arial,sans-serif;color:#b8d0e0}',
      '.ref-mini{padding:2px 6px;font-size:11px}',
      '.ref-text{flex:1;overflow:auto;white-space:pre-wrap}',
      '.ref-line{min-height:1.35em}.ref-blank{height:.7em}',
      '.ref-link{border:0;background:transparent;color:#7ee6d2;text-decoration:underline;padding:0;font:inherit;line-height:inherit}',
      '.ref-pageinfo{margin-top:8px;font:11px Arial,sans-serif;color:#9fb6c7}',
      '.ref-rail{width:230px;flex:none;border-left:1px solid #355873;padding:8px 10px;overflow:auto;background:#132438;font:12px Arial,sans-serif}',
      '.ref-box{margin-bottom:10px}.ref-box h3{margin:0 0 4px;font-size:11px;text-transform:uppercase;letter-spacing:.5px;color:#9fe5cf}',
      '.ref-rail-link{display:block;width:100%;text-align:left;margin-bottom:3px;font-size:11px}',
      '.ref-media{border:1px solid #355873;padding:4px;margin-bottom:5px;background:#0f1c2e}',
      '.ref-media img,.ref-media video,.ref-media audio{width:100%;display:block}',
      '.ref-media-stub{font-size:11px;color:#ffcf7a}.ref-caption{font-size:11px;margin-top:3px}.ref-credit{font-size:10px;color:#8da6b8}',
      '.ref-source-item{margin-bottom:5px;font-size:11px}.ref-source-where{color:#9fb6c7;word-break:break-word}',
      '.ref-nav{display:flex;flex-wrap:wrap;align-items:center;gap:5px;padding:6px 10px;background:#203d58;border-top:1px solid #558583}',
      '.ref-tour-select{max-width:150px}',
      '.ref-empty{color:#9fb6c7;font-style:italic}',
    ].join('\n');
  }

  function offlineHtml(source, opts = {}) {
    const safeJson = v => JSON.stringify(v).replace(/</g, '\\u003c');
    let refJs = opts.referenceJs, readerJs = opts.readerJs;
    const Ref = typeof Reference !== 'undefined' ? Reference : (typeof require === 'function' ? require('./reference') : null);
    if ((!refJs || !readerJs) && typeof require === 'function') {
      const fs = require('node:fs'), path = require('node:path');
      if (!refJs) refJs = fs.readFileSync(path.join(__dirname, 'reference.js'), 'utf8');
      if (!readerJs) readerJs = fs.readFileSync(path.join(__dirname, 'reference_reader.js'), 'utf8');
    }
    const pub = Ref.compile(source, {file: opts.file || 'main.ctp', read: f => opts.files?.[f]});
    const title = opts.title || pub.name || 'Reference Publication';
    const escTitle = String(title).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
    const style = '*{box-sizing:border-box}body{margin:0;background:#091221;color:#fff4da;padding:12px;height:100vh;display:flex;flex-direction:column}' +
      '.wrap{flex:1;min-height:0;max-width:1040px;width:100%;margin:0 auto}' + css();
    const boot = 'const SOURCE=' + safeJson(source) + ';const INCLUDES=' + safeJson(opts.files || {}) + ';' +
      'const pub=Reference.compile(SOURCE,{file:' + safeJson(opts.file || 'main.ctp') + ',read:f=>INCLUDES[f]});' +
      'const key="hypercurtain.ref."+pub.name;let saved;try{saved=JSON.parse(localStorage.getItem(key))}catch{}' +
      'ReferenceReader.mount(document.querySelector(".wrap"),pub,{saved:saved||{},onState:s=>{try{localStorage.setItem(key,JSON.stringify(s))}catch{}}});';
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' +
      escTitle + '</title><style>' + style + '</style></head><body><div class="wrap"></div><script>' +
      refJs + '\n' + readerJs + '\n' + boot + '<' + '/script></body></html>\n';
  }

  return {mount, css, offlineHtml, wrapParagraphs, paginateLines};
})();
if (typeof module !== 'undefined') module.exports = ReferenceReader;
