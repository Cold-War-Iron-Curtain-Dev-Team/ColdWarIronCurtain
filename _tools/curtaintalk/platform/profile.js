'use strict';
const fs=require('node:fs'),path=require('node:path'),{build}=require('./native');
const [dir,save]=process.argv.slice(2);
if(!dir||fs.existsSync(dir))throw Error('Choose a new isolated userdir');
const root=path.resolve(dir),base=path.resolve(__dirname,'../../../Cold War Iron Curtain'),overlay=path.join(root,'mod/hc');
function write(f,v){const file=path.join(root,f);fs.mkdirSync(path.dirname(file),{recursive:true});fs.writeFileSync(file,v)}
const normalized=s=>s.replaceAll('\\','/');
const buildData=build({debug:true});
write('mod/base.mod',fs.readFileSync(path.join(base,'descriptor.mod'),'utf8').replace(/^path=.*$/m,'path="'+normalized(base)+'"'));
write('mod/hc.mod','name="HC campaign QA"\npath="'+normalized(overlay)+'"\ndependencies={ "Cold War Iron Curtain Dev Build" }\nreplace_path="tests"\n');
write('dlc_load.json',JSON.stringify({disabled_dlcs:[],enabled_mods:['mod/base.mod','mod/hc.mod']}));
write('settings.txt','graphics={ size={ x=1280 y=720 } min_gui={ x=1280 y=720 } gui_scale=1.000000 fullScreen=no borderless=no vsync=no shadows=no max_refresh_rate=30 }\nmapRenderingOptions={ draw_trees=no draw_postfx=no draw_hires_terrain=no draw_shadows=no draw_weather_effects=no draw_water_reflections=no draw_units=no draw_buildings=no high_gfx_shaders=no texture_quality=2 }\nautosave="MONTHLY"\nautosave_tocloud=no\nsave_as_binary=no\nsave_career_to_cloud=no\nmaster_volume=0.000000\nmusic_volume=0.000000\ngraceful_exit=yes\n');
for(const [name,data] of Object.entries(buildData.output))write('mod/hc/'+name,data);
write('mod/hc/common/on_actions/hc_campaign_qa.txt',require('./native-qa')(buildData.actions,!!save));
write('mod/hc/common/defines/zz_hc_qa.lua','NDefines.NGame.GAME_SPEED_SECONDS = { 0.0, 0.0, 0.0, 0.0, 0.0 }\n');
const month=save?7:6;
write('mod/hc/tests/test_AI.txt','last_date = 1949.'+month+'.10\ntests = { hc_qa = { success = { date > 1949.'+month+'.2 } fail = { date > 1949.'+month+'.9 } } }\n');
if(save){
  const data=fs.readFileSync(save);
  if(!data.subarray(0,512).toString().includes('date="1949.6.')||!data.includes('hc_qa_complete'))throw Error('Expected the marked June 1949 save');
  write('save games/HC-June.hoi4',data);
  write('continue_game.json',JSON.stringify({filename:'HC-June.hoi4',title:'HC June',desc:'',date:'',is_remote:false}));
}
console.log('Created',root);
