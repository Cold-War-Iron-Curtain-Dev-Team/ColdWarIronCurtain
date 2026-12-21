'use strict';
// The shipped reference library: it compiles, every paragraph cites a source, the texts fit
// the Mac reader, and no revision knows a later event by date.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const P = require('../src/reference');
const X = require('../src/reference_cwic');
const M = require('../src/mac1987');

const dir = path.join(__dirname, '..', 'publications');
const pub = P.compile(fs.readFileSync(path.join(dir, 'library.ctp'), 'utf8'),
  {file: 'publications/library.ctp', read: f => fs.readFileSync(path.join(dir, '..', f), 'utf8')});

test('the library compiles with every source used', () => {
  assert.ok(pub.articles.length >= 7);
  assert.deepEqual(pub.unusedSources, []);
  assert.ok(pub.articles.some(a => a.name === 'about'));
});

test('article numbers keep clear of the twelve reserved for the earlier library', () => {
  for (const a of pub.articles) assert.ok(a.id > 12, a.name + ' uses reserved number ' + a.id);
});

test('every revision lays out in the Mac reader', () => {
  const {report} = X.build(pub, {machines: {mac1987: M.profile(M.faces())}});
  assert.ok(report.pages > 0);
  for (const x of report.editions.mac.last) assert.ok(x.pages <= 3, 'article ' + x.id + ' runs to ' + x.pages + ' pages');
});

test('no revision mentions a year after its own date', () => {
  for (const a of pub.articles) for (const r of a.revisions) {
    const year = Number(P.dateText(r.from).slice(0, 4));
    for (const p of r.paragraphs) for (const m of p.parts.map(x => x.text).join('').matchAll(/\b(19\d\d)\b/g))
      assert.ok(Number(m[1]) <= year, a.name + ' ' + P.dateText(r.from) + ' mentions ' + m[1]);
  }
});
