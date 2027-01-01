'use strict';
const fs=require('node:fs'),path=require('node:path'),A=require('./language');
const root=path.join(__dirname,'apps');
const projects={};
for(const name of fs.readdirSync(root).filter(n=>n.endsWith('.ct')).sort()){
  const text=fs.readFileSync(path.join(root,name),'utf8').replace(/\r\n/g,'\n');
  const d=A.compile(text);
  if(d.id+'.ct'!==name)throw Error('Incorrect project ID '+name);
  projects[d.id]=text;
}
for(const text of Object.values(projects))for(const name of A.compile(text).imports)
  if(!projects[name]||A.compile(projects[name]).kind!=='MODULE')throw Error('Unknown module '+name);
const layers={};
for(const year of Object.keys(require('../factbook/assets/atlas/boundaries.json'))){
  layers[year]='data:image/png;base64,'+fs.readFileSync(path.join(__dirname,'../factbook/assets/atlas',year+'.png')).toString('base64');
}
fs.writeFileSync(path.join(__dirname,'projects.js'),'const projects='+JSON.stringify(projects,null,2)+';\nconst layers='+JSON.stringify(layers)+';\n');
