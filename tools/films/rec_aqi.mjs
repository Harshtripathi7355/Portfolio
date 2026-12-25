import {start} from './rec.mjs';
const A=await start('aqi','http://localhost:8603');const {p,idle,rect}=A;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
const allRects=sel=>p.evaluate(sel=>[...document.querySelectorAll(sel)].map(e=>{const b=e.getBoundingClientRect();return {x:Math.round(b.x+scrollX),y:Math.round(b.y+scrollY),w:Math.round(b.width),h:Math.round(b.height),t:e.innerText.slice(0,80)}}).filter(r=>r.w>0),sel);
await idle(5000);await sleep(6000);await A.shot();
const dk=(await allRects('[data-testid="stDeckGlJsonChart"]'))[0];console.log('deck',dk);
A.wait(400);
A.note(dk,'Every air station in Delhi NCR','Each dot is a machine that measures the air. The letter is its grade, like a report card: A means its readings can be trusted, F means they often cannot.');
const tabs=await allRects('[role="tab"]');
const pickBox=async(label,typed,optRe)=>{
 const s=await rect('[data-testid="stSelectbox"]',label);const box={x:s.x,y:s.y+28,w:s.w,h:40};
 A.click(box,{fx:0.8});await p.mouse.click(box.x+box.w*0.8,box.y+20);await sleep(800);
 if(typed){await p.keyboard.type(typed,{delay:80});await sleep(900);A.type(box,typed);}
 await A.shot(false);
 const opts=await p.evaluate(()=>[...document.querySelectorAll('[role="option"]')].map(e=>{const b=e.getBoundingClientRect();return {x:b.x,y:b.y,w:b.width,h:b.height,t:e.innerText}}));
 console.log(label,opts.map(o=>o.t).slice(0,6));const o=opts.find(o=>optRe.test(o.t))||opts[0];
 A.click(o,{fx:0.3});await p.mouse.click(o.x+o.w*0.3,o.y+o.h/2);await idle(4000);await sleep(1500);await A.shot();};
const st=tabs.find(t=>t.t.startsWith('Station'));A.click(st);await p.mouse.click(st.x+st.w/2,st.y+st.h/2);await idle(4000);await sleep(1500);await A.shot();
await pickBox('Station','DTU',/DTU/);
await pickBox('Parameter',null,/^PM10$/);
const ch=await allRects('[data-testid="stVegaLiteChart"],[data-testid="stArrowVegaLiteChart"]');console.log('charts',ch);
const cap=await p.evaluate(()=>[...document.querySelectorAll('[data-testid="stCaptionContainer"]')].map(e=>e.innerText).filter(t=>/flagged/.test(t)));console.log(cap);
A.note(ch[0],'Red dots are broken readings','The line is the dust in the air (PM10) over two weeks. Each red dot is a reading that broke a rule, for example a value that got stuck or jumped in a way real air cannot.');
if(ch[1]){A.scroll(ch[1].y-260);A.note(ch[1],'A trust score for every month','Out of 100. When the line dips, the machine sent missing, stuck or impossible numbers that month.');A.scroll(0);}
const aq=tabs.find(t=>t.t.startsWith('Raw vs clean'));A.click(aq);await p.mouse.click(aq.x+aq.w/2,aq.y+aq.h/2);await idle(4000);await sleep(2000);await A.shot();
const m=await allRects('[data-testid="stMetric"]');console.log(m);
A.note(m[1],'The big answer','After removing the broken readings, the air quality label of a day (like "Poor" or "Severe") changes on about 2.6% of days, almost always to a better label.');
const lb=tabs.find(t=>t.t.startsWith('Leaderboard'));A.click(lb);await p.mouse.click(lb.x+lb.w/2,lb.y+lb.h/2);await idle(4000);await sleep(1500);await A.shot();
const df=await allRects('[data-testid="stDataFrame"]');console.log('df',df.slice(0,2));
if(df[0])A.note({x:df[0].x,y:df[0].y-44,w:df[1].x+df[1].w-df[0].x,h:df[0].h+44},'Most and least reliable','Stations ranked by how much their numbers can be trusted over three years. Every point a station loses links back to a rule and a reading.');
await A.done();
