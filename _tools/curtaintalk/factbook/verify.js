'use strict';
// Publication receipts cover generated binary resources and the sources needed to rebuild them.
const fs=require('node:fs'),path=require('node:path'),{createHash}=require('node:crypto');
const {compile}=require('./compile'),pub=require('./publication');
const mod=path.resolve(__dirname,'../../../Cold War Iron Curtain'),receipt=path.join(__dirname,'manifest.json');
function checksum(file){
  const ext=path.extname(file);
  const bytes=/^\.(txt|md|gui|gfx|asset|yml|py|js|ct|json)$/.test(ext)?
    fs.readFileSync(file,'utf8').replace(/\r\n/g,'\n'):fs.readFileSync(file);
  return createHash('sha256').update(bytes).digest('hex');
}
function files(){
 const resources=['interface/CWIC_Factbook.gui','interface/CWIC_Factbook.gfx','common/scripted_effects/CWIC_Factbook.txt','common/scripted_guis/zz_CWIC_Factbook.txt','common/scripted_localisation/CWIC_Factbook.txt','sound/cwic_factbook.asset','localisation/english/CWIC_Factbook_l_english.yml'];
 for(const folder of ['gfx/interface/cwic_factbook','sound/cwic_factbook']){
   for(const f of fs.readdirSync(path.join(mod,folder),{recursive:true,withFileTypes:true})){
     if(f.isFile())resources.push(path.relative(mod,path.join(f.parentPath||f.path,f.name)).replaceAll('\\','/'));
   }
 }
 return resources.sort();
}
function check(update=false){
 const p=compile(),report=pub.validate(p),layout=JSON.parse(fs.readFileSync(path.join(__dirname,'layout.json')));
 if(report.unreferenced.length)throw Error('Missing incoming references');
 for(const a of p.articles)if(!layout[a.id])throw Error('Missing native article '+a.id);
 for(const [id,row] of Object.entries(layout))for(const [,spots] of Object.entries(row)){
   for(const [x,y,to] of spots)if(!to.startsWith('!')&&!to.startsWith('live.')&&!layout[to.replace(/^\+/,'')])throw Error('Dangling link in '+id+' at '+x+','+y);
 }
 require('./bundle')(true);
 const gui=fs.readFileSync(path.join(mod,'interface/CWIC_Factbook.gui'),'utf8');
 for(const block of gui.split('containerWindowType = {').slice(1)){
   const names=new Set();
   for(const [,name] of block.matchAll(/\bname\s*=\s*"([^"]+)"/g)){
     if(names.has(name))throw Error('Repeated native widget name '+name);
     names.add(name);
   }
 }
 const entries=files(),manifest={};
 for(const file of entries)manifest[file]=checksum(path.join(mod,file));
 for(const file of ['world.ct','films.json','media.json','records.json','layout.json','render.py','native.py','pages.py','art.py','win95.py','packard_bell.py','compile.js','atlas.py','extract.py','media.py','publication.js','startup.ct',...fs.readdirSync(path.join(__dirname,'assets'),{recursive:true}).filter(f=>fs.statSync(path.join(__dirname,'assets',f)).isFile()).map(f=>'assets/'+f)]){
   manifest['source/'+file.replaceAll('\\','/')]=checksum(path.join(__dirname,file));
 }
 if(update)fs.writeFileSync(receipt,JSON.stringify(manifest,null,2)+'\n');
 const expected=JSON.parse(fs.readFileSync(receipt,'utf8'));
 const wrong=[...new Set([...Object.keys(expected),...Object.keys(manifest)])].filter(f=>expected[f]!==manifest[f]);
 if(wrong.length)throw Error('Rebuild the Factbook. Changed or missing: '+wrong.slice(0,12).join(', '));
 console.log('World Factbook: '+p.articles.length+' entries, '+Object.keys(layout).length+' pages, '+entries.length+' native files verified.');
}
module.exports={check,files};
if(require.main===module)check(process.argv.includes('--update'));
