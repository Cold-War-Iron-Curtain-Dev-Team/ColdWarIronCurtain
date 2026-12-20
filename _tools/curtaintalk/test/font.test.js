'use strict';
const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const F=require('../src/font');

const mod='../../Cold War Iron Curtain/gfx/fonts/';
const topaz=()=>F.build({
  bdf:fs.readFileSync('../stock_market/data/fonts/topaz-unicode/regular-glyphs.bdf','ascii'),
  face:'Topaz Unicode KS13',file:'cwic_topaz_16',cell:[8,16],ascent:14});

test('reproduces the Topaz font the game already proved, byte for byte',()=>{
  const built=topaz();
  // Git checks text files out with CRLF (eol=crlf), so compare the .fnt lines, not its line ends.
  const lines=b=>b.toString('ascii').replace(/\r\n/g,'\n');
  assert.equal(lines(built.fnt),lines(fs.readFileSync(mod+'cwic_topaz_16.fnt')));
  assert.ok(built.dds.equals(fs.readFileSync(mod+'cwic_topaz_16.dds')),'.dds differs');
});

test('measures a line in the built font and refuses a missing glyph',()=>{
  const {fnt}=topaz();
  assert.equal(F.measure(fnt,'Berlin 1961'),11*8);
  assert.throws(()=>F.measure(fnt,'\u4e2d'),/no glyph/);
});

test('parseFnt extracts metadata and speeds repeated measurements',()=>{
  const {fnt}=topaz();
  const parsed=F.parseFnt(fnt);
  assert.equal(parsed.face,'Topaz Unicode KS13');
  assert.equal(parsed.size,16);
  assert.equal(parsed.lineHeight,16);
  assert.equal(parsed.base,14);
  assert.equal(parsed.file,'cwic_topaz_16.dds');
  assert.equal(F.parseFnt(parsed),parsed);
  assert.equal(F.measure(parsed,'NATO 1949'),9*8);
  assert.throws(()=>F.measure(parsed,'\u4e2d'),/no glyph/);
});

test('a proportional font takes each advance from DWIDTH',()=>{
  const bdf=['STARTFONT 2.1','FONT_ASCENT 9','FONT_DESCENT 3','CHARS 2',
    'STARTCHAR i','ENCODING 105','DWIDTH 3 0','BBX 1 7 1 0','BITMAP','80','00','80','80','80','80','80','ENDCHAR',
    'STARTCHAR m','ENCODING 109','DWIDTH 8 0','BBX 7 5 0 0','BITMAP','EC','92','92','92','92','ENDCHAR','ENDFONT'].join('\n');
  const {fnt,codes}=F.build({bdf,face:'Test',file:'t',cell:[10,12],ascent:9,atlas:64,proportional:true});
  assert.deepEqual(codes,[105,109]);
  assert.equal(F.measure(fnt,'mim'),8+3+8);
  assert.match(fnt.toString(),/char id=105\s+x=1\s+y=1\s+width=3 /);
});
