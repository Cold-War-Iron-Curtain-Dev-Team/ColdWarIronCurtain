'use strict';
const vscode=require('vscode'),path=require('node:path'),fs=require('node:fs'),crypto=require('node:crypto');
const {Worker}=require('node:worker_threads');
const P=require('./src/publication'),L=require('./src/language'),Native=require('./src/native');
const {read}=require('./src/publisher');
const {window:win,workspace:ws,commands,Uri,Range}=vscode;
const blank='PUBLICATION untitled "New publication"\nARTICLE home "Welcome"\nTEXT first 40 90 712 110 "Your first exhibit."\nEND ARTICLE\n';
const keywords='PUBLICATION SECTION ARTICLE TEMPLATE SOURCE TOUR TEXT HEADING CAPTION BOX PLACE PHOTO AUDIO MOVIE CHAPTER BUTTON HOTSPOT VISUAL PLAY AT ON END CARD STACK GLOBAL FIELD COMMAND FUNCTION GO TO PUT INTO'.split(' ');
function html(w){
  const nonce=crypto.randomBytes(18).toString('hex');
  const js=['src/program','src/language','src/raster','src/runtime','src/publication','studio/player','studio/workbench'].map(f=>read(f+'.js')).join('\n');
  return '<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src \'none\'; img-src data:; media-src data: blob:; style-src \'unsafe-inline\'; script-src \'nonce-'+nonce+'\'"><style>'+read('studio/player.css')+read('studio/workbench.css')+'</style><body><script nonce="'+nonce+'">'+js+'</script>';
}
async function open(uri){
  if(!uri)uri=(await win.showOpenDialog({canSelectMany:false,filters:{CurtainTalk:['ct']}}))?.[0];
  if(uri)await commands.executeCommand('vscode.openWith',uri,'cwic.hypercurtain');
}
async function create(sample){
  const dir=(await win.showOpenDialog({canSelectFolders:true,canSelectFiles:false,canSelectMany:false,openLabel:'Choose project folder'}))?.[0];
  if(!dir)return;
  const folder=path.join(dir.fsPath,sample?'Computer Room':'New Publication');
  fs.mkdirSync(folder);
  const file=path.join(folder,sample?'computer_room.ct':'untitled.ct');
  if(sample)fs.cpSync(path.join(__dirname,'examples/room'),folder,{recursive:true,errorOnExist:true,force:false});
  else fs.writeFileSync(file,blank,{flag:'wx'});
  await open(Uri.file(file));
}
function activate(ctx){
  const diagnostics=vscode.languages.createDiagnosticCollection('curtaintalk');
  function check(doc){
    if(doc.languageId!=='curtaintalk')return;
    try{const text=doc.getText();(P.is(text)?P:L).compile(text);diagnostics.delete(doc.uri);}
    catch(e){diagnostics.set(doc.uri,[new vscode.Diagnostic(doc.lineAt(Math.min(doc.lineCount-1,Math.max(0,(e.line||1)-1))).range,e.message)]);}
  }
  ctx.subscriptions.push(diagnostics,ws.onDidChangeTextDocument(e=>check(e.document)),ws.onDidOpenTextDocument(check),
    ws.onDidCloseTextDocument(doc=>diagnostics.delete(doc.uri)),
    vscode.languages.registerCompletionItemProvider('curtaintalk',{provideCompletionItems(){return keywords.map(k=>new vscode.CompletionItem(k,vscode.CompletionItemKind.Keyword));}}),
    commands.registerCommand('hypercurtain.open',open),commands.registerCommand('hypercurtain.new',()=>create(false)),
    commands.registerCommand('hypercurtain.room',()=>create(true)),
    win.registerCustomEditorProvider('cwic.hypercurtain',{resolveCustomTextEditor(doc,panel){
      const w=panel.webview,base=path.dirname(doc.fileName);
      w.options={enableScripts:true,localResourceRoots:[]};
      let worker,seq=0,disposed=false;
      const tasks=new Map();
      function job(op,target,preset){
        if(!ws.isTrusted||doc.uri.scheme!=='file')throw Error('Media and export require a trusted local project.');
        if(!worker){
          worker=new Worker(path.join(__dirname,'worker.js'));
          worker.on('message',m=>{const q=tasks.get(m.seq);tasks.delete(m.seq);if(q)m.error?q.reject(Error(m.error)):q.resolve(m.data);});
          worker.on('error',e=>{for(const t of tasks.values())t.reject(e);tasks.clear();worker=null;});
        }
        return new Promise((resolve,reject)=>{tasks.set(++seq,{resolve,reject});worker.postMessage({seq,op,base,target,preset,source:doc.getText()});});
      }
      const send=(kind,data={})=>!disposed&&w.postMessage({kind,...data});
      const sync=()=>send('document',{source:doc.getText(),version:doc.version,dirty:doc.isDirty,file:path.basename(doc.fileName),trusted:ws.isTrusted});
      const subscriptions=[ws.onDidChangeTextDocument(e=>{if(e.document===doc)sync();}),ws.onDidSaveTextDocument(d=>{if(d===doc)sync();}),ws.onDidGrantWorkspaceTrust(sync)];
      subscriptions.push(w.onDidReceiveMessage(async m=>{
        try{
          if(m.op==='ready'){check(doc);return sync();}
          if(m.op==='save')return await doc.save();
          if(m.op==='open')return await open();
          if(m.op==='new')return await create(false);
          if(m.op==='source')return await win.showTextDocument(doc,{viewColumn:vscode.ViewColumn.Beside,selection:new Range(m.line-1,0,m.line-1,0)});
          if(m.op==='undo'||m.op==='redo')return await commands.executeCommand(m.op);
          if(m.version!==doc.version){sync();throw Error('Document changed. Select again.');}
          if(m.op==='edit'){
            const old=doc.getText(),next=m.source;
            let a=0,b=0;
            while(a<old.length&&old[a]===next[a])a++;
            while(b<old.length-a&&b<next.length-a&&old[old.length-b-1]===next[next.length-b-1])b++;
            const edit=new vscode.WorkspaceEdit();
            edit.replace(doc.uri,new Range(doc.positionAt(a),doc.positionAt(old.length-b)),next.slice(a,next.length-b));
            if(!await ws.applyEdit(edit))throw Error('Edit was declined.');
          }
          if(m.op==='media')send('media',{data:await job('media',null,m.preset),key:m.key});
          if(m.op==='import'){
            if(!ws.isTrusted||doc.uri.scheme!=='file')throw Error('Trust the project to import media.');
            const uri=(await win.showOpenDialog({canSelectMany:false,filters:{Media:['mov','mp4','webm','avi','mp3','wav','ogg','jpg','jpeg','png','webp','dds']}}))?.[0];
            if(!uri)return;
            const dir=path.join(base,'media');
            fs.mkdirSync(dir,{recursive:true});
            if(fs.realpathSync(dir)!==path.join(fs.realpathSync(base),'media'))throw Error('Media folder must be local.');
            const ext=path.extname(uri.fsPath).toLowerCase(),kind=/^\.(mov|mp4|webm|avi)$/.test(ext)?'MOVIE':/^\.(wav|mp3|ogg)$/.test(ext)?'AUDIO':'PHOTO';
            const id='cast_'+crypto.randomBytes(5).toString('hex');
            fs.copyFileSync(uri.fsPath,path.join(dir,id+ext),fs.constants.COPYFILE_EXCL);
            send('import',{id,ext,mediaKind:kind,credit:path.basename(uri.fsPath)});
          }
          if(m.op==='check')send('report',{report:Native.preflight(P.compile(doc.getText()))});
          if(m.op==='publish'){
            const docId=P.compile(doc.getText()).id;
            const uri=await win.showSaveDialog({defaultUri:Uri.file(path.join(base,docId+'-'+m.target+(m.target==='offline'?'.html':'.zip')))});
            if(!uri)return send('status',{message:'Publication canceled.'});
            if(doc.version!==m.version||uri.scheme!=='file')throw Error('Recheck the document and choose a local file.');
            const buffer=await job('publish',m.target,m.preset);
            fs.writeFileSync(uri.fsPath,buffer,{flag:'wx'});
            send('status',{message:'Published '+uri.fsPath+' · '+Buffer.byteLength(buffer)+' bytes'});
          }
        }catch(e){send('error',{message:e.message});}
      }));
      panel.onDidDispose(()=>{disposed=true;for(const s of subscriptions)s.dispose();worker?.terminate();});
      w.html=html(w);
    }},{webviewOptions:{retainContextWhenHidden:true},supportsMultipleEditorsPerDocument:false}));
}
exports.activate=activate;
