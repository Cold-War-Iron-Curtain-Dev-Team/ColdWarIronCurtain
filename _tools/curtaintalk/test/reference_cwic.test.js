'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const F = require('../src/font');
const P = require('../src/reference');
const X = require('../src/reference_cwic');

const topaz = F.build({
  bdf: fs.readFileSync('../stock_market/data/fonts/topaz-unicode/regular-glyphs.bdf', 'ascii'),
  face: 'Topaz', file: 'cwic_topaz_16', cell: [8, 16], ascent: 14,
});
const machine = {
  key: 'test',
  font: {name: 'cwic_topaz_16', fnt: topaz.fnt, dds: topaz.dds},
  link: 'A',
  size: [400, 300],
  background: 'test_ground',
  text: {x: 10, y: 40, w: 8 * 30 + 1, lines: 4, lineHeight: 16},
  title: {x: 10, y: 10, w: 300},
  section: {x: 10, y: 26, w: 200},
  sources: {x: 10, y: 220, w: 8 * 40 + 1, lines: 2},
  page: {x: 10, y: 250, w: 120},
  links: {x: 280, y: 40, dy: 24, slots: 3, sprite: 'test_link'},
  index: {x: 10, y: 40, dy: 20, rows: 2, sprite: 'test_row'},
  buttons: {
    prev: {x: 150, y: 270, sprite: 'test_prev'},
    next: {x: 200, y: 270, sprite: 'test_next'},
    index: {x: 250, y: 270, sprite: 'test_index'},
    back: {x: 100, y: 270, sprite: 'test_back'},
    sources: {x: 300, y: 270, sprite: 'test_src'},
    tour_prev: {x: 10, y: 270, sprite: 'test_tp'},
    tour_next: {x: 50, y: 270, sprite: 'test_tn'},
    close: {x: 360, y: 4, sprite: 'test_close'},
  },
};
const source = [
  'PUBLICATION library',
  'EDITION print FROM 1949-01-01 UNTIL 1972-12-31 ON test',
  'EDITION screen FROM 1973-01-01 UNTIL 1999-12-31 ON test',
  'SOURCE a "A source" | https://example.org/a | p. 12',
  'PHOTO nato_pic "media/nato.webp" "NARA" "Public domain"',
  'ARTICLE 17 history.nato "A treaty across the Atlantic"',
  '  SECTION History',
  '  TAG USA',
  '  REVISION 1949-04-04',
  '    TEXT Twelve governments signed the North Atlantic Treaty in Washington while the blockade of Berlin went on. ^a',
  '    TEXT A second paragraph. ^a',
  '    MEDIA nato_pic "Signing in Washington"',
  '  REVISION 1951-01-01',
  '    TEXT After [[history.korea|the war in Korea]] began, the alliance built an integrated command. ^a',
  'END ARTICLE',
  'ARTICLE 3 history.korea "War in Korea"',
  '  SECTION Conflicts',
  '  TAG KOR',
  '  REVISION 1950-06-25',
  '    TEXT Forces crossed the 38th parallel. ^a',
  'END ARTICLE',
  'TOUR main history.nato history.korea',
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
  assert.match(sloc, /cwic_ref_article = 17 \} date > 1950\.12\.31 date < 1973\.1\.1/);
  assert.match(sloc, /cwic_ref_article = 17 \} date > 1972\.12\.31 date < 2000\.1\.1/);
  assert.doesNotMatch(sloc, /cwic_ref_page_key|cwic_ref_uid/);
  assert.ok(report.pages >= 4);
  const yml = files['localisation/english/cwic_ref_l_english.yml'];
  assert.match(yml, /^\ufeffl_english:\r\n/);
  assert.match(yml, / CWIC_REF_title_17:0 "A treaty across the Atlantic"/);
  assert.match(yml, / CWIC_REF_section_17:0 "History"/);
  assert.match(yml, /Sources: A source \(p\. 12\)/);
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

test('the index lists only articles that exist on the day, in title order', () => {
  const {files} = X.build(pub, {machines: {test: machine}});
  const sloc = files['common/scripted_localisation/cwic_ref.txt'];
  const row0 = sloc.slice(sloc.indexOf('name = cwic_ref_print_row0'), sloc.indexOf('}\r\ndefined_text', sloc.indexOf('name = cwic_ref_print_row0')));
  assert.match(row0, /date > 1949\.4\.3 date < 1950\.6\.25 [^\n]*cwic_ref_ipage = 0 [^\n]*CWIC_REF_title_17/);
  assert.match(row0, /date > 1950\.6\.24 date < 1973\.1\.1 [^\n]*cwic_ref_ipage = 0 [^\n]*CWIC_REF_title_17/);
  const row1 = sloc.slice(sloc.indexOf('name = cwic_ref_print_row1'));
  assert.match(row1, /date > 1950\.6\.24 date < 1973\.1\.1 [^\n]*cwic_ref_ipage = 0 [^\n]*CWIC_REF_title_3/);
});

test('one scripted window per edition, with sections, sources, back history, tours and TAG lookup', () => {
  const {files, report} = X.build(pub, {machines: {test: machine}, closeEffect: 'cwic_ref_close', includeFonts: true});
  const gui = files['interface/cwic_ref.gui'];
  assert.equal((gui.match(/containerWindowType/g) || []).length, 2);
  assert.match(gui, /name = "cwic_ref_print"[\s\S]*quadTextureSprite = "GFX_test_ground"/);
  assert.match(gui, /name = "section"/);
  assert.match(gui, /name = "sources"/);
  assert.match(gui, /name = "back"/);
  assert.match(gui, /name = "tour_next"/);
  assert.match(gui, /buttonText = "\[cwic_ref_print_link0\]"/);

  const sg = files['common/scripted_guis/cwic_ref.txt'];
  assert.match(sg, /cwic_ref_print = \{[\s\S]*visible = \{ is_ai = no has_country_flag = cwic_ref_open date > 1948\.12\.31 date < 1973\.1\.1 \}/);
  assert.match(sg, /link0_click = \{ set_variable = \{ cwic_ref_slot = 0 \} cwic_ref_follow = yes \}/);
  assert.match(sg, /back_visible = \{ check_variable = \{ cwic_ref_back0 > 0 \} \}/);
  assert.match(sg, /back_click = \{ cwic_ref_back = yes \}/);
  assert.match(sg, /sources_visible = \{ check_variable = \{ cwic_ref_article > 0 \} has_country_flag = cwic_ref_show_sources \}/);
  assert.match(sg, /tour_next_click = \{ cwic_ref_tour_next = yes \}/);
  assert.match(sg, /close_click = \{ cwic_ref_close = yes \}/);
  assert.match(sg, /link0_visible = \{ check_variable = \{ cwic_ref_article > 0 \} OR = \{ AND = \{ check_variable = \{ cwic_ref_article = 17 \}/);
  assert.match(sg, /link2_visible = \{ check_variable = \{ cwic_ref_article > 0 \} always = no \}/);

  const fx = files['common/scripted_effects/cwic_ref.txt'];
  assert.match(fx, /cwic_ref_back5 = cwic_ref_back4/);
  assert.match(fx, /cwic_ref_back0 = cwic_ref_article/);
  assert.match(fx, /cwic_ref_back = \{/);
  assert.match(fx, /cwic_ref_tour_next = \{/);
  assert.match(fx, /cwic_ref_tour_prev = \{/);
  assert.match(fx, /cwic_ref_tour_start = \{/);
  assert.match(fx, /cwic_ref_open_country = \{[\s\S]*original_tag = USA/);

  // Optional font emission
  assert.ok(files['gfx/fonts/cwic_topaz_16.fnt']);
  assert.ok(files['gfx/fonts/cwic_topaz_16.dds']);
  assert.match(files['interface/cwic_ref_fonts.gfx'], /bitmapfont = \{/);
  assert.deepEqual(report.fonts, ['cwic_topaz_16']);
  assert.equal(report.tours.length, 1);
  assert.equal(report.media.length, 1);
  assert.equal(report.media[0].key, 'nato_pic');
});
