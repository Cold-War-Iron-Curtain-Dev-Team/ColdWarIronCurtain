'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const P = require('../src/reference');
const Pub = require('../src/publication');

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

test('Reference.is and Publication.is are mutually exclusive', () => {
  const refSrc = base.join('\n');
  const pubSrc = 'PUBLICATION room "The Computer Room"\nARTICLE home "Home"\nEND ARTICLE';
  const stackSrc = 'STACK demo\nCARD home\nCLEAR ink';
  assert.equal(P.is(refSrc), true);
  assert.equal(Pub.is(refSrc), false);
  assert.equal(P.is(pubSrc), false);
  assert.equal(Pub.is(pubSrc), true);
  assert.equal(P.is(stackSrc), false);
  assert.equal(Pub.is(stackSrc), false);
  assert.equal(P.is('# comment\n\nPUBLICATION cold_war\n'), true);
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

test('optional media cast, chapters, and revision MEDIA/PLAY validate cleanly', () => {
  const withMedia = [
    ...base.slice(0, 6),
    'PHOTO sign_pic "media/nato.webp" "NARA" "Public domain"',
    'AUDIO pulse "media/sputnik.ogg" "NASA" "Public domain" 0 3000',
    'MOVIE clip "media/clip.webm" "Archive" "Public domain" 0 6000',
    'CHAPTER clip 0 "Start" "Opening frame."',
    'CHAPTER clip 3000 "Second" "Second half."',
    ...base.slice(6, 11),
    '    MEDIA sign_pic "Washington signing, 1949"',
    '    PLAY clip',
    ...base.slice(11),
  ];
  const pub = compile(withMedia);
  assert.equal(pub.media.clip.chapters.length, 2);
  assert.equal(pub.articles[0].revisions[0].media.length, 2);

  fails(withMedia.map(l => l.includes('media/nato.webp') ? 'PHOTO sign_pic "../escape.webp" "NARA" "PD"' : l), /project-relative/);
  fails(withMedia.map(l => l === '    PLAY clip' ? '    PLAY sign_pic' : l), /PLAY expects AUDIO or MOVIE/);
  fails(withMedia.map(l => l === '    PLAY clip' ? '    MEDIA nonexistent' : l), /Unknown media nonexistent/);
  fails(withMedia.map(l => l === 'CHAPTER clip 3000 "Second" "Second half."' ? 'CHAPTER clip 0 "Bad" "Non-increasing."' : l), /increase from 0 ms/);
});

test('session supports date scrubbing, bloc switch, history, tours, bookmarks and citations', () => {
  const pub = compile(base);
  const s = P.session(pub, {date: '1949-06-01', bloc: 'west'});
  assert.equal(s.open('history.nato'), true);
  assert.equal(s.open('history.korea'), false); // not yet written in 1949
  assert.equal(s.toggleBookmark(), true);
  assert.equal(s.view().citations[0].key, 'treaty');

  s.setDate('1951-06-01', 'west');
  assert.equal(s.open('history.korea'), true);
  assert.equal(s.back(), true);
  assert.equal(s.view().current.article.name, 'history.nato');
  assert.equal(s.forward(), true);
  assert.equal(s.view().current.article.name, 'history.korea');

  assert.equal(s.startTour('main'), true);
  assert.equal(s.view().current.article.name, 'history.nato');
  assert.equal(s.stepTour(1), true);
  assert.equal(s.view().current.article.name, 'history.korea');

  // Rewinding before Korea existed returns to index cleanly.
  const moved = s.setDate('1949-05-01', 'west');
  assert.equal(moved.switchedToIndex, true);
  assert.equal(s.view().current, null);

  // Switch bloc to east.
  s.setDate('1955-01-01', 'east');
  assert.equal(s.view().edition.key, 'bse2');

  const roundtrip = P.session(pub, {saved: s.save()});
  assert.equal(roundtrip.bloc, 'east');
  assert.ok(roundtrip.bookmarks.has(17));
});

test('nextArticleId, dates, replaceLine, and insertLines preserve formatting', () => {
  const pub = compile(['PUBLICATION x', 'RETIRED 20', ...base.slice(1)]);
  assert.equal(P.nextArticleId(pub), 21);
  assert.deepEqual(P.dates(pub, 'west').map(P.dateText), ['1949-01-01', '1949-04-04', '1950-06-25', '1951-01-01', '1973-02-01']);

  const crlf = 'line1\r\nline2\r\nline3\r\n';
  assert.equal(P.replaceLine(crlf, 2, 'updated'), 'line1\r\nupdated\r\nline3\r\n');
  assert.equal(P.insertLines(crlf, 2, ['a', 'b']), 'line1\r\na\r\nb\r\nline2\r\nline3\r\n');
  assert.throws(() => P.replaceLine(crlf, 99, 'x'), /out of range/);
});

test('examples/reference.ctp compiles cleanly with zero unused sources', () => {
  const raw = fs.readFileSync(path.join(__dirname, '../examples/reference.ctp'), 'utf8');
  const pub = P.compile(raw, {file: 'reference.ctp'});
  assert.equal(pub.name, 'cold_war_reference');
  assert.equal(pub.articles.length, 5);
  assert.equal(pub.editions.length, 5);
  assert.deepEqual(pub.unusedSources, []);
  assert.equal(P.nextArticleId(pub), 7);
});
