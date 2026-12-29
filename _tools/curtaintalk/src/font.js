'use strict';
// Bitmap fonts for the game. A BDF source becomes an AngelCode .fnt file and an
// uncompressed A8R8G8B8 .dds atlas with white glyphs, so the game's colour codes work.
//
// The layout reproduces _tools/stock_market/build_workbench.py (render_font), which was
// proved in the game with Topaz: one glyph per cell, a one-pixel gutter, rows filled left
// to right from (1, 1). A monospaced font keeps the fixed cell. A proportional font
// (proportional: true) gives each glyph its own width and advance from the BDF DWIDTH.

// Latin-1, the extra characters of Windows-1252 and basic Cyrillic: what the game's own fonts carry.
const CODEPOINTS = [
  ...range(32, 127), ...range(160, 256),
  8364, 8218, 402, 8222, 8230, 8224, 8225, 710, 8240, 352, 8249, 338, 381, 8216, 8217, 8220,
  8221, 8226, 8211, 8212, 732, 8482, 353, 8250, 339, 382, 376,
  ...range(0x400, 0x460),
];

function range(from, to) {
  return Array.from({length: to - from}, (_, i) => from + i);
}

// Glyphs of a BDF font as a Map of code point to {width, height, left, bottom, advance, rows}.
// Each row is {value, bits}: the hex number and how many bits it was written with.
function readBdf(text) {
  const glyphs = new Map();
  const props = {};
  let code = null, box = null, advance = null, rows = null;
  for (const line of text.split(/\r?\n/)) {
    const [word, ...rest] = line.trim().split(/\s+/);
    if (rows) {
      if (word === 'ENDCHAR') {
        const [width, height, left, bottom] = box;
        glyphs.set(code, {width, height, left, bottom, advance, rows});
        rows = null;
      } else {
        rows.push({value: parseInt(word, 16), bits: word.length * 4});
      }
      continue;
    }
    if (word === 'ENCODING') code = Number(rest[0]);
    else if (word === 'BBX') box = rest.map(Number);
    else if (word === 'DWIDTH') advance = Number(rest[0]);
    else if (word === 'BITMAP') rows = [];
    else if (word === 'FONT_ASCENT' || word === 'FONT_DESCENT') props[word] = Number(rest[0]);
  }
  return {glyphs, ascent: props.FONT_ASCENT, descent: props.FONT_DESCENT};
}

// The set pixels of one glyph, relative to the top-left of its cell.
function glyphPixels(glyph, ascent) {
  const top = ascent - (glyph.bottom + glyph.height);
  const out = [];
  glyph.rows.forEach(({value, bits}, r) => {
    for (let bit = 0; bit < glyph.width; bit++)
      if ((value >> (bits - 1 - bit)) & 1) out.push([glyph.left + bit, top + r]);
  });
  return out;
}

// An uncompressed A8R8G8B8 texture, the header the mod's own font textures carry.
function dds(w, h, rgba) {
  const head = Buffer.alloc(128);
  head.write('DDS ', 0, 'latin1');
  [124, 0x100F, h, w, w * 4, 0, 0].forEach((v, i) => head.writeUInt32LE(v, 4 + i * 4));
  [32, 0x41, 0, 32, 0x00FF0000, 0x0000FF00, 0x000000FF, 0xFF000000]
    .forEach((v, i) => head.writeUInt32LE(v >>> 0, 76 + i * 4));
  head.writeUInt32LE(0x1000, 108);
  const bgra = Buffer.from(rgba);
  for (let i = 0; i < bgra.length; i += 4) { bgra[i] = rgba[i + 2]; bgra[i + 2] = rgba[i]; }
  return Buffer.concat([head, bgra]);
}

// Build the game files of one font.
//   bdf: the BDF source text      face: the name written into the .fnt
//   file: the texture's file name, without folder (for example "cwic_topaz_16")
//   cell: [w, h] of a glyph cell  ascent: pixels from the cell top to the baseline
//   atlas: the square texture size  codepoints: which characters to carry
function build({bdf, face, file, cell, ascent, atlas = 256, codepoints = CODEPOINTS, proportional = false}) {
  const {glyphs} = readBdf(bdf);
  const codes = codepoints.filter(c => glyphs.has(c));
  const [cw, ch] = cell;
  const pitch = [cw + 1, ch + 1];
  const perRow = Math.floor((atlas - 1) / pitch[0]);
  if (codes.length > perRow * Math.floor((atlas - 1) / pitch[1]))
    throw new Error('The font atlas is too small for the character set of ' + face + '.');
  // White everywhere, so a scaled edge has no dark fringe.
  const rgba = Buffer.alloc(atlas * atlas * 4);
  for (let i = 0; i < rgba.length; i += 4) rgba[i] = rgba[i + 1] = rgba[i + 2] = 255;
  const lines = [
    `info face="${face}" size=${ch} bold=0 italic=0 charset="" unicode=1 stretchH=100 ` +
      'smooth=0 aa=1 padding=0,0,0,0 spacing=1,1 outline=0',
    `common lineHeight=${ch} base=${ascent} scaleW=${atlas} scaleH=${atlas} pages=1 packed=0 ` +
      'alphaChnl=1 redChnl=0 greenChnl=0 blueChnl=0',
    `page id=0 file="${file}.dds"`,
    `chars count=${codes.length}`,
  ];
  codes.forEach((code, n) => {
    const glyph = glyphs.get(code);
    const x = 1 + (n % perRow) * pitch[0], y = 1 + Math.floor(n / perRow) * pitch[1];
    for (const [px, py] of glyphPixels(glyph, ascent))
      if (px >= 0 && px < cw && py >= 0 && py < ch) rgba[((y + py) * atlas + x + px) * 4 + 3] = 255;
    const width = proportional ? Math.min(cw, Math.max(glyph.advance, 1)) : cw;
    const advance = proportional ? glyph.advance : cw;
    lines.push(`char id=${String(code).padEnd(5)} x=${String(x).padEnd(4)} y=${String(y).padEnd(4)} ` +
      `width=${width} height=${ch} xoffset=0 yoffset=0 xadvance=${advance} page=0 chnl=15`);
  });
  return {fnt: Buffer.from([...lines, ''].join('\n'), 'ascii'), dds: dds(atlas, atlas, rgba), codes};
}

// Parse an AngelCode .fnt file once so repeated line measurements avoid regex scanning.
function parseFnt(fnt) {
  if (fnt && typeof fnt === 'object' && fnt.advances instanceof Map) return fnt;
  const text = Buffer.isBuffer(fnt) ? fnt.toString('ascii') : String(fnt);
  const face = text.match(/info\s+[^\r\n]*face="([^"]*)"/)?.[1] || '';
  const size = Number(text.match(/info\s+[^\r\n]*size=(\d+)/)?.[1] || 0);
  const lineHeight = Number(text.match(/common\s+[^\r\n]*lineHeight=(\d+)/)?.[1] || size);
  const base = Number(text.match(/common\s+[^\r\n]*base=(\d+)/)?.[1] || 0);
  const file = text.match(/page\s+[^\r\n]*file="([^"]*)"/)?.[1] || '';
  const advances = new Map();
  for (const m of text.matchAll(/char id=(\d+)\s.*?xadvance=(\d+)/g)) {
    advances.set(Number(m[1]), Number(m[2]));
  }
  return {face, size, lineHeight, base, file, advances};
}

// Width in pixels of a line of text set in a built font (for pagination at build time).
function measure(fnt, text) {
  const {advances} = parseFnt(fnt);
  let w = 0;
  for (const c of text) {
    const a = advances.get(c.codePointAt(0));
    if (a === undefined) throw new Error('The font has no glyph for ' + JSON.stringify(c) + '.');
    w += a;
  }
  return w;
}

module.exports = {CODEPOINTS, readBdf, build, parseFnt, measure, dds};
