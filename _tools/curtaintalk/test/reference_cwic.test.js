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
  size: [400, 300], background: 'test_ground', text: {x: 10, y: 40, w: 8 * 30 + 1, lines: 4, lineHeight: 16},
  title: {x: 10, y: 10, w: 300}, page: {x: 10, y: 250, w: 120},
  links: {x: 280, y: 40, w: 232, dy: 24, slots: 3, sprite: 'test_link'}, index: {x: 10, y: 40, w: 300, dy: 20, rows: 2, sprite: 'test_row'},
  buttons: {prev: {x: 150, y: 270, sprite: 'test_prev'}, next: {x: 200, y: 270, sprite: 'test_next'},
    index: {x: 250, y: 270, sprite: 'test_index'}, close: {x: 360, y: 4, sprite: 'test_close'}}};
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
  assert.match(sloc, /check_variable = \{ cwic_ref_article = 17 \} NOT = \{ date < 1949\.4\.4 \} date < 1951\.1\.1 check_variable = \{ cwic_ref_page = 0 \}/);
  // The 1951 revision is seen in both editions: in print until the end of 1972, then on screen.
  assert.match(sloc, /cwic_ref_article = 17 \} NOT = \{ date < 1951\.1\.1 \} date < 1973\.1\.1/);
  assert.match(sloc, /cwic_ref_article = 17 \} NOT = \{ date < 1973\.1\.1 \} date < 2000\.1\.1/);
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

test('the index lists only articles that exist on the day, in title order', () => {
  const {files} = X.build(pub, {machines: {test: machine}});
  const sloc = files['common/scripted_localisation/cwic_ref.txt'];
  const row0 = sloc.slice(sloc.indexOf('name = cwic_ref_print_row0'), sloc.indexOf('}\r\ndefined_text', sloc.indexOf('name = cwic_ref_print_row0')));
  // From 1949-01-01 nothing exists; from 1949-04-04 the treaty; from 1950-06-25 two articles,
  // "A treaty..." before "War in Korea".
  assert.match(row0, /NOT = \{ date < 1949\.4\.4 \} date < 1950\.6\.25 [^\n]*cwic_ref_ipage = 0 [^\n]*CWIC_REF_title_17/);
  assert.match(row0, /NOT = \{ date < 1950\.6\.25 \} date < 1973\.1\.1 [^\n]*cwic_ref_ipage = 0 [^\n]*CWIC_REF_title_17/);
  const row1 = sloc.slice(sloc.indexOf('name = cwic_ref_print_row1'));
  assert.match(row1, /NOT = \{ date < 1950\.6\.25 \} date < 1973\.1\.1 [^\n]*cwic_ref_ipage = 0 [^\n]*CWIC_REF_title_3/);
});

test('one scripted window per edition, shown by date, with no nested windows', () => {
  const {files} = X.build(pub, {machines: {test: machine}, closeEffect: 'cwic_ref_close'});
  const gui = files['interface/cwic_ref.gui'];
  assert.equal((gui.match(/containerWindowType/g) || []).length, 2);
  assert.match(gui, /name = "cwic_ref_print"[\s\S]*quadTextureSprite = "GFX_test_ground"/);
  assert.match(gui, /buttonText = "\[cwic_ref_print_link0\]"/);
  const sg = files['common/scripted_guis/cwic_ref.txt'];
  assert.match(sg, /cwic_ref_print = \{[\s\S]*visible = \{ is_ai = no has_country_flag = cwic_ref_open NOT = \{ date < 1949\.1\.1 \} date < 1973\.1\.1 \}/);
  assert.match(sg, /link0_click = \{ set_variable = \{ cwic_ref_slot = 0 \} cwic_ref_follow = yes \}/);
  assert.match(sg, /close_click = \{ cwic_ref_close = yes \}/);
  // A link button shows only on pages whose revision has that link.
  assert.match(sg, /link0_visible = \{ check_variable = \{ cwic_ref_article > 0 \} OR = \{\s+AND = \{ check_variable = \{ cwic_ref_article = 17 \}/);
  assert.match(sg, /link2_visible = \{ check_variable = \{ cwic_ref_article > 0 \} always = no \}/);
});

test('the last page also answers for a page index past its end, and page numbers are fixed keys', () => {
  const {files} = X.build(pub, {machines: {test: machine}});
  const sloc = files['common/scripted_localisation/cwic_ref.txt'];
  const yml = files['localisation/english/cwic_ref_l_english.yml'];
  const text = sloc.split('defined_text').find(b => /name = cwic_ref_print_text\r?\n/.test(b));
  const nato = text.split('\r\n').filter(l => /cwic_ref_article = 17 \} NOT = \{ date < 1949\.4\.4/.test(l));
  assert.ok(nato.length >= 2);
  assert.match(nato.at(-1), new RegExp('cwic_ref_page > ' + (nato.length - 2) + ' \\}'));
  assert.match(sloc, /localization_key = CWIC_REF_page_1_of_\d+ /);
  assert.match(yml, / CWIC_REF_page_2_of_2:0 "2 of 2"/);
  assert.doesNotMatch(files['common/scripted_effects/cwic_ref.txt'], /cwic_ref_shown/);
  assert.match(yml, / CWIC_REF_print_17_19490404_0:0 /);
  assert.doesNotMatch(yml, /^ [A-Za-z0-9_]*-/m);
  // Previous brings a page index past the end back to the last page first.
  assert.match(files['common/scripted_effects/cwic_ref.txt'], /cwic_ref_page > cwic_ref_last \} \} set_variable = \{ cwic_ref_page = cwic_ref_last \}/);
});

test('titles must fit the buttons and title box in the ui font', () => {
  const narrow = {...machine, links: {...machine.links, w: 8 * 10}};
  assert.throws(() => X.build(pub, {machines: {test: narrow}}), /The title "A treaty across the Atlantic" is wider than the test window's 80 px/);
  const sloc = X.build(pub, {machines: {test: {...machine, ui: {name: 'ui_font', fnt: topaz.fnt}}}}).files['interface/cwic_ref.gui'];
  assert.match(sloc, /name = "title"[\s\S]*?font = "ui_font"/);
  assert.match(sloc, /name = "text"[\s\S]*?font = "cwic_topaz_16"/);
  assert.match(sloc, /buttonFont = "ui_font"/);
  const both = X.build(pub, {machines: {test: {...machine, ui: {name: 'ui_font', fnt: topaz.fnt}, label: {name: 'label_font', fnt: topaz.fnt}}}}).files['interface/cwic_ref.gui'];
  assert.match(both, /name = "link0"[\s\S]*?buttonFont = "label_font"/);
  assert.match(both, /name = "pageno"[\s\S]*?font = "ui_font"/);
});

test('a machine with no link colour keeps links plain', () => {
  const {files} = X.build(pub, {machines: {test: {...machine, link: null}}});
  assert.doesNotMatch(files['localisation/english/cwic_ref_l_english.yml'], /\u00a7/);
  assert.match(files['common/scripted_localisation/cwic_ref.txt'], /name = cwic_ref_print_link0/);
});
// Two or more sections: a contents card of sections, then one paged list per section.
const sectioned = P.compile([
  'PUBLICATION library',
  'EDITION print FROM 1949-01-01 UNTIL 1972-12-31 ON test',
  'SOURCE a "A source" | https://example.org/a',
  'ARTICLE 201 people.truman "Harry S. Truman"', '  SECTION People', '  REVISION 1955-01-01', '    TEXT A president. ^a', 'END ARTICLE',
  'ARTICLE 101 history.nato "North Atlantic Treaty"', '  SECTION History', '  REVISION 1949-04-04', '    TEXT A treaty. ^a', 'END ARTICLE',
  'ARTICLE 102 history.korea "Korean War"', '  SECTION History', '  REVISION 1950-06-25', '    TEXT A war. ^a', 'END ARTICLE',
  'ARTICLE 103 history.berlin "Berlin Airlift"', '  SECTION History', '  REVISION 1950-06-25', '    TEXT An airlift. ^a', 'END ARTICLE',
].join('\n'));

test('with several sections the index is a contents card and a paged list per section', () => {
  const {files, report} = X.build(sectioned, {machines: {test: machine}});
  const sloc = files['common/scripted_localisation/cwic_ref.txt'];
  const table = name => { const at = sloc.indexOf('name = ' + name + '\r\n'); return sloc.slice(at, sloc.indexOf('\r\n}', at)); };
  const loc = files['localisation/english/cwic_ref_l_english.yml'];
  // Sections are numbered by their lowest article number: History (101) 1, People (201) 2.
  assert.match(loc, /CWIC_REF_section_1:0 "History"/);
  assert.match(loc, /CWIC_REF_section_2:0 "People"/);
  // The contents card lists History from its first article, People only from 1955.
  const row0 = table('cwic_ref_print_row0'), row1 = table('cwic_ref_print_row1');
  assert.match(row0, /NOT = \{ date < 1949\.4\.4 \} [^\n]*cwic_ref_section = 0 [^\n]*CWIC_REF_section_1/);
  assert.match(row1, /NOT = \{ date < 1955\.1\.1 \} [^\n]*cwic_ref_section = 0 [^\n]*CWIC_REF_section_2/);
  assert.doesNotMatch(row1, /\} date < 1955\.1\.1 [^\n]*cwic_ref_section = 0 [^\n]*CWIC_REF_section_2/);
  // The History list: two rows a page, in title order, three articles on two pages from 1950.
  assert.match(row0, /NOT = \{ date < 1950\.6\.25 \} [^\n]*cwic_ref_section = 1 [^\n]*cwic_ref_ipage = 0 [^\n]*CWIC_REF_title_103/);
  assert.match(row1, /NOT = \{ date < 1950\.6\.25 \} [^\n]*cwic_ref_section = 1 [^\n]*cwic_ref_ipage = 0 [^\n]*CWIC_REF_title_102/);
  assert.match(row0, /NOT = \{ date < 1950\.6\.25 \} [^\n]*cwic_ref_section = 1 [^\n]*cwic_ref_ipage = 1 [^\n]*CWIC_REF_title_101/);
  assert.equal(report.indexPages, 2);
  // A section list shows its page number; the heading names the section in view.
  assert.match(table('cwic_ref_print_pages'), /cwic_ref_article = 0 [^\n]*cwic_ref_section = 1 [^\n]*cwic_ref_ipage = 1 [^\n]*CWIC_REF_page_2_of_2/);
  assert.match(table('cwic_ref_heading'), /cwic_ref_section = 2 \} \} localization_key = CWIC_REF_section_2/);
  assert.match(table('cwic_ref_heading'), /\ttext = \{ localization_key = CWIC_REF_index_heading \}$/);
  // A contents row opens its section at the first page; an article row opens the article.
  const sg = files['common/scripted_guis/cwic_ref.txt'];
  assert.match(sg, /row0_click = \{ [^\n]*set_variable = \{ cwic_ref_pick_section = 0 \} cwic_ref_print_pick = yes [^\n]*else_if = \{ limit = \{ check_variable = \{ cwic_ref_pick_section > 0 \} \} set_variable = \{ cwic_ref_section = cwic_ref_pick_section \} set_variable = \{ cwic_ref_ipage = 0 \} \}/);
  assert.match(sg, /index_visible = \{ OR = \{ check_variable = \{ cwic_ref_article > 0 \} check_variable = \{ cwic_ref_section > 0 \} \} \}/);
  // Index from an article opens the article's own section; from a list, the contents card.
  const fx = files['common/scripted_effects/cwic_ref.txt'];
  const index = fx.slice(fx.indexOf('cwic_ref_index = {'), fx.indexOf('\r\n}', fx.indexOf('cwic_ref_index = {')));
  assert.match(index, /OR = \{ check_variable = \{ cwic_ref_article = 101 \} check_variable = \{ cwic_ref_article = 102 \} check_variable = \{ cwic_ref_article = 103 \} \} \} set_variable = \{ cwic_ref_section = 1 \}/);
  assert.match(index, /OR = \{ check_variable = \{ cwic_ref_article = 201 \} \} \} set_variable = \{ cwic_ref_section = 2 \}/);
  assert.match(index, /else = \{ set_variable = \{ cwic_ref_section = 0 \} set_variable = \{ cwic_ref_ipage = 0 \} \}/);
});

test('a one-section library keeps the plain index', () => {
  const {files} = X.build(pub, {machines: {test: machine}});
  assert.doesNotMatch(files['common/scripted_guis/cwic_ref.txt'], /cwic_ref_section|pick_section/);
  assert.doesNotMatch(files['localisation/english/cwic_ref_l_english.yml'], /CWIC_REF_section_/);
});
