'use strict';
// Run from _tools/curtaintalk. Pass a separate directory for evidence.
const assert=require('node:assert/strict'),fs=require('node:fs'),path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const {pathToFileURL}=require('node:url'),{spawn}=require('node:child_process');
const out=process.argv[2];if(!out)throw Error('Specify a destination for screenshots and recordings');
fs.mkdirSync(out,{recursive:true});
async function capture(browser,edition){
 const pg=await browser.newPage({viewport:{width:1440,height:780}});
 const file=name=>path.join(out,'offline-'+edition+'-'+name+'.png');
 const errors=[];
 pg.on('pageerror',e=>errors.push(e.message));
 pg.on('requestfailed',r=>{if(!r.failure().errorText.includes('ABORTED'))errors.push(r.url())});
 const wait=t=>pg.waitForTimeout(t);
 const act=async(a,root='')=>{
   await pg.locator(root+' [data-a="'+a+'"]:visible').first().click({timeout:3500});
   await wait(420);
 };
 const shot=async name=>pg.screenshot({path:file(name)});
 const record=spawn('ffmpeg',['-loglevel','error','-y','-f','image2pipe','-framerate','10','-c:v','mjpeg','-i','pipe:0','-threads','3','-c:v','libx264','-preset','veryfast','-crf','16','-pix_fmt','yuv420p',path.join(out,'offline-'+edition+'.mp4')],{stdio:['pipe','ignore','inherit'],windowsHide:true});
 const finished=new Promise((ok,fail)=>{record.once('close',c=>c?fail(Error('ffmpeg '+c)):ok());record.once('error',fail)});
 let active=true;
 const tick=async()=>{
   const start=Date.now();let n=0;
   while(active){
     const pic=await pg.screenshot({type:'jpeg',quality:92});
     const elapsed=Math.round((Date.now()-start)/100);
     do{record.stdin.write(pic);n++}while(n<elapsed);
     await wait(Math.max(1,n*100-(Date.now()-start)));
   }
 };
 let running;
 try{
   await pg.goto(pathToFileURL('World-Factbook.html').href+'?edition='+edition);
   running=tick();await wait(3800);await shot('startup');
   await pg.locator('#boot').waitFor({state:'detached',timeout:20000});
   await wait(620);await shot('home');
   await act('desktop');await shot('desktop');await act('home','#screen');
   await act('tour','#screen');await shot('tour');
   await act('open:history.nato');await act('link:history.korea');
   const g=await pg.locator('#other header').boundingBox();
   await pg.mouse.move(g.x+25,g.y+15);await pg.mouse.down();await pg.mouse.move(g.x+25,g.y+62,{steps:8});await pg.mouse.up();
   assert((await pg.locator('#other header').boundingBox()).y>g.y+30);
   assert.equal(await pg.evaluate(()=>Reader.state.compare.id),'history.korea');
   await shot('comparison');await act('replace','#other');
   await act('back','#case');assert.equal(await pg.evaluate(()=>Reader.state.main.id),'history.nato');
   await act('home','#case');await act('atlas','#screen');await act('year:1949');
   await shot('atlas');await act('home','#case');await act('media','#screen');
   await act('film:cuba','#screen');await act('play');
   await wait(860);assert(await pg.evaluate(()=>document.querySelector('video').currentTime>.5));await shot('film');
   await act('seek:3');await wait(700);await act('play');
   assert(await pg.evaluate(()=>document.querySelector('video').currentTime>=3));
   await act('step:1');await act('replay');await act('stop');await act('play');await act('media','#screen');
   await act('photo:museum.1');await act('slide:1');await shot('photo');
   await act('index','#case');await act('countries');
   await pg.locator('#search').fill('USA');
   await act('open:country.USA');await shot('dossier');
   await act('live:USA');assert.match(await pg.locator('#screen').innerText(),/offline reader/);
   await act('preferences','#case');await shot('settings');
   await act('os:'+(edition==='win98'?'mac9':'win98'));
   await pg.locator('#boot').click();await wait(700);
   assert.equal(await pg.evaluate(()=>Reader.state.main.id),'country.USA');
   await act('studio');await actStudio();
   async function actStudio(){
     await pg.locator('#check').click();
     assert.match(await pg.locator('#report').innerText(),/773 entries/);
     await shot('studio');await pg.locator('#done').click();
   }
   assert.deepEqual(errors,[]);
   console.log(edition,'verified');
 }catch(e){await shot('failure');console.error(errors);throw e}
 finally{active=false;await running;record.stdin.end();await finished;await pg.close()}
}
(async()=>{
 const browser=await chromium.launch({headless:true,executablePath:process.env.CHROME,args:['--autoplay-policy=no-user-gesture-required']});
 try{for(const edition of process.argv.length>3?process.argv.slice(3):['win98','mac9','mac8'])await capture(browser,edition)}
 finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
