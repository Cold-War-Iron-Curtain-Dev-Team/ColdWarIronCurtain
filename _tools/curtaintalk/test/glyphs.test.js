'use strict';
const test = require('node:test');
const assert = require('node:assert');
const fs = require('fs');
const path = require('path');
const glyphs = require('../src/glyphs');
const font = require('../src/font');

test('a glyph compiles to BDF rows on the baseline', () => {
  const f = glyphs.parse('FONT T\nCELL 16 12\nSPACE 4\nl asc # # # # # # # # # #\n. 10 # #\n');
  const g = font.readBdf(glyphs.bdf(f)).glyphs;
  assert.deepStrictEqual([g.get(108).width, g.get(108).height, g.get(108).bottom, g.get(108).advance], [1, 10, 0, 2]);
  assert.deepStrictEqual([g.get(46).height, g.get(46).bottom], [2, 0]);
  assert.strictEqual(g.get(32).advance, 4);
  assert.strictEqual(g.get(108).rows[0].value, 0x80);
});

test('bad glyphs are refused with file and line', () => {
  assert.throws(() => glyphs.parse('\nA cap #.\n', 'f'), /f:2: glyph A is cap and needs 9 rows/);
  assert.throws(() => glyphs.parse('A 3 #. ###\n', 'f'), /f:1: glyph A has rows of different widths/);
  assert.throws(() => glyphs.parse('A 15 # #\n', 'f'), /runs below the cell/);
  assert.throws(() => glyphs.parse('A 3 #\nA 3 #\n', 'f'), /drawn twice/);
  assert.throws(() => glyphs.parse('AB 3 #\n', 'f'), /not one character/);
});

for (const name of fs.readdirSync(path.join(__dirname, '..', 'fonts')).filter(n => n.endsWith('.glyphs'))) {
  test(`${name} covers printable ASCII and builds a proportional game font`, () => {
    const f = glyphs.parse(fs.readFileSync(path.join(__dirname, '..', 'fonts', name), 'utf8'), name);
    for (let c = 33; c < 127; c++) assert.ok(f.glyphs.has(c), `${name} has no glyph for ${String.fromCharCode(c)}`);
    const built = font.build({bdf: glyphs.bdf(f), face: f.name, file: 'x.dds', cell: [12, f.cell], ascent: f.ascent, proportional: true,
      codepoints: Array.from({length: 95}, (_, i) => 32 + i)});
    assert.ok(font.measure(built.fnt, 'The North Atlantic Treaty') > 100);
  });
}
