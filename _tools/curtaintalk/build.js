'use strict';
const {readFileSync,writeFileSync}=require('node:fs');
const {join}=require('node:path');
// CWIC checks out text as CRLF. Keep embedded .ct strings identical across
// platforms and preserve the template's line endings in the generated file.
const template=readFileSync(join(__dirname,'studio/index.html'),'utf8');
const eol=template.includes('\r\n')?'\r\n':'\n';
const normalize=text=>text.replace(/\r\n?/g,'\n');
const read=file=>normalize(readFileSync(join(__dirname,file),'utf8'));
const engines=['program','language','raster','runtime','targets','editing','binary','export','publication','reference','reference_reader'].map(n=>read('src/'+n+'.js')).concat([read('studio/player.js')]).join('\n');
const demos=Object.fromEntries([
  ...['encyclopedia','market','museum','effects','desk','blank','computer_museum','calculator','hello','counter','choice','functions','blink','background'].map(n=>[n,read('examples/'+n+'.ct')]),
  ['reference',read('examples/reference.ctp')],
  ['computer_room',read('examples/room/computer_room.ct')],
]);
const RefReader=require('./src/reference_reader');
const playerCss=read('studio/player.css').replace(/^body\{[^}]*\}\s*/m,'');
const bundledStyle=read('studio/style.css')+'\n'+playerCss+'\n'+RefReader.css();
const safeStr=s=>JSON.stringify(s).replace(/</g,'\\u003c');
const offlineSrc='const OFFLINE_CORE={ref:'+safeStr(read('src/reference.js'))+',refReader:'+safeStr(read('src/reference_reader.js'))+',pub:'+safeStr(read('src/publication.js'))+',player:'+safeStr(read('studio/player.js'))+',playerCss:'+safeStr(playerCss)+'};';
const parts={STYLE:bundledStyle,ENGINE:engines,EXAMPLES:'const demos='+JSON.stringify(demos).replace(/</g,'\\u003c')+';\n'+offlineSrc,APP:read('studio/app.js')};
const html=normalize(template).replace(/\/\*([A-Z]+)\*\//g,(_,name)=>parts[name]);
writeFileSync(join(__dirname,'HyperCurtain.html'),html.replace(/\n/g,eol));
// Publish the same stack as a standalone reader, without authoring controls.
const player=['program','language','raster','runtime'].map(n=>read('src/'+n+'.js')).join('\n');
const reader=read('studio/reader.html').replace('/*CORE*/',()=>player)
  .replace('/*STACK*/',()=> 'const encyclopedia='+JSON.stringify(demos.encyclopedia).replace(/</g,'\\u003c')+';');
writeFileSync(join(__dirname,'CWIC-Reference.html'),reader.replace(/\n/g,eol));

// File-protocol reader, including the atlas hit maps and original startup stack.
require('./factbook/bundle')();
require('./platform/build');
