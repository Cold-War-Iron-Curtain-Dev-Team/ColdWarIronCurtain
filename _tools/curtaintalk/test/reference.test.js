'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const P = require('../src/reference');

const base = [
  'PUBLICATION library',
  'EDITION print FROM 1949-01-01 UNTIL 1973-01-31 ON bound_set',
  'EDITION terminal FROM 1973-02-01 UNTIL 1985-12-31 ON retrieval_terminal',
  'EDITION bse2 FROM 1950-01-01 UNTIL 1968-12-31 ON bse_print BLOC east',
  'SOURCE treaty "The North Atlantic Treaty" | https://example.org/treaty | Article 5',
  'SOURCE korea "The Korean War" | https://example.org/korea',
  'ARTICLE 17 history.nato "A treaty across the Atlantic"',
  '  SECTION History',
  '  TAG USA',
  '  REVISION 1949-04-04',
  '    TEXT Twelve governments signed the treaty in Washington. ^treaty',
  '  REVISION 1951-01-01',
  '    TEXT After [[history.korea|the war in Korea]] began, an integrated command followed. ^treaty ^korea',
  '    SEE history.korea',
  'END ARTICLE',
  'ARTICLE 3 history.korea "War in Korea"',
  '  REVISION 1950-06-25',
  '    TEXT North Korean forces crossed the 38th parallel. ^korea',
  'END ARTICLE',
  'TOUR main history.nato history.korea',
];
const compile = (lines, opts) => P.compile(lines.join('\r\n'), opts);
const fails = (lines, pattern) => assert.throws(() => compile(lines), pattern);
const swap = (find, replace) => base.map(l => l === find ? replace : l);

test('reads articles, revisions, links, citations, editions and tours', () => {
  const pub = compile(base);
  assert.equal(pub.name, 'library');
  assert.deepEqual(pub.articles.map(a => [a.id, a.name]), [[17, 'history.nato'], [3, 'history.korea']]);
  const nato = pub.articles[0];
  assert.equal(nato.tag, 'USA');
  assert.equal(nato.revisions.length, 2);
  assert.deepEqual(nato.revisions[1].paragraphs[0].cites, ['treaty', 'korea']);
  assert.deepEqual(nato.revisions[1].paragraphs[0].parts.map(p => p.to || null), [null, 'history.korea', null]);
  assert.equal(nato.revisions[1].paragraphs[0].parts[1].text, 'the war in Korea');
  assert.deepEqual(pub.tours.main.stops, ['history.nato', 'history.korea']);
  assert.deepEqual(pub.unusedSources, []);
});

test('a reader on a given day sees the edition in force and only revisions already written', () => {
  const pub = compile(base);
  let view = P.at(pub, '1949-06-01');
  assert.equal(view.edition.key, 'print');
  assert.deepEqual(view.articles.map(x => x.article.name), ['history.nato']);
  view = P.at(pub, '1950-07-01');
  assert.equal(view.articles.find(x => x.article.name === 'history.nato').revision.from, P.day('1949-04-04'));
  view = P.at(pub, '1980-01-01');
  assert.equal(view.edition.key, 'terminal');
  assert.equal(view.articles[0].revision.from, P.day('1951-01-01'));
  assert.equal(P.at(pub, '1955-01-01', 'east').edition.key, 'bse2');
  assert.equal(P.at(pub, '1949-06-01', 'east').edition, null);
});

test('no revision may link to an article from its future', () => {
  fails(swap('  REVISION 1951-01-01', '  REVISION 1950-01-01'), /links to history\.korea, which first appears on 1950-06-25/);
});

test('article numbers are permanent: unique and never retired', () => {
  fails(swap('ARTICLE 3 history.korea "War in Korea"', 'ARTICLE 17 history.korea "War in Korea"'), /number 17 is used twice/);
  fails(['PUBLICATION x', 'RETIRED 3', ...base.slice(1)], /number 3 is retired/);
  fails(swap('ARTICLE 3 history.korea "War in Korea"', 'ARTICLE history.korea "War in Korea"'), /number is permanent/);
});

test('every paragraph cites a declared source', () => {
  fails(swap('    TEXT North Korean forces crossed the 38th parallel. ^korea', '    TEXT North Korean forces crossed the 38th parallel.'), /cites a source/);
  fails(swap('    TEXT North Korean forces crossed the 38th parallel. ^korea', '    TEXT North Korean forces crossed the 38th parallel. ^nowhere'), /Unknown source \^nowhere/);
});

test('text is printable ASCII, as the house style requires', () => {
  fails(swap('    TEXT North Korean forces crossed the 38th parallel. ^korea', '    TEXT Forces crossed the parallel \u2014 in June. ^korea'), /U\+2014/);
});

test('editions of one bloc join without gaps or overlaps', () => {
  fails(swap('EDITION terminal FROM 1973-02-01 UNTIL 1985-12-31 ON retrieval_terminal', 'EDITION terminal FROM 1973-01-15 UNTIL 1985-12-31 ON retrieval_terminal'), /overlaps print/);
  fails(swap('EDITION terminal FROM 1973-02-01 UNTIL 1985-12-31 ON retrieval_terminal', 'EDITION terminal FROM 1973-03-01 UNTIL 1985-12-31 ON retrieval_terminal'), /gap before edition terminal/);
  fails(swap('EDITION terminal FROM 1973-02-01 UNTIL 1985-12-31 ON retrieval_terminal', 'EDITION terminal FROM 1973-02-30 UNTIL 1985-12-31 ON retrieval_terminal'), /No such date/);
});

test('diagnostics name the file and line, also inside an included file', () => {
  const files = {'part.ctp': ['ARTICLE 9 extra.one "Extra"', '  REVISION 1960-01-01', '    TEXT Unsourced paragraph.', 'END ARTICLE'].join('\n')};
  const main = [...base, 'INCLUDE part.ctp'];
  assert.throws(() => compile(main, {file: 'main.ctp', read: n => files[n]}),
    e => e.file === 'part.ctp' && e.line === 3 && /cites a source/.test(e.message));
  files['part.ctp'] = files['part.ctp'].replace('paragraph.', 'paragraph. ^korea');
  assert.equal(compile(main, {file: 'main.ctp', read: n => files[n]}).articles.length, 3);
  assert.throws(() => compile([...main, 'INCLUDE part.ctp'], {file: 'main.ctp', read: n => files[n]}), /included twice/);
});

test('structure errors are reported where they happen', () => {
  fails(base.slice(0, 14), /has no END ARTICLE/);
  fails(base.filter((l, i) => i !== 14), /Close article history\.nato with END ARTICLE first/);
  fails(swap('  REVISION 1951-01-01', '  REVISION 1949-01-01'), /date order/);
  fails(swap('  TAG USA', '  TAG usa'), /country tag/);
  fails(swap('TOUR main history.nato history.korea', 'TOUR main history.nato history.nowhere'), /unknown article history\.nowhere/);
  fails(swap('    SEE history.korea', '    SEE history.nato'), /does not link to itself/);
});
