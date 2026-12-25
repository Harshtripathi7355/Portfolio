// Records a film: real screenshots of a running app + where the cursor clicks.
import puppeteer from 'puppeteer-core';
import fs from 'fs';
const here='C:/Users/Mayank Sharma/AppData/Local/Temp/claude/s/552582622919/scratchpad/';
export async function start(name,url,{w=1280,h=800}={}){
 const b=await puppeteer.launch({executablePath:here+'chrome-headless-shell/win64-159.0.8154.112/chrome-headless-shell-win64/chrome-headless-shell.exe',headless:'shell'});
 const p=await b.newPage();await p.setViewport({width:w,height:3200}); // tall from the start: resizing redraws the maps
 const dir=here+'film/'+name+'/';fs.mkdirSync(dir,{recursive:true});
 await p.goto(url,{waitUntil:'networkidle2',timeout:90000});
 const R={name,w,h,frames:[],steps:[]};let n=0;
 const idle=async(ms=1500)=>{await new Promise(r=>setTimeout(r,600));
  for(let i=0;i<60;i++){const run=await p.evaluate(()=>!!document.querySelector('[data-stale="true"], [data-testid="stStatusWidgetRunningIcon"], [data-testid="stSkeleton"]') || /Running/.test(document.querySelector('[data-testid="stStatusWidget"]')?.innerText||''));if(!run)break;await new Promise(r=>setTimeout(r,500));}
  await new Promise(r=>setTimeout(r,ms));};
 const rect=async(sel,text)=>p.evaluate((sel,text)=>{let els=[...document.querySelectorAll(sel)];if(text)els=els.filter(e=>e.innerText.trim().startsWith(text));els=els.filter(e=>e.getBoundingClientRect().width>0);const e=els[0];if(!e)return null;
   const b=e.getBoundingClientRect();return {x:Math.round(b.x+scrollX),y:Math.round(b.y+scrollY),w:Math.round(b.width),h:Math.round(b.height)}},sel,text);
 const api={p,R,idle,rect,
  async shot(full=true){await p.evaluate(()=>scrollTo(0,0));
   // hide Streamlit's own toolbar so the frame reads as the app
   await p.addStyleTag({content:'header[data-testid="stHeader"]{visibility:hidden}'});
   const f='f'+String(n++).padStart(2,'0')+'.webp';
   let H=h;
   if(full){H=await p.evaluate(()=>Math.max(...[...document.querySelectorAll('[data-testid="stMainBlockContainer"]')].map(e=>e.getBoundingClientRect().bottom+60),800));H=Math.min(Math.round(H),3200);}
   await p.screenshot({path:dir+f,type:'webp',quality:82,clip:{x:0,y:0,width:w,height:H}});
   R.frames.push({src:f,h:Math.min(H,full?H:h)});R.steps.push({t:'frame',i:R.frames.length-1});return f;},
  move(r,o={}){R.steps.push({t:'move',x:Math.round(r.x+(o.fx??0.5)*r.w),y:Math.round(r.y+(o.fy??0.5)*r.h)});},
  click(r,o={}){this.move(r,o);R.steps.push({t:'click'});},
  note(r,title,body){R.steps.push({t:'note',box:r,title,body});},
  type(r,text){R.steps.push({t:'type',text,x:r.x,y:r.y,w:r.w,h:r.h});},
  scroll(y){R.steps.push({t:'scroll',y});},
  wait(ms){R.steps.push({t:'wait',ms});},
  async done(){fs.writeFileSync(dir+'film.json',JSON.stringify(R,null,1));await b.close();}};
 return api;
}
