'use strict';
const {readFileSync,writeFileSync}=require('node:fs');
const {join}=require('node:path');

const output='HyperCurtain-Card-Study.html';
const read=file=>readFileSync(join(__dirname,file),'utf8');
const normalize=text=>text.replace(/\r\n?/g,'\n');
const source=file=>normalize(read(file));

// Match the main editor's build. Normalize input before embedding the stack
// so that a CRLF checkout still produces the same JavaScript string.
function buildStudy(template=read('ui.html')) {
  const parts={
    CORE:['program','language','raster','binary','export'].map(id=>source('../src/'+id+'.js')).join('\n'),
    MODEL:source('editing.js'),
    SEED:'const example='+JSON.stringify(source('computer_room.ct')).replace(/</g,'\\u003c')+';',
    RUNTIME:source('runtime.js')
  };
  return normalize(template).replace(/\/\*([A-Z]+)\*\//g,(_,name)=>{
    if(!Object.hasOwn(parts,name)) throw Error('Unknown study placeholder '+name);
    return parts[name];
  });
}

if(require.main===module) {
  const template=read('ui.html');
  const html=buildStudy(template);
  if(process.argv.includes('--check')) {
    if(html!==source(output)) {
      console.error(output+' is out of date. Run node study/build.js from _tools/curtaintalk.');
      process.exitCode=1;
    }
  } else {
    const eol=template.includes('\r\n')?'\r\n':'\n';
    writeFileSync(join(__dirname,output),html.replace(/\n/g,eol));
  }
}
module.exports={buildStudy};
