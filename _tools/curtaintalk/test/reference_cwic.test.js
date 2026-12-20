'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const F = require('../src/font');
const P = require('../src/reference');
const X = require('../src/reference_cwic');

const topaz = F.build({bdf: fs.readFileSync('../stock_market/data/fonts/topaz-unicode/regular-glyphs.bdf', 'ascii'),
  face: 'Topaz', file: 'cwic_topaz_16', cell: [8, 16], ascent: 14});
const machine = {key: 'test', font: {name: 'cwic_topaz_16', fnt: topaz.fnt}, link: 'A',
  text: {x: 10, y: 40, w: 8 * 30 + 1, lines: 4, lineHeight: 16}, links: {slots: 3}};
const source = [
  'PUBLICATION library',
  'EDITION print FROM 1949-01-01 UNTIL 1972-12-31 ON test',
  'EDITION screen FROM 1973-01-01 UNTIL 1999-12-31 ON test',
  'SOURCE a "A source" | https://example.org/a',
  'ARTICLE 17 history.nato "A treaty across the Atlantic"',
  '  REVISION 1949-04-04',
  '    TEXT Twelve governments signed the North Atlantic Treaty in Washington while the blockade of Berlin went on. ^a',
  '    TEXT A second paragraph. ^a',
  '  REVISION 1951-01-01',
  '    TEXT After [[history.korea|the war in Korea]] began, the alliance built an integrated command. ^a',
  'END ARTICLE',
  'ARTICLE 3 history.korea "War in Korea"',
  '  REVISION 1950-06-25',
  '    TEXT Forces crossed the 38th parallel. ^a',
  'END ARTICLE',
].join('\n');
const pub = P.compile(source);

test('lines never exceed the column, measured in the machine font', () => {
  const lines = X.layout(pub.articles[0].revisions[0].paragraphs, topaz.fnt, 8 * 30);
  assert.ok(lines.length > 3);
  for (const l of lines) assert.ok(F.measure(topaz.fnt, l.plain) <= 8 * 30, l.plain);
  assert.ok(lines.some(l => l.plain === ''), 'paragraphs are separated by a blank line');
});

test('link words carry the link colour and close it, also across a line break', () => {
  const lines = X.layout(pub.articles[0].revisions[1].paragraphs, topaz.fnt, 8 * 12);
  const joined = lines.map(l => l.text).join('|');
  assert.match(joined, /\u00a7A/);
  for (const l of lines) assert.equal((l.text.match(/\u00a7A/g) || []).length, (l.text.match(/\u00a7!/g) || []).length, l.text);
});

test('pages hold at most the window lines and never start blank', () => {
  const lines = X.layout(pub.articles[0].revisions[0].paragraphs, topaz.fnt, 8 * 12);
  const pages = X.paginate(lines, 4);
  assert.ok(pages.length > 1);
  for (const p of pages) { assert.ok(p.length <= 4); assert.notEqual(p[0].plain, ''); }
});

test('page text is picked from the article number, page index and date only', () => {
  const {files, report} = X.build(pub, {machines: {test: machine}});
  const sloc = files['common/scripted_localisation/cwic_ref.txt'];
  assert.match(sloc, /name = cwic_ref_print_text/);
  assert.match(sloc, /check_variable = \{ cwic_ref_article = 17 \} date > 1949\.4\.3 date < 1951\.1\.1 check_variable = \{ cwic_ref_page = 0 \}/);
  // The 1951 revision is seen in both editions: in print until the end of 1972, then on screen.
  assert.match(sloc, /cwic_ref_article = 17 \} date > 1950\.12\.31 date < 1973\.1\.1/);
  assert.match(sloc, /cwic_ref_article = 17 \} date > 1972\.12\.31 date < 2000\.1\.1/);
  assert.doesNotMatch(sloc, /cwic_ref_page_key|cwic_ref_uid/);
  assert.ok(report.pages >= 4);
  const yml = files['localisation/english/cwic_ref_l_english.yml'];
  assert.match(yml, /^\ufeffl_english:\r\n/);
  assert.match(yml, / CWIC_REF_title_17:0 "A treaty across the Atlantic"/);
});

test('links become buttons that open the target by its permanent number', () => {
  const {files} = X.build(pub, {machines: {test: machine}});
  const fx = files['common/scripted_effects/cwic_ref.txt'];
  assert.match(fx, /set_variable = \{ cwic_ref_target = 3 \}/);
  assert.match(fx, /cwic_ref_go = \{[\s\S]*set_variable = \{ cwic_ref_article = cwic_ref_target \}/);
  assert.doesNotMatch(fx, /\$\w+\$/, 'no effect parameters: CWIC records that they fail in this engine build');
});

test('a word wider than the column is refused, not split', () => {
  assert.throws(() => X.layout(pub.articles[0].revisions[0].paragraphs, topaz.fnt, 8 * 10), /"governments" is wider/);
});

test('an edition naming a machine without a profile is an error at its line', () => {
  assert.throws(() => X.build(pub, {machines: {}}), /line 2 · No machine profile named test/);
});

test('the game date of a day number', () => {
  assert.equal(X.GAME_DATE(P.day('1949-04-04')), '1949.4.4');
});
