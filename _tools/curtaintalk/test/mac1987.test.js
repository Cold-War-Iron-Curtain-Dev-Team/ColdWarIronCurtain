'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const M = require('../src/mac1987');
const X = require('../src/reference_cwic');
const P = require('../src/reference');

const fonts = M.faces();
const pub = P.compile([
  'PUBLICATION library',
  'EDITION mac FROM 1987-08-11 UNTIL 1991-05-12 ON mac1987',
  'SOURCE a "A source" | https://example.org/a',
  'ARTICLE 17 history.nato "North Atlantic Treaty"',
  '  REVISION 1987-08-11',
  '    TEXT Twelve governments signed the treaty in Washington. See [[history.korea|Korea]]. ^a',
  'END ARTICLE',
  'ARTICLE 3 history.korea "War in Korea"',
  '  REVISION 1987-08-11',
  '    TEXT Forces crossed the 38th parallel. ^a',
  'END ARTICLE',
].join('\n'));

test('the reader exports through the reference exporter in its own faces', () => {
  const {files} = X.build(pub, {machines: {mac1987: M.profile(fonts)}});
  const gui = files['interface/cwic_ref.gui'];
  assert.match(gui, /name = "text"[\s\S]*?font = "cwic_mac_sans_12"/);
  assert.match(gui, /name = "title"[\s\S]*?font = "cwic_mac_system_12"[\s\S]*?format = centre/);
  assert.match(gui, /name = "link0"[\s\S]*?buttonFont = "cwic_mac_sans_12"/);
  // A 1-bit screen: no colour codes in the article text.
  assert.doesNotMatch(files['localisation/english/cwic_ref_l_english.yml'], /\u00a7/);
});

test('every control lies on the screen and the text column inside its field', () => {
  const m = M.profile(fonts), s = M.SCREEN, on = (x, y, w, h) => x >= s.x && y >= s.y && x + w <= s.x + s.w && y + h <= s.y + s.h;
  assert.ok(on(m.text.x, m.text.y, m.text.w, m.text.lines * m.text.lineHeight));
  // The field frame is (14, 62, 330, 232) on the screen.
  assert.ok(m.text.x - s.x > 14 && m.text.x - s.x + m.text.w < 14 + 330 - 1);
  assert.ok(m.text.y - s.y + m.text.lines * m.text.lineHeight < 62 + 232 - 1);
  for (let k = 0; k < m.links.slots; k++) assert.ok(on(m.links.x, m.links.y + k * m.links.dy, m.links.w, 22), 'link ' + k);
  const pics = M.pictures(fonts);
  for (const [b, at] of Object.entries(m.buttons)) {
    const pic = pics[b === 'close' ? 'quit' : b];
    assert.ok(on(at.x, at.y, pic.width, pic.height), b);
  }
  // The bottom bar keeps clear of the text field.
  assert.ok(m.buttons.index.y > m.text.y + m.text.lines * m.text.lineHeight);
});

test('the mod files hold every sprite and both fonts', () => {
  const out = M.files(fonts);
  const gfx = out['interface/cwic_ref_mac1987.gfx'];
  for (const n of ['case', 'link', 'row', 'index', 'quit', 'prev', 'next']) {
    assert.match(gfx, new RegExp('name = "GFX_cwic_ref_mac1987_' + n + '"'));
    const dds = out['gfx/interface/cwic_ref/mac1987_' + n + '.dds'];
    assert.equal(dds.subarray(0, 4).toString('ascii'), 'DDS ');
  }
  assert.equal(out['gfx/interface/cwic_ref/mac1987_case.dds'].readUInt32LE(12), 560);
  assert.equal(out['gfx/interface/cwic_ref/mac1987_case.dds'].readUInt32LE(16), 620);
  for (const f of ['cwic_mac_sans_12', 'cwic_mac_system_12']) {
    assert.match(gfx, new RegExp('name = "' + f + '"[\\s\\S]*?color = 0xff000000'));
    assert.match(out['gfx/fonts/' + f + '.fnt'].toString('ascii'), /^info face=[^\n]*\r\n/);
  }
  assert.doesNotMatch(gfx, /[^\r]\n/);
});

test('the preview is a PNG of the window', () => {
  const png = M.preview(fonts, {title: 'North Atlantic Treaty', lines: ['Twelve governments'], links: ['War in Korea'], page: '1 of 1'});
  assert.equal(png.subarray(1, 4).toString('ascii'), 'PNG');
  assert.equal(png.readUInt32BE(16), 620);
});

test('the start-up strip fits the texture limit, opens with an iris and ends in a hole', () => {
  const frames = M.bootFrames(fonts), {strip} = M.bootStrip(fonts);
  assert.ok(strip.width <= 16384);
  assert.equal(frames.length, M.BOOT.reduce((n, [, c]) => n + c, 0));
  assert.equal(frames.at(-1), null);
  const alpha = (f, x, y) => f.rgba[(y * f.width + x) * 4 + 3];
  const iris = frames.slice(-6, -1);
  // Each iris frame is clear at the centre and opaque at the corner, and the hole grows.
  for (const f of iris) { assert.equal(alpha(f, 256, 171), 0); assert.equal(alpha(f, 0, 0), 255); }
  assert.ok(alpha(iris[0], 100, 171) === 255 && alpha(iris.at(-1), 100, 171) === 0);
  // Every frame before the iris is opaque, so the cover holds clicks until the card opens.
  for (const f of frames.slice(0, -6)) for (let i = 3; i < f.rgba.length; i += 4 * 997) assert.equal(f.rgba[i], 255);
});

test('the start-up is exported as a cover restarted by image swap, with the kept chime', () => {
  const {files} = X.build(pub, {machines: {mac1987: M.profile(fonts)}});
  const gui = files['interface/cwic_ref.gui'], sg = files['common/scripted_guis/cwic_ref.txt'];
  // Declared last in the window, so it draws over every other element.
  assert.match(gui, /name = "close"[\s\S]*?iconType = \{\r\n\t\t\tname = "boot"[\s\S]*?spriteType = "GFX_cwic_ref_mac1987_boota"\r\n\t\t\}\r\n\t\}/);
  assert.match(sg, /boot_visible = \{ has_country_flag = cwic_ref_boot_mac \}/);
  assert.match(sg, /properties = \{ boot = \{ image = "\[cwic_ref_mac_boot_img\]" \} \}/);
  assert.match(files['common/scripted_localisation/cwic_ref.txt'], /name = cwic_ref_mac_boot_img\r\n\ttext = \{ trigger = \{ check_variable = \{ cwic_ref_boot_turn = 1 \} \} localization_key = GFX_cwic_ref_mac1987_bootb \}/);
  const fx = files['common/scripted_effects/cwic_ref.txt'];
  assert.match(fx, /cwic_ref_open = \{[\s\S]*?NOT = \{ has_country_flag = cwic_ref_seen_mac \}[\s\S]*?scoped_sound_effect = cwic_macintosh_startup[\s\S]*?\r\n\}/);
  assert.match(fx, /cwic_ref_toggle = \{/);
  assert.match(files['common/scripted_triggers/cwic_ref.txt'], /cwic_ref_in_service = \{\r\n\tOR = \{ AND = \{ NOT = \{ date < 1987\.8\.11 \} date < 1991\.5\.13 \} \}/);
  assert.match(files['common/on_actions/cwic_ref.txt'], /check_variable = \{ cwic_ref_boot_age > 3 \} \} clr_country_flag = cwic_ref_boot_mac/);
  const gfx = M.files(fonts)['interface/cwic_ref_mac1987.gfx'];
  for (const v of ['a', 'b']) assert.match(gfx, new RegExp('name = "GFX_cwic_ref_mac1987_boot' + v + '"[\\s\\S]*?noOfFrames = ' + M.bootFrames(fonts).length + '[\\s\\S]*?looping = no[\\s\\S]*?transparencecheck = yes'));
});
