'use strict';
// Hand-drawn bitmap faces. A .glyphs file holds each glyph as rows of '#' (ink) and '.'
// (paper); glyphs.bdf() turns it into BDF text for font.js. The format, in short:
//
//   # a comment
//   FONT Name of the face
//   CELL 16 12            the line height, then the rows above the baseline
//   SPACE 4               the advance of the space
//   TOP cap 3 9           a kind: the row its glyphs start on and how many rows they have
//   A cap ...#... ..#.#.. ...   a glyph: the character (or U+XXXX), a kind or a start row, the rows
//
// A glyph's advance is its width plus one column. Rows must all be the same width, a glyph of
// a named kind must have that kind's number of rows, and none may run out of the cell.

const KINDS = {asc: [2, 10], cap: [3, 9], x: [5, 7], xd: [5, 10], ad: [2, 13]};

function parse(text, file = 'glyphs') {
  const font = {name: null, cell: 16, ascent: 12, space: 4, glyphs: new Map(), kinds: {...KINDS}};
  text.split(/\r?\n/).forEach((raw, i) => {
    const line = raw.trim();
    const fail = message => { throw new Error(`${file}:${i + 1}: ${message}`); };
    if (!line || line.startsWith('# ') || line === '#') return;
    const words = line.split(/\s+/);
    const [head, ...rest] = words;
    if (head === 'FONT') { font.name = rest.join(' '); return; }
    if (head === 'CELL') { [font.cell, font.ascent] = rest.map(Number); return; }
    if (head === 'SPACE') { font.space = Number(rest[0]); return; }
    if (head === 'TOP') { font.kinds[rest[0]] = [Number(rest[1]), Number(rest[2])]; return; }
    const ch = /^U\+[0-9A-F]{4,6}$/i.test(head) ? parseInt(head.slice(2), 16)
      : [...head].length === 1 ? head.codePointAt(0) : fail(`"${head}" is not one character or U+XXXX`);
    const [kind, ...rows] = rest;
    if (!rows.length) fail(`glyph ${head} has no rows`);
    let top;
    if (/^\d+$/.test(kind)) top = Number(kind);
    else if (font.kinds[kind]) {
      const [start, count] = font.kinds[kind];
      if (rows.length !== count) fail(`glyph ${head} is ${kind} and needs ${count} rows, not ${rows.length}`);
      top = start;
    } else fail(`glyph ${head} has unknown kind "${kind}"`);
    const width = rows[0].length;
    if (rows.some(r => r.length !== width || /[^#.]/.test(r))) fail(`glyph ${head} has rows of different widths or stray marks`);
    if (top + rows.length > font.cell) fail(`glyph ${head} runs below the cell`);
    if (font.glyphs.has(ch)) fail(`glyph ${head} is drawn twice`);
    font.glyphs.set(ch, {top, rows});
  });
  return font;
}

function bdf(font) {
  const codes = [32, ...[...font.glyphs.keys()].filter(c => c !== 32)].sort((a, b) => a - b);
  const out = ['STARTFONT 2.1', `FONT -cwic-${font.name || 'unnamed'}-Medium-R-Normal--${font.cell}-120-72-72-P-60-ISO10646-1`,
    `SIZE ${font.cell} 72 72`, `FONTBOUNDINGBOX ${font.cell} ${font.cell} 0 ${font.ascent - font.cell}`,
    'STARTPROPERTIES 2', `FONT_ASCENT ${font.ascent}`, `FONT_DESCENT ${font.cell - font.ascent}`, 'ENDPROPERTIES',
    `CHARS ${codes.length}`];
  for (const code of codes) {
    const g = font.glyphs.get(code) || {top: 0, rows: ['.'.repeat(Math.max(font.space - 1, 1))]};
    const width = g.rows[0].length, digits = Math.ceil(width / 8) * 2;
    const advance = code === 32 ? font.space : width + 1;
    out.push(`STARTCHAR U+${code.toString(16).toUpperCase().padStart(4, '0')}`, `ENCODING ${code}`,
      'SWIDTH 500 0', `DWIDTH ${advance} 0`, `BBX ${width} ${g.rows.length} 0 ${font.ascent - g.top - g.rows.length}`, 'BITMAP');
    for (const r of g.rows) {
      const bits = r.replace(/#/g, '1').replace(/\./g, '0').padEnd(digits * 4, '0');
      out.push(parseInt(bits, 2).toString(16).toUpperCase().padStart(digits, '0'));
    }
    out.push('ENDCHAR');
  }
  out.push('ENDFONT');
  return out.join('\n') + '\n';
}

module.exports = {KINDS, parse, bdf};
