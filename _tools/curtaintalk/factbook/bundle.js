'use strict';
const fs=require('node:fs'),path=require('node:path');
const read=name=>fs.readFileSync(path.join(__dirname,name),'utf8').replace(/\r\n/g,'\n');
function build(check=false){
 const p=require('./compile').compile(),layers={};
 for(const date of Object.keys(p.atlas)){
   layers[date]='data:image/png;base64,'+fs.readFileSync(path.join(__dirname,'assets/atlas',date+'.png')).toString('base64');
 }
 const files={'resources.js':'const Disc='+JSON.stringify({layers,stack:read('../examples/encyclopedia.ct'),source:read('world.ct')})+';\n','catalogue.js':'window.FACTBOOK='+JSON.stringify(p)+';\n'};
 for(const [name,text] of Object.entries(files)){
   if(check){if(read(name)!==text)throw Error('Rebuild '+name+' with node build.js')}
   else fs.writeFileSync(path.join(__dirname,name),text);
 }
}
module.exports=build;
if(require.main===module)build(process.argv.includes('--check'));
