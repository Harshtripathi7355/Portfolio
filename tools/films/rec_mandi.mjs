import {start} from './rec.mjs';
const A=await start('mandi','http://localhost:8601');const {p,idle,rect}=A;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const allRects=sel=>p.evaluate(sel=>[...document.querySelectorAll(sel)].map(e=>{const b=e.getBoundingClientRect();return {x:Math.round(b.x+scrollX),y:Math.round(b.y+scrollY),w:Math.round(b.width),h:Math.round(b.height),t:e.innerText.slice(0,80)}}).filter(r=>r.w>0),sel);
await idle(5000);await A.shot();
const pick=async(label,typed,opt)=>{
 const s=await rect('[data-testid="stSelectbox"]',label);const box={x:s.x,y:s.y+28,w:s.w,h:40};
 A.click(box,{fx:0.8});await p.mouse.click(box.x+box.w*0.8,box.y+20);await sleep(800);
 if(typed){await p.keyboard.type(typed,{delay:60});await sleep(800);A.type(box,typed);}
 await A.shot(false);
 const o=await p.evaluate(t=>{const e=[...document.querySelectorAll('[role="option"]')].find(e=>e.innerText.trim()===t);if(!e)return [...document.querySelectorAll('[role="option"]')].slice(0,8).map(e=>e.innerText);const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height}},opt);
 if(Array.isArray(o)){console.log('missing',opt,o);process.exit(1)}
 A.click(o,{fx:0.3});await p.mouse.click(o.x+o.w*0.3,o.y+o.h/2);await idle(3500);await A.shot();
 return box;
};
A.wait(500);
A.note({x:80,y:318,w:1120,h:68},'Pick a mandi and a crop','A farmer tells the app four things: state, district, their mandi and their crop. Watch it find a better price nearby.');
await pick('State','del','NCT of Delhi');
const dist=await p.evaluate(()=>[...document.querySelectorAll('[data-testid="stSelectbox"]')].map(e=>e.innerText));console.log(dist);
const mb=await pick('Your mandi','aza','Azadpur');
await pick('Crop','oni','Onion');
await sleep(4000);await idle(2000);await A.shot(); // tiles settle
const m=await allRects('[data-testid="stMetric"]');console.log(JSON.stringify(m));
A.note(m[0],'Price at your mandi','This is how much one quintal (100 kg) of onion sold for at Azadpur, Delhi on this day.');
A.note(m[1],'A better mandi nearby','The app looked at every mandi within 50 km. Sonepat, 32 km away, paid more for the same onion.');
A.note(m[2],'Money you keep','Taking onion to Sonepat costs money. Even after that cost, the farmer still earns about Rs 1,040 more per quintal.');
const map=(await allRects('[data-testid="stDeckGlJsonChart"]'))[0];console.log('map',map);
A.scroll(map.y-140);
const zo=await p.evaluate(()=>{const e=document.querySelector('[data-testid="stDeckGlJsonChart"] .maplibregl-ctrl-zoom-out, [data-testid="stDeckGlJsonChart"] .mapboxgl-ctrl-zoom-out, [data-testid="stDeckGlJsonChart"] button[title="Zoom out"], [data-testid="stDeckGlJsonChart"] button[aria-label="Zoom out"]');if(!e)return [...document.querySelectorAll('[data-testid="stDeckGlJsonChart"] button')].map(b=>b.outerHTML.slice(0,120));const b=e.getBoundingClientRect();return {x:Math.round(b.x+scrollX),y:Math.round(b.y+scrollY),w:Math.round(b.width),h:Math.round(b.height)}});
if(Array.isArray(zo)){console.log('no zoom button',zo);process.exit(1)}
A.click(zo);await p.mouse.click(zo.x+zo.w/2,zo.y+zo.h/2);await sleep(3500);await A.shot();
A.note(map,'Both mandis on the map','Blue is your mandi, Azadpur. Orange is the better one, Sonepat. Seeing them on a map helps you judge the trip.');
const ch=(await allRects('[data-testid="stPlotlyChart"]'))[0];console.log('chart',ch);
A.scroll(ch.y-200);A.note(ch,'Is this gap normal?','Each dot is one day. When the orange line stays above the blue one, the nearby mandi usually pays more, not just today.');
A.scroll(0);
const tabs=await allRects('[role="tab"]');console.log(tabs);
const an=tabs.find(t=>t.t.startsWith('Analyst'));A.click(an);await p.mouse.click(an.x+an.w/2,an.y+an.h/2);await idle(3500);await A.shot();
await pick('Crop','whe','Wheat');
await sleep(1500);await A.shot();
const hm=(await allRects('[data-testid="stPlotlyChart"]'))[0];console.log('heat',hm);
A.note(hm,'Selling below the safe price','The government sets a minimum fair price for wheat (MSP). Darker squares mean more wheat in that state and month sold below it.');
const he=tabs.find(t=>t.t.startsWith('Data health'));A.click(he);await p.mouse.click(he.x+he.w/2,he.y+he.h/2);await idle(3500);await A.shot();
const hm2=await allRects('[data-testid="stMetric"]');const hc=(await allRects('[data-testid="stPlotlyChart"]'));console.log('health',hm2,hc.slice(0,2));
A.note({x:hm2[0].x,y:hm2[0].y,w:hm2[3].x+hm2[3].w-hm2[0].x,h:hm2[0].h},'Checking the data first','Before anyone trusts a price, the app checks the data itself: how many rows came in, how many looked wrong, and whether all tests passed.');
A.scroll(hc[0].y-180);A.note(hc[0],'Three years, every day','Each bar is one day of prices saved. Together they make a history the government website does not keep.');
A.scroll(0);
await A.done();
