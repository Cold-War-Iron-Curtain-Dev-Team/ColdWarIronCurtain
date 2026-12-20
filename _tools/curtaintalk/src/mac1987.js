'use strict';
// The 1987 Macintosh reader: a compact Macintosh SE (platinum, 512x342 1-bit) running a
// HyperCard 1.x stack at the Browsing user level. It is drawn here by code, at true size,
// from period references (Apple, HyperCard User's Guide, 1987; Human Interface Guidelines,
// 1987; Goodman, The Complete HyperCard Handbook, 2nd ed., 1988; the Voyager CD Companion
// to Beethoven's Ninth, 1989, as the model of a 1-bit reference stack). No Apple bitmap,
// icon, logo or font is copied: the faces are fonts/sans12.glyphs and fonts/system12.glyphs.
//
// The window is the case (620x560) with the screen at (54, 50). On the screen:
//   menu bar     rows 0-19 (19 is the black rule); File, Edit, Go: the Browsing menus
//   card frame   a double rule, as reference stacks of the time drew one
//   title plaque a shadow-style box at the top centre
//   text field   a rectangle field, 14 lines of 16 px in the 12 px sans
//   see also     shadow-style buttons, one per linked article, in the right column
//   bottom bar   Index, previous arrow, "n of N", next arrow, Quit
// Open point for the user: the Apple menu's place (x 10-36) is left empty, because its
// title is Apple's logo.
const fs = require('fs');
const path = require('path');
const G = require('./glyphs');
const F = require('./font');
const B = require('./binary');

const KEY = 'mac1987';
const SIZE = [620, 560], SCREEN = {x: 54, y: 50, w: 512, h: 342};
const BLACK = [0, 0, 0, 255], WHITE = [255, 255, 255, 255], CLEAR = [255, 255, 255, 0];
// Platinum, the warm light grey of the 1987 cases, in three lights and a groove shade.
const PLAT = {face: [218, 214, 202, 255], lit: [236, 233, 224, 255], shade: [176, 171, 160, 255],
  recess: [204, 200, 188, 255], groove: [168, 163, 152, 255], glass: [38, 38, 36, 255], slot: [28, 28, 28, 255]};

const FONTS = {
  sans: {file: 'sans12.glyphs', name: 'cwic_mac_sans_12', texture: 'cwic_mac_sans_12'},
  system: {file: 'system12.glyphs', name: 'cwic_mac_system_12', texture: 'cwic_mac_system_12'},
};

function faces(dir = path.join(__dirname, '..', 'fonts')) {
  const out = {};
  for (const [k, f] of Object.entries(FONTS)) {
    const face = G.parse(fs.readFileSync(path.join(dir, f.file), 'utf8'), f.file);
    const built = F.build({bdf: G.bdf(face), face: face.name, file: f.texture, cell: [12, face.cell], ascent: face.ascent,
      proportional: true, codepoints: Array.from({length: 95}, (_, i) => 32 + i)});
    out[k] = {...f, face, fnt: built.fnt, dds: built.dds};
  }
  return out;
}

// An RGBA picture with the few drawing operations the chrome needs.
function canvas(width, height, fill = CLEAR) {
  const rgba = Buffer.alloc(width * height * 4);
  const set = (x, y, c) => { if (x >= 0 && y >= 0 && x < width && y < height) rgba.set(c, (y * width + x) * 4); };
  const rect = (x, y, w, h, c) => { for (let j = y; j < y + h; j++) for (let i = x; i < x + w; i++) set(i, j, c); };
  const frame = (x, y, w, h, c, t = 1) => { rect(x, y, w, t, c); rect(x, y + h - t, w, t, c); rect(x, y, t, h, c); rect(x + w - t, y, t, h, c); };
  // A rectangle with quarter-circle corners of radius r.
  const round = (x, y, w, h, r, c) => {
    for (let j = 0; j < h; j++) for (let i = 0; i < w; i++) {
      const cx = i < r ? r - i - 0.5 : i >= w - r ? i - (w - r) + 0.5 : 0;
      const cy = j < r ? r - j - 0.5 : j >= h - r ? j - (h - r) + 0.5 : 0;
      if (cx * cx + cy * cy <= r * r) set(x + i, y + j, c);
    }
  };
  // Text in a glyph face; returns the width drawn. y is the top of the 16 px cell.
  const text = (x, y, s, face, c = BLACK) => {
    const x0 = x;
    for (const ch of s) {
      if (ch === ' ') { x += face.space; continue; }
      const g = face.glyphs.get(ch.codePointAt(0));
      if (!g) throw new Error('The face ' + face.name + ' has no glyph for ' + JSON.stringify(ch) + '.');
      g.rows.forEach((row, j) => [...row].forEach((p, i) => { if (p === '#') set(x + i, y + g.top + j, c); }));
      x += g.rows[0].length + 1;
    }
    return x - x0;
  };
  const width_ = (s, face) => [...s].reduce((w, ch) => w + (ch === ' ' ? face.space : face.glyphs.get(ch.codePointAt(0)).rows[0].length + 1), 0);
  const paste = (pic, x, y) => {
    for (let j = 0; j < pic.height; j++) for (let i = 0; i < pic.width; i++) {
      const at = (j * pic.width + i) * 4;
      if (pic.rgba[at + 3]) set(x + i, y + j, pic.rgba.subarray(at, at + 4));
    }
  };
  rect(0, 0, width, height, fill);
  return {width, height, rgba, set, rect, frame, round, text, measure: width_, paste};
}

// HyperCard's shadow button: white, a one-pixel border and a two-pixel shadow right and below.
function shadowButton(w, h, label, face) {
  const c = canvas(w + 2, h + 2);
  c.rect(2, 2, w, h, BLACK);
  c.rect(0, 0, w, h, WHITE);
  c.frame(0, 0, w, h, BLACK);
  if (label) c.text(Math.floor((w - c.measure(label, face)) / 2), Math.floor((h - 16) / 2) + 1, label, face);
  return c;
}

// An outline arrow pointing left or right, drawn in a 28x22 box.
function arrow(dir) {
  const c = canvas(28, 22);
  const head = (x, y) => c.set(dir === 'left' ? x : 27 - x, y, BLACK);
  // Outline: a head of 10 px and a shaft 8 px tall.
  for (let i = 0; i <= 10; i++) { head(3 + i, 10 - i); head(3 + i, 11 + i); }
  for (let x = 13; x <= 24; x++) { head(x, 7); head(x, 14); }
  for (let y = 7; y <= 14; y++) head(24, y);
  for (let y = 0; y <= 7; y++) { head(13, y); head(13, 14 + y); }
  return c;
}

function screen(fonts) {
  const s = canvas(SCREEN.w, SCREEN.h, WHITE), sys = fonts.system.face;
  // Menu bar: Browsing level (User's Guide, 1987). The Apple menu's place is left empty.
  s.rect(0, 19, SCREEN.w, 1, BLACK);
  let x = 45;
  for (const title of ['File', 'Edit', 'Go']) x += s.text(x, 2, title, sys) + 18;
  // Card frame: an outer hairline and an inner two-pixel rule.
  s.frame(3, 23, 506, 316, BLACK);
  s.frame(6, 26, 500, 310, BLACK, 2);
  // Title plaque.
  s.paste(shadowButton(240, 22, '', sys), 136, 32);
  // Text field.
  s.frame(14, 62, 330, 232, BLACK);
  // See also.
  s.text(352, 64, 'See also', sys);
  s.rect(352, 80, 148, 1, BLACK);
  // Bottom bar: the rule and the page box; the buttons are sprites of their own.
  s.rect(8, 298, 496, 1, BLACK);
  s.frame(228, 304, 68, 22, BLACK);
  return s;
}

function caseArt() {
  const c = canvas(...SIZE);
  const [w, h] = SIZE;
  // Body: shadow below and right, light above and left.
  c.round(0, 0, w, h, 12, PLAT.shade);
  c.round(0, 0, w - 3, h - 3, 12, PLAT.lit);
  c.round(2, 2, w - 5, h - 5, 11, PLAT.face);
  // The screen bezel: a shallow recess, shaded above and lit below.
  c.round(30, 26, 560, 390, 16, PLAT.lit);
  c.round(30, 26, 558, 388, 16, PLAT.shade);
  c.round(32, 28, 556, 386, 15, PLAT.recess);
  // The tube's dark surround and the screen.
  c.round(44, 40, 532, 362, 10, PLAT.glass);
  // Parting line between the bezel and the lower front.
  c.rect(8, 440, w - 16, 1, PLAT.shade);
  c.rect(8, 441, w - 16, 1, PLAT.lit);
  // Floppy drive: a recessed bay and its slot.
  c.round(372, 466, 164, 26, 5, PLAT.shade);
  c.round(373, 467, 162, 24, 4, PLAT.recess);
  c.rect(384, 477, 140, 4, PLAT.slot);
  c.rect(384, 481, 140, 1, PLAT.lit);
  // Short vertical grooves along the base.
  for (let x = 20; x < w - 20; x += 6) { c.rect(x, 528, 1, 20, PLAT.groove); c.rect(x + 1, 528, 1, 20, PLAT.lit); }
  return c;
}

// The start-up, as the SE showed it in 1987 (Macintosh SE Owner's Guide, 1988, pp. 15 and
// 46-47; System Software User's Guide 6.0.4, 1989, p. 4; positions measured on System 4.2
// captures, see _local/encyclopedia-research/machines/mac1987.md): a beep, a grey screen, an
// icon of a smiling Macintosh, the "Welcome to Macintosh." box, then the application set to
// open at start-up (Special > Set Startup) instead of the Finder: HyperCard, opening on the
// reader's card with an iris. The drawings are our own. No source gives seconds for any
// step: the lengths below are estimates, a quarter second a frame.
const BOOT_MS = 250;
const BOOT = [['dark', 2], ['grey', 6], ['icon', 6], ['welcome', 8], ['launch', 3], ['iris', 5], ['hole', 1]];

// A smiling compact Macintosh, 20 x 24, drawn for this mod.
const SMILE = [
  '.##################.', '#..................#', '#.################.#', '#.#..............#.#',
  '#.#..#........#..#.#', '#.#..#........#..#.#', '#.#..............#.#', '#.#.......#......#.#',
  '#.#......##......#.#', '#.#..............#.#', '#.#...#......#...#.#', '#.#....######....#.#',
  '#.#..............#.#', '#.################.#', '#..................#', '#..................#',
  '#..................#', '#.##.......#######.#', '#..................#', '#..................#',
  '#..................#', '####################', '#..................#', '####################'];

function grey(s) {
  for (let y = 0; y < s.height; y++) for (let x = 0; x < s.width; x++) s.set(x, y, (x + y) % 2 ? BLACK : WHITE);
}
// The tube's rounded corners, 5 px, black.
function corners(s) {
  const r = 5;
  for (let j = 0; j < r; j++) for (let i = 0; i < r; i++) {
    const dx = r - i - 0.5, dy = r - j - 0.5;
    if (dx * dx + dy * dy > r * r) for (const [x, y] of [[i, j], [s.width - 1 - i, j], [i, s.height - 1 - j], [s.width - 1 - i, s.height - 1 - j]]) s.set(x, y, BLACK);
  }
}
function art(s, rows, x, y, halo) {
  if (halo) s.rect(x - 1, y - 1, rows[0].length + 2, rows.length + 2, WHITE);
  rows.forEach((row, j) => [...row].forEach((p, i) => s.set(x + i, y + j, p === '#' ? BLACK : WHITE)));
}
// A desk machine with its keyboard and mouse, 32 x 32, drawn for this mod.
function machineIcon(s, x, y) {
  s.rect(x, y, 32, 32, WHITE);
  s.frame(x + 8, y + 1, 16, 21, BLACK);
  s.frame(x + 10, y + 3, 12, 10, BLACK);
  s.rect(x + 15, y + 17, 7, 1, BLACK);
  s.rect(x + 9, y + 22, 14, 2, BLACK);
  for (let j = 0; j < 5; j++) s.rect(x + 2 + (4 - j), y + 26 + j, 21, 1, j === 0 || j === 4 ? BLACK : WHITE);
  s.rect(x + 2, y + 30, 1, 1, BLACK);
  for (let j = 26; j <= 30; j++) { s.set(x + 6 - (j - 26), j + y, BLACK); s.set(x + 26 - (j - 26), j + y, BLACK); }
  s.frame(x + 27, y + 26, 4, 5, BLACK);
  s.rect(x + 29, y + 23, 1, 3, BLACK);
}
// The wristwatch pointer of a long operation (Human Interface Guidelines, 1987, p. 94).
function watch(s, x, y) {
  s.rect(x + 4, y, 6, 3, BLACK); s.rect(x + 4, y + 13, 6, 3, BLACK);
  s.round(x + 1, y + 2, 12, 12, 6, BLACK);
  s.round(x + 2, y + 3, 10, 10, 5, WHITE);
  s.rect(x + 7, y + 5, 1, 4, BLACK); s.rect(x + 7, y + 8, 3, 1, BLACK);
}
function desktop(s, fonts) {
  grey(s);
  s.rect(0, 0, s.width, 19, WHITE);
  s.rect(0, 19, s.width, 1, BLACK);
  corners(s);
}

// The frames of the start-up, screen-sized; null is a hole.
function bootFrames(fonts) {
  const sys = fonts.system.face, frames = [];
  const make = () => canvas(SCREEN.w, SCREEN.h, BLACK);
  const still = {
    dark: () => make(),
    grey: () => { const s = make(); grey(s); corners(s); return s; },
    icon: () => { const s = make(); grey(s); corners(s); art(s, SMILE, 256 - 10, 161 - 12, true); return s; },
    welcome: () => {
      const s = make(); grey(s); corners(s);
      // The box measured at x 32-479, y 64-189: 1 px black, 2 px white, 2 px black, white inside.
      s.rect(32, 64, 448, 126, BLACK); s.rect(33, 65, 446, 124, WHITE); s.rect(35, 67, 442, 120, BLACK); s.rect(37, 69, 438, 116, WHITE);
      machineIcon(s, 56, 89);
      s.text(193, 96, 'Welcome to Macintosh.', sys);
      return s;
    },
    launch: () => { const s = make(); desktop(s, fonts); watch(s, 249, 163); return s; },
  };
  for (const [step, count] of BOOT) for (let n = 0; n < count; n++) {
    if (step === 'hole') frames.push(null);
    else if (step === 'iris') {
      // A rectangle opening from the centre of the screen onto the card (Goodman, 1988, p. 462).
      const s = make(); desktop(s, fonts);
      const f = (n + 1) / (count + 1), w = Math.round(SCREEN.w * f / 2) * 2, h = Math.round(SCREEN.h * f / 2) * 2;
      s.rect((SCREEN.w - w) / 2, (SCREEN.h - h) / 2, w, h, CLEAR);
      frames.push(s);
    } else frames.push(still[step]());
  }
  return frames;
}

// The frames side by side, as one strip under the game's 16,384 px texture limit.
function bootStrip(fonts) {
  const frames = bootFrames(fonts), strip = canvas(SCREEN.w * frames.length, SCREEN.h);
  if (strip.width > 16384) throw new Error('The start-up strip is ' + strip.width + ' px wide; the game takes 16,384.');
  frames.forEach((f, i) => { if (f) strip.paste(f, i * SCREEN.w, 0); });
  return {strip, frames: frames.length};
}

// The machine profile for src/reference_cwic.js, with window-relative positions.
function profile(fonts, prefix = 'cwic_ref') {
  const at = (x, y) => ({x: SCREEN.x + x, y: SCREEN.y + y});
  const g = n => 'GFX_' + prefix + '_' + KEY + '_' + n;
  const ui = {name: fonts.system.name, fnt: fonts.system.fnt}, sans = {name: fonts.sans.name, fnt: fonts.sans.fnt};
  return {
    key: KEY, size: SIZE, background: g('case'), font: sans, ui, label: sans, link: null,
    text: {...at(20, 66), w: 320, lines: 14, lineHeight: 16},
    title: {...at(144, 35), w: 224, format: 'centre'},
    page: {...at(230, 307), w: 64, format: 'centre'},
    links: {...at(352, 88), w: 148, dy: 26, slots: 7, sprite: g('link')},
    index: {...at(20, 66), w: 320, dy: 20, rows: 11, sprite: g('row')},
    buttons: {index: {...at(14, 304), sprite: g('index')}, prev: {...at(196, 304), sprite: g('prev')},
      next: {...at(300, 304), sprite: g('next')}, close: {...at(434, 304), sprite: g('quit')}},
    // The start-up keeps the existing Macintosh chime (the user's ruling, 2026-12-20).
    boot: {...at(0, 0), sprite: g('boot'), sound: 'cwic_macintosh_startup'},
  };
}

// Every picture of the reader, by sprite name.
function pictures(fonts) {
  const art = caseArt();
  art.paste(screen(fonts), SCREEN.x, SCREEN.y);
  const sys = fonts.system.face;
  return {case: art, link: shadowButton(148, 20, '', sys), row: canvas(320, 18), index: shadowButton(64, 22, 'Index', sys),
    quit: shadowButton(64, 22, 'Quit', sys), prev: arrow('left'), next: arrow('right')};
}

// The mod files for the machine: textures, fonts and their .gfx entries.
function files(fonts, prefix = 'cwic_ref') {
  const out = {}, gfx = ['spriteTypes = {'], dir = 'gfx/interface/' + prefix + '/';
  for (const [n, pic] of Object.entries(pictures(fonts))) {
    const file = dir + KEY + '_' + n + '.dds';
    out[file] = Buffer.from(B.dds(pic.width, pic.height, pic.rgba));
    gfx.push('\tspriteType = {', '\t\tname = "GFX_' + prefix + '_' + KEY + '_' + n + '"', '\t\ttexturefile = "' + file + '"', '\t}');
  }
  // The start-up strip, compressed: 1-bit art packs small, where a raw texture would not.
  const {strip, frames} = bootStrip(fonts), bootFile = dir + KEY + '_boot.png';
  out[bootFile] = Buffer.from(B.png(strip, null, 1, strip.rgba, true));
  for (const v of ['a', 'b']) gfx.push('\tframeAnimatedSpriteType = {', '\t\tname = "GFX_' + prefix + '_' + KEY + '_boot' + v + '"', '\t\ttexturefile = "' + bootFile + '"',
    '\t\tnoOfFrames = ' + frames, '\t\tanimation_rate_fps = ' + (1000 / BOOT_MS).toFixed(6), '\t\tlooping = no', '\t\tplay_on_show = yes', '\t\tpause_on_loop = 0.0',
    '\t\ttransparencecheck = yes', '\t\tlegacy_lazy_load = no', '\t}');
  gfx.push('}', 'bitmapfonts = {');
  for (const f of Object.values(fonts)) {
    out['gfx/fonts/' + f.texture + '.fnt'] = Buffer.from(f.fnt.toString('ascii').replace(/\r?\n/g, '\r\n'), 'ascii');
    out['gfx/fonts/' + f.texture + '.dds'] = f.dds;
    // White glyphs drawn in black ink on the 1-bit screen (the colour line proved on the
    // Workbench 2.x screen, 2026-12-17).
    gfx.push('\tbitmapfont = {', '\t\tname = "' + f.name + '"', '\t\tpath = "gfx/fonts/' + f.texture + '"', '\t\tcolor = 0xff000000', '\t}');
  }
  gfx.push('}');
  out['interface/' + prefix + '_' + KEY + '.gfx'] = '# Generated by _tools/curtaintalk (src/mac1987.js). Do not edit.\r\n' + gfx.join('\r\n') + '\r\n';
  return out;
}

// An offline preview: the window with an article's page set in the faces, as a PNG.
function preview(fonts, {title = '', lines = [], links = [], page = ''} = {}, prefix = 'cwic_ref') {
  const m = profile(fonts, prefix), pics = pictures(fonts), c = canvas(...SIZE);
  c.paste(pics.case, 0, 0);
  const centre = (box, s, face) => c.text(box.x + Math.floor((box.w - c.measure(s, face)) / 2), box.y, s, face);
  centre(m.title, title, fonts.system.face);
  lines.forEach((l, i) => c.text(m.text.x, m.text.y + i * m.text.lineHeight, l, fonts.sans.face));
  links.forEach((l, k) => {
    const y = m.links.y + k * m.links.dy;
    c.paste(pics.link, m.links.x, y);
    c.text(m.links.x + Math.floor((148 - c.measure(l, fonts.sans.face)) / 2), y + 2, l, fonts.sans.face);
  });
  for (const b of ['index', 'prev', 'next']) c.paste(pics[b], m.buttons[b].x, m.buttons[b].y);
  c.paste(pics.quit, m.buttons.close.x, m.buttons.close.y);
  centre(m.page, page, fonts.system.face);
  return Buffer.from(B.png(c, null, 1, c.rgba));
}

module.exports = {KEY, SIZE, SCREEN, FONTS, BOOT, BOOT_MS, faces, canvas, profile, pictures, bootFrames, bootStrip, files, preview};
