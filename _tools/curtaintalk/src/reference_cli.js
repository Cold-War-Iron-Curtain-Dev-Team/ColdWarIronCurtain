'use strict';
const fs = require('node:fs');
const path = require('node:path');
const R = require('./reference');
const RR = require('./reference_reader');
const RC = require('./reference_cwic');
const F = require('./font');
const B = require('./binary');

function createIncludeLoader(inputPath) {
  const root = fs.realpathSync(path.dirname(path.resolve(inputPath)));
  const includes = {};
  const read = rel => {
    if (!/^[\w./-]+\.ctp$/.test(rel) || rel.includes('..')) {
      throw new Error('Include path must stay inside the project folder: ' + rel);
    }
    const candidate = fs.realpathSync(path.resolve(root, rel));
    const check = path.relative(root, candidate);
    if (check.startsWith('..') || path.isAbsolute(check) || !fs.statSync(candidate).isFile()) {
      throw new Error('Included file escapes project folder: ' + rel);
    }
    const content = fs.readFileSync(candidate, 'utf8');
    includes[rel] = content;
    return content;
  };
  return {root, includes, read};
}

function loadMachines(machinesPath) {
  const abs = path.resolve(machinesPath);
  const base = path.dirname(abs);
  const raw = JSON.parse(fs.readFileSync(abs, 'utf8'));
  const machines = {};
  for (const [key, cfg] of Object.entries(raw)) {
    const m = {...cfg, key: cfg.key || key, font: {...cfg.font}};
    if (m.font.bdf) {
      const bdfText = fs.readFileSync(path.resolve(base, m.font.bdf), 'utf8');
      const built = F.build({
        bdf: bdfText,
        face: m.font.face || m.font.name,
        file: m.font.file || m.font.name,
        cell: m.font.cell,
        ascent: m.font.ascent,
        atlas: m.font.atlas || 256,
        proportional: !!m.font.proportional,
      });
      m.font.fnt = built.fnt;
      m.font.dds = built.dds;
    } else if (typeof m.font.fnt === 'string' && !m.font.fnt.includes('\n')) {
      const fntPath = path.resolve(base, m.font.fnt);
      m.font.fnt = fs.readFileSync(fntPath);
      const ddsPath = m.font.dds ? path.resolve(base, m.font.dds) : fntPath.replace(/\.fnt$/i, '.dds');
      if (fs.existsSync(ddsPath)) m.font.dds = fs.readFileSync(ddsPath);
    }
    machines[key] = m;
  }
  return machines;
}

function serializePub(pub) {
  return {
    ...pub,
    retired: [...pub.retired].sort((a, b) => a - b),
  };
}

function parseFlag(flags, name) {
  const i = flags.indexOf(name);
  if (i < 0) return null;
  if (i + 1 >= flags.length) throw new Error('Missing value after ' + name);
  return flags[i + 1];
}

function run(raw, command, input, flags) {
  const {root, includes, read} = createIncludeLoader(input);
  const pub = R.compile(raw, {file: path.basename(input), read});
  const revCount = pub.articles.reduce((n, a) => n + a.revisions.length, 0);

  if (command === 'check') {
    const target = parseFlag(flags, '--target') || 'offline';
    const machinesFile = parseFlag(flags, '--machines');
    if (!['offline', 'cwic'].includes(target)) throw new Error('Invalid --target for .ctp: choose offline or cwic.');
    console.log(pub.name + ' · ' + pub.articles.length + ' articles · ' + revCount + ' revisions · ' + pub.editions.length + ' editions · ' + Object.keys(pub.sources).length + ' sources');
    if (pub.unusedSources.length) console.warn('Unused sources: ' + pub.unusedSources.join(', '));
    if (target === 'cwic') {
      if (!machinesFile) throw new Error('Use --machines path.json to check a .ctp publication for CWIC.');
      const {report} = RC.build(pub, {machines: loadMachines(machinesFile)});
      console.log('cwic · ' + report.pages + ' total pages · ' + report.tours.length + ' tours · ' + report.media.length + ' media slots');
    }
    return;
  }

  if (command === 'run') {
    let date = null, bloc = 'west', json = false;
    const actions = [];
    for (let i = 0; i < flags.length; i++) {
      const f = flags[i];
      if (f === '--date' && i + 1 < flags.length) date = flags[++i];
      else if (f === '--bloc' && i + 1 < flags.length) bloc = flags[++i];
      else if (f === '--click' && i + 1 < flags.length) actions.push(flags[++i]);
      else if (f === '--json') json = true;
      else throw new Error('Unknown run flag: ' + f);
    }
    const vm = RR_session(pub, {date, bloc});
    const trace = [];
    for (const act of actions) {
      const [op, ...rest] = act.split(':');
      const arg = rest.join(':');
      if (op === 'open') {
        if (!vm.open(arg)) throw new Error('Cannot open article ' + arg + ' on ' + vm.dateText);
      } else if (op === 'link') {
        const v = vm.view();
        const target = v.links[Number(arg)];
        if (!target || !vm.open(target.id)) throw new Error('Unavailable link slot ' + arg);
      } else if (op === 'next') vm.setPage(vm.page + 1);
      else if (op === 'prev') vm.setPage(Math.max(0, vm.page - 1));
      else if (op === 'back') vm.back();
      else if (op === 'forward') vm.forward();
      else if (op === 'index') vm.goIndex();
      else if (op === 'tour') { if (!vm.startTour(arg)) throw new Error('Cannot start tour ' + arg); }
      else if (op === 'tour-next') vm.stepTour(1);
      else if (op === 'tour-prev') vm.stepTour(-1);
      else if (op === 'bookmark') vm.toggleBookmark();
      else if (op === 'date') vm.setDate(arg, vm.bloc);
      else if (op === 'bloc') vm.setDate(vm.dateText, arg);
      else throw new Error('Unknown .ctp run action: ' + act);
      const snap = vm.view();
      trace.push({action: act, date: snap.dateText, bloc: snap.bloc, edition: snap.edition?.key || null, article: snap.current?.article.name || null, revision: snap.current ? R.dateText(snap.current.revision.from) : null});
    }
    const view = vm.view();
    const out = {
      publication: pub.name,
      date: view.dateText,
      bloc: view.bloc,
      edition: view.edition?.key || null,
      machine: view.edition?.machine || null,
      article: view.current?.article.name || null,
      articleId: view.current?.article.id || null,
      revision: view.current ? R.dateText(view.current.revision.from) : null,
      links: view.links.map(a => a.name),
      citations: view.citations.map(s => s.key),
      bookmarks: view.bookmarks,
      articles: view.articles.map(x => x.article.name),
      trace,
    };
    if (!json) console.log(pub.name + ' · ' + out.date + ' (' + out.bloc + ') · ' + (out.edition || 'no edition') + ' · ' + (out.article || 'index'));
    console.log(JSON.stringify(out, null, json ? 0 : 2));
    return;
  }

  if (command === 'json') {
    const [output] = flags;
    if (!output || flags.length !== 1) throw new Error('Usage: node cli.js json input.ctp output.json');
    if (path.resolve(input) === path.resolve(output)) throw new Error('Use a separate output path.');
    fs.writeFileSync(output, JSON.stringify(serializePub(pub), null, 2) + '\n', {flag: 'wx'});
    console.log('Wrote ' + output);
    return;
  }

  if (command === 'publish') {
    const output = flags[0];
    const target = parseFlag(flags, '--target');
    if (!output || !['offline', 'cwic'].includes(target)) {
      throw new Error('Usage: node cli.js publish input.ctp output --target offline|cwic [--machines path.json] [--prefix name] [--bloc-trigger trig] [--include-fonts]');
    }
    if (path.resolve(input) === path.resolve(output)) throw new Error('Use a separate output path.');
    if (target === 'offline') {
      const html = RR.offlineHtml(raw, {file: path.basename(input), files: includes});
      fs.writeFileSync(output, html, {flag: 'wx'});
      console.log('Published ' + output + ' (' + Buffer.byteLength(html) + ' bytes)');
      return;
    }
    const machinesFile = parseFlag(flags, '--machines');
    if (!machinesFile) throw new Error('CWIC export requires --machines path.json');
    const prefix = parseFlag(flags, '--prefix') || 'cwic_ref';
    const blocTrigger = parseFlag(flags, '--bloc-trigger');
    const includeFonts = flags.includes('--include-fonts');
    const withMedia = flags.includes('--media');
    const {files, report} = RC.build(pub, {
      machines: loadMachines(machinesFile),
      prefix,
      blocTrigger,
      includeFonts,
      mediaBase: withMedia ? root : null,
    });
    const bundle = {
      ...files,
      'publication.json': JSON.stringify(report, null, 2) + '\n',
      [path.basename(input)]: raw,
    };
    const zipBytes = B.zip(bundle);
    fs.writeFileSync(output, zipBytes, {flag: 'wx'});
    console.log('Published ' + output + ' (' + zipBytes.length + ' bytes, ' + report.pages + ' pages)');
    return;
  }

  throw new Error('Unsupported command for .ctp publication: ' + command + '. Use check, run, json, or publish.');
}

function RR_session(pub, opts) {
  return R.session(pub, opts);
}

function fontCli(args) {
  const [bdfPath, outDir, ...flags] = args;
  const usage = () => {
    throw new Error('Usage: node cli.js font input.bdf outDir --face "Name" --file name --cell WxH --ascent A [--atlas 256] [--proportional] [--force]');
  };
  if (!bdfPath || !outDir) usage();
  const face = parseFlag(flags, '--face');
  const file = parseFlag(flags, '--file');
  const cellStr = parseFlag(flags, '--cell');
  const ascentStr = parseFlag(flags, '--ascent');
  const atlasStr = parseFlag(flags, '--atlas');
  if (!face || !file || !cellStr || ascentStr === null) usage();
  const cellMatch = /^(\d+)x(\d+)$/i.exec(cellStr);
  if (!cellMatch) throw new Error('Expected --cell as WxH, e.g. 8x16.');
  const cell = [Number(cellMatch[1]), Number(cellMatch[2])];
  const ascent = Number(ascentStr);
  const atlas = atlasStr ? Number(atlasStr) : 256;
  const proportional = flags.includes('--proportional');
  const force = flags.includes('--force');

  const bdf = fs.readFileSync(bdfPath, 'utf8');
  const built = F.build({bdf, face, file, cell, ascent, atlas, proportional});
  fs.mkdirSync(outDir, {recursive: true});
  const fntOut = path.join(outDir, file + '.fnt');
  const ddsOut = path.join(outDir, file + '.dds');
  const writeOpts = force ? {} : {flag: 'wx'};
  fs.writeFileSync(fntOut, built.fnt, writeOpts);
  fs.writeFileSync(ddsOut, built.dds, writeOpts);
  console.log('Built font ' + file + ' (' + built.codes.length + ' glyphs, ' + atlas + 'x' + atlas + ') -> ' + fntOut + ', ' + ddsOut);
}

module.exports = {run, fontCli, createIncludeLoader, loadMachines, serializePub};
