'use strict';
const {readFileSync,writeFileSync}=require('node:fs');
const {join}=require('node:path');
// CWIC checks out text as CRLF. Keep embedded .ct strings identical across
// platforms and preserve the template's line endings in the generated file.
const template=readFileSync(join(__dirname,'studio/index.html'),'utf8');
const eol=template.includes('\r\n')?'\r\n':'\n';
const normalize=text=>text.replace(/\r\n?/g,'\n');
const read=file=>normalize(readFileSync(join(__dirname,file),'utf8'));
const engines=['language','raster','binary','export'].map(n=>read('src/'+n+'.js')).join('\n');
const demos=Object.fromEntries(['market','museum','effects','desk','blank'].map(n=>[n,read('examples/'+n+'.ct')]));
const parts={STYLE:read('studio/style.css'),ENGINE:engines,EXAMPLES:'const demos='+JSON.stringify(demos).replace(/</g,'\\u003c')+';',APP:read('studio/app.js')};
const html=normalize(template).replace(/\/\*([A-Z]+)\*\//g,(_,name)=>parts[name]);
writeFileSync(join(__dirname,'HyperCurtain.html'),html.replace(/\n/g,eol));
