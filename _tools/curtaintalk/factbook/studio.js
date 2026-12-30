'use strict';
function openStudio(){
 const $=id=>document.getElementById(id),dlg=$('studio'),P=Publication;
 dlg.innerHTML='<div class="titlebar">HyperCurtain • Publication Studio 0.4 <button id="done">Return to reader</button></div>'+
 '<section class="tools"><div><div class="menubar"><button id="check">Check links</button><button id="update">Preview</button><button id="export">Save .ct</button><select id="jump"></select></div><textarea id="edit" spellcheck="false"></textarea><div id="report"></div></div>'+
 '<div><h3>Media inspector</h3><select id="film"></select><input type="file" accept="audio/*,video/*" id="local"><video id="preview" controls></video><canvas width="300" height="46" id="wave"></canvas>'+
 '<label>Start (s) <input type="number" min="0" step=".05" id="from" value="0"></label><label>End (s) <input type="number" min="0" step=".05" id="to" value="6"></label><button id="range">Review trim</button> <button id="poster">Poster frame</button>'+
 '<label>Chapter one <input id="one" size="42"></label><label>Chapter two <input id="two" size="42"></label><label>Source and usage <input id="rights" size="42"></label><button id="saveclip">Save clip notes</button><output id="status"></output></div></section>';
 dlg.showModal();const video=$('preview'),edit=$('edit'),curr=window.FACTBOOK;
 let url,clip,cut=false;
 const authored=P.read(Disc.source),extra=curr.articles.filter(a=>!authored.articles.some(b=>b.id===a.id));
 function download(blob,name){
   const a=document.createElement('a');a.download=name;a.href=URL.createObjectURL(blob);a.click();setTimeout(()=>URL.revokeObjectURL(a.href),3000);
 }
 edit.value=sessionStorage.getItem('fb-draft')||Disc.source;
 function validate(apply=false){
   try{
     const pub=P.read(edit.value);
     for(const a of pub.articles){
       const old=curr.articles.find(r=>r.id===a.id);
       if(old?.scenario)Object.assign(a,{...old,...a});
     }
     pub.articles.push(...extra);pub.media=curr.media;const report=P.validate(pub);
     $('report').textContent=pub.articles.length+' entries  •  '+pub.tour.length+' tour stops  •  '+report.unreferenced.length+' without article links\n'+Object.entries(pub.transitions).map(([k,v])=>k+' → '+v.kind+' '+v.ms+' ms').join('   ');
     $('jump').replaceChildren(...pub.articles.filter(a=>a.line).map(a=>new Option(a.title,a.line)));
     if(apply){
       if(pub.articles.length!==curr.articles.length||pub.articles.some(a=>!Reader.get(a.id)))throw Error('Added or removed articles require rebuilding the publication.');
       for(const a of pub.articles)Object.assign(Reader.get(a.id),a);
       curr.transitions=pub.transitions;curr.tour=pub.tour;
       sessionStorage.setItem('fb-draft',edit.value);dlg.close();Reader.refresh();
     }
     return true;
   }catch(e){$('report').textContent=e.message;return false}
 }
 $('done').onclick=()=>dlg.close();
 $('check').onclick=()=>validate();
 $('update').onclick=()=>validate(true);
 $('export').onclick=()=>{if(validate())download(new Blob([edit.value],{type:'text/plain'}),'world.ct')};
 $('jump').onchange=e=>{
   const lines=edit.value.split('\n'),i=+e.target.value-1;
   const offset=lines.slice(0,i).join('\n').length+1;
   edit.focus();edit.setSelectionRange(offset,offset+lines[i].length);edit.scrollTop=i*18;
 };

 const field=k=>$(k).value;
 function load(m){
   clip=m;video.src=m?'factbook/assets/'+m.id+'.webm':url;
   $('one').value=m?.captions[0]||'';$('two').value=m?.captions[1]||'';
   $('rights').value=m?m.source+' • '+m.credit:'';
   $('from').value=0;cut=false;
   $('wave').getContext('2d').clearRect(0,0,300,46);
 }
 $('film').replaceChildren(...curr.media.map(m=>new Option(m.title,m.id)));
 $('film').onchange=e=>load(curr.media.find(m=>m.id===e.target.value));
 video.onloadedmetadata=()=>{$('to').value=Math.min(video.duration,6);$('status').textContent=video.duration.toFixed(2)+' s · '+video.videoWidth+' × '+video.videoHeight};
 $('local').onchange=async e=>{
   const file=e.target.files[0];if(!file)return;
   if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(file);load(null);
   if(file.size>64000000){$('status').textContent='Waveform skipped for large file.';return}
   const ac=new AudioContext();
   try{
     const channel=(await ac.decodeAudioData(await file.arrayBuffer())).getChannelData(0),g=$('wave').getContext('2d');
     g.fillStyle='#203352';g.fillRect(0,0,300,46);g.fillStyle='#e3c276';
     for(let x=0;x<300;x++){
       let peak=0;for(let i=Math.floor(x*channel.length/300);i<(x+1)*channel.length/300;i++)peak=Math.max(peak,Math.abs(channel[i]));
       g.fillRect(x,23-peak*22,1,1+peak*44);
     }
   }catch{$('status').textContent='Waveform unavailable for this codec.'}finally{ac.close()}
 };
 function valid(){
   if(+field('from')>=0&&+field('to')>+field('from')&&+field('to')<=video.duration+.01)return true;
   $('status').textContent='Choose an increasing range inside the recording.';return false;
 }
 $('range').onclick=()=>{if(valid()){video.currentTime=+field('from');cut=true;video.play()}};
 video.ontimeupdate=()=>{if(cut&&video.currentTime>=+field('to')){video.pause();cut=false}};
 $('poster').onclick=()=>{
   const c=document.createElement('canvas');c.width=video.videoWidth;c.height=video.videoHeight;
   if(!c.width)return;
   try{c.getContext('2d').drawImage(video,0,0);c.toBlob(blob=>download(blob,'poster.jpg'),'image/jpeg',.9)}
   catch{$('status').textContent='Select a local file to export a frame.'}
 };
 $('saveclip').onclick=()=>{
   if(!valid())return;
   const start=+field('from'),end=+field('to');
   const notes={file:clip?.file||$('local').files[0]?.name,start,end,poster:video.currentTime,chapters:[start,(start+end)/2],captions:[field('one'),field('two')],rights:field('rights')};
   download(new Blob([JSON.stringify(notes,null,2)],{type:'application/json'}),'clip.json');
 };
 dlg.onclose=()=>{video.pause();if(url)URL.revokeObjectURL(url)};
 validate();load(curr.media[0]);
}
if(new URLSearchParams(location.search).has('studio'))openStudio();
