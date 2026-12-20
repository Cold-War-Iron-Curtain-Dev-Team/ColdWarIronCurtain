'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const {execFileSync} = require('node:child_process');

function withTemp(fn) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'ct-ref-cli-'));
  try { fn(dir); }
  finally { fs.rmSync(dir, {recursive: true, force: true}); }
}

const cli = args => execFileSync(process.execPath, ['cli.js', ...args], {encoding: 'utf8'});

test('cli checks and replays examples/reference.ctp with date, bloc, links and back', () => {
  const checked = cli(['check', 'examples/reference.ctp']);
  assert.match(checked, /cold_war_reference · 5 articles/);

  const raw = cli([
    'run', 'examples/reference.ctp',
    '--date', '1951-06-01', '--bloc', 'west',
    '--click', 'open:history.nato',
    '--click', 'link:0',
    '--click', 'back',
    '--json',
  ]);
  const out = JSON.parse(raw);
  assert.equal(out.edition, 'print1949');
  assert.equal(out.article, 'history.nato');
  assert.equal(out.revision, '1951-01-01');
  assert.deepEqual(out.trace.map(t => t.article), ['history.nato', 'history.korea', 'history.nato']);
});

test('cli exports json, offline HTML reader, cwic ZIP, and BDF font files', () => {
  withTemp(dir => {
    const jsonOut = path.join(dir, 'ref.json');
    cli(['json', 'examples/reference.ctp', jsonOut]);
    const data = JSON.parse(fs.readFileSync(jsonOut, 'utf8'));
    assert.equal(data.name, 'cold_war_reference');
    assert.deepEqual(data.retired, [5]);

    const htmlOut = path.join(dir, 'ref.html');
    cli(['publish', 'examples/reference.ctp', htmlOut, '--target', 'offline']);
    const html = fs.readFileSync(htmlOut, 'utf8');
    assert.match(html, /<!doctype html>/i);
    assert.doesNotMatch(html, /<script\s+src=/i);
    assert.match(html, /ReferenceReader\.mount/);

    const bdfRel = path.relative(dir, path.resolve('../stock_market/data/fonts/topaz-unicode/regular-glyphs.bdf'));
    const machineCfg = {
      key: 'shared',
      font: {name: 'cwic_topaz_16', bdf: bdfRel, face: 'Topaz', file: 'cwic_topaz_16', cell: [8, 16], ascent: 14},
      link: 'A',
      size: [600, 420],
      background: 'ref_bg',
      text: {x: 16, y: 48, w: 8 * 44 + 1, lines: 16, lineHeight: 16},
      title: {x: 16, y: 12, w: 400},
      section: {x: 16, y: 28, w: 200},
      sources: {x: 16, y: 340, w: 8 * 60 + 1, lines: 2},
      page: {x: 16, y: 380, w: 160},
      links: {x: 400, y: 48, dy: 24, slots: 6, sprite: 'ref_link'},
      index: {x: 16, y: 48, dy: 22, rows: 10, sprite: 'ref_row'},
      buttons: {
        prev: {x: 200, y: 380, sprite: 'ref_prev'},
        next: {x: 260, y: 380, sprite: 'ref_next'},
        index: {x: 320, y: 380, sprite: 'ref_index'},
        back: {x: 140, y: 380, sprite: 'ref_back'},
        tour_prev: {x: 400, y: 380, sprite: 'ref_tp'},
        tour_next: {x: 460, y: 380, sprite: 'ref_tn'},
        close: {x: 560, y: 8, sprite: 'ref_close'},
      },
    };
    const machinesPath = path.join(dir, 'machines.json');
    fs.writeFileSync(machinesPath, JSON.stringify({
      bound_set: machineCfg,
      retrieval_terminal: machineCfg,
      mac_desktop: machineCfg,
      bse_print: machineCfg,
      bse_volume: machineCfg,
    }));
    const zipOut = path.join(dir, 'ref-cwic.zip');
    const published = cli(['publish', 'examples/reference.ctp', zipOut, '--target', 'cwic', '--machines', machinesPath, '--include-fonts']);
    assert.match(published, /Published .*ref-cwic\.zip/);
    const zipBytes = fs.readFileSync(zipOut);
    assert.deepEqual([...zipBytes.subarray(0, 4)], [0x50, 0x4b, 3, 4]);
    const zipAscii = zipBytes.toString('latin1');
    for (const entry of [
      'interface/cwic_ref.gui',
      'common/scripted_guis/cwic_ref.txt',
      'common/scripted_effects/cwic_ref.txt',
      'common/scripted_localisation/cwic_ref.txt',
      'localisation/english/cwic_ref_l_english.yml',
      'gfx/fonts/cwic_topaz_16.fnt',
      'gfx/fonts/cwic_topaz_16.dds',
    ]) assert.ok(zipAscii.includes(entry), 'ZIP missing ' + entry);

    const fontDir = path.join(dir, 'fonts');
    const fontMsg = cli(['font', '../stock_market/data/fonts/topaz-unicode/regular-glyphs.bdf', fontDir, '--face', 'Topaz', '--file', 'cwic_topaz_16', '--cell', '8x16', '--ascent', '14']);
    assert.match(fontMsg, /Built font cwic_topaz_16/);
    assert.ok(fs.existsSync(path.join(fontDir, 'cwic_topaz_16.fnt')));
    assert.ok(fs.existsSync(path.join(fontDir, 'cwic_topaz_16.dds')));
  });
});
