import path from 'node:path';
import {pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(path.resolve('.performance/tools/node_modules/playwright/index.mjs')).href);
import fs from 'node:fs';
import crypto from 'node:crypto';
import assert from 'node:assert/strict';
const results={environment:{date:new Date().toISOString(),node:process.version,viewport:{width:1600,height:900},network:'loopback, no throttling',authentication:'local Supabase Auth protocol fixture; no production credentials',order:'main 5 / phase1 5 / phase2 5 / phase2 5 / phase1 5 / main 5, sequential',documentMetricsScope:'paint and navigation describe the initial document; longTasks are cumulative while that document is retained, not per-transition metrics',completion:'Approximate readiness: document load + active section + C canvas presence + two animation frames + CSS animations finished + 100ms without instrumented Canvas2D calls on visible canvases; does not guarantee completion of every chart or deferred render'},runs:[],regression:[]};
const sha=x=>crypto.createHash('sha256').update(x).digest('hex');
results.environment.httpCache='disabled by page.route API fixture; repeated visits retain parent in-memory modules, not HTTP cache';
results.environment.traversalReset='await executive URL and iframe detached; final report response counts 50/10/10 asserted';
async function ready(page,part){
 await page.waitForURL(u=>u.pathname==='/protected/'+part.toLowerCase());
 await page.waitForSelector('iframe.boost-report-frame');
 let frame;
 for(let i=0;i<100;i++){frame=page.frames().find(f=>f.url().includes('/api/dashboard-report'));if(frame)break;await page.waitForTimeout(20);}
 assert.ok(frame,'report frame');
 await frame.waitForLoadState('load');
 await frame.waitForSelector('#tgl-page-'+part+':not([hidden])');
 if(part==='C')await frame.waitForFunction(()=>document.querySelector('#root canvas'));
 await frame.evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));
 await frame.waitForFunction(part=>{
  const section=document.getElementById('tgl-page-'+part);
  if(section.getAnimations({subtree:true}).some(a=>a.playState==='running'))return false;
  return [...section.querySelectorAll('canvas')].filter(c=>c.getBoundingClientRect().width&&c.getBoundingClientRect().height).every(c=>performance.now()-(window.__canvasDraws?.get(c)||0)>100);
 },part,{timeout:5000,polling:'raf'});
 return frame;
}
async function login(page,base,admin=false){
 await page.goto(base+(admin?'/auth/admin':'/auth/login'));
 await page.locator('input[name=email]').fill((admin?'admin':'user')+'@fixture.local');
 await page.locator('input[name=password]').fill('FixtureOnly123!');
 await page.getByRole('button',{name:'로그인',exact:true}).click();
 await page.waitForURL('**/protected/executive');
}
async function fingerprint(frame,part){
 return frame.evaluate(part=>{
  const section=document.getElementById('tgl-page-'+part);
  return {text:section.innerText,svg:section.querySelectorAll('svg').length,canvas:section.querySelectorAll('canvas').length,
   inputs:[...section.querySelectorAll('input,select')].map(x=>({id:x.id,value:x.value})),
   data:document.getElementById('taewoong-offline-data')?.textContent || 'consumed by report runtime',
   pdf:document.getElementById('tgl-research-pdf')?.textContent || 'consumed by report runtime'};
 },part);
}
(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true});results.environment.chrome=browser.version();
 for (const [label,port,offset] of [['main',4320,0],['phase1',4322,0],['phase2',4321,0],['phase2',4321,5],['phase1',4322,5],['main',4320,5]]){
  const context=await browser.newContext({viewport:results.environment.viewport});
  await context.addInitScript(()=>{
   window.__canvasDraws=new WeakMap();
   for(const name of ['clearRect','fill','stroke','drawImage','fillText','strokeText']){
    const original=CanvasRenderingContext2D.prototype[name];
    CanvasRenderingContext2D.prototype[name]=function(...args){window.__canvasDraws.set(this.canvas,performance.now());return original.apply(this,args);};
   }
   window.__perf={longTasks:[],lcp:[],cls:[]};
   for(const [type,key]of [['longtask','longTasks'],['largest-contentful-paint','lcp'],['layout-shift','cls']]){
    try{new PerformanceObserver(list=>window.__perf[key].push(...list.getEntries().map(e=>({startTime:e.startTime,duration:e.duration,value:e.value,hadRecentInput:e.hadRecentInput})))).observe({type,buffered:true});}catch{}
   }
  });
  const page=await context.newPage();const errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  const base='http://127.0.0.1:'+port;
  let reportRequests=0,reportBytes=0;const responses=[];
  page.on('response',response=>{if(new URL(response.url()).pathname==='/api/dashboard-report'){
   const ordinal=++reportRequests;results.documentResponses??=[];
   responses.push(response.finished().then(async()=>{const bytes=(await response.request().sizes()).responseBodySize;reportBytes+=bytes;results.documentResponses.push({label,groupOffset:offset,ordinal,responseBodySize:bytes});}).catch(e=>console.log('SIZE_UNAVAILABLE',e.message)));
  }});
  // Isolate external market providers; exact same deterministic responses in both builds.
  await page.route('**/api/market/*',route=>route.fulfill({status:502,contentType:'application/json',body:JSON.stringify({success:false,data:null,source:'local fixture',fetchedAt:null,error:'Local comparison: external market service isolated'})}));
  await login(page,base);
  for(let repeat=offset;repeat<offset+5;repeat++){
   // A fresh authenticated browser context is not needed: report cold starts are produced by leaving analysis.
   if(repeat>offset){
    await page.locator('a[href="/protected/executive"]').first().click();
    await page.waitForURL(u=>u.pathname==='/protected/executive');
    await page.waitForSelector('iframe',{state:'detached'});
   }
   for(const [from,to]of [['main','A'],['A','B'],['B','C'],['C','D'],['D','A']]){
    const requestsBefore=reportRequests;const started=performance.now();
    await page.locator('a[href="/protected/'+to.toLowerCase()+'"]').first().click();
    const frame=await ready(page,to);const duration=performance.now()-started;
    const metrics=await frame.evaluate(()=>({timeOrigin:performance.timeOrigin,heap:performance.memory?.usedJSHeapSize,dom:document.querySelectorAll('*').length,paint:performance.getEntriesByType('paint').map(x=>({name:x.name,startTime:x.startTime})),longTasks:window.__perf?.longTasks,resources:performance.getEntriesByType('navigation').map(x=>({transferSize:x.transferSize,encodedBodySize:x.encodedBodySize,decodedBodySize:x.decodedBodySize,duration:x.duration}))}));
    results.runs.push({label,repeat,scenario:from+'→'+to,durationMs:duration,reportRequests:reportRequests-requestsBefore,...metrics});
    if(repeat===0){
     const fp=await fingerprint(frame,to);results.regression.push({label,part:to,textSha:sha(fp.text),dataSha:sha(fp.data),pdfSha:sha(fp.pdf),svg:fp.svg,canvas:fp.canvas,inputs:fp.inputs});
     await page.screenshot({path:'.performance/'+label+'-'+to+'.png'});
    }
   }
  }
  await Promise.all(responses);results[label]??={reportRequests:0,reportBodyBytes:0,pageErrors:[]};results[label].reportRequests+=reportRequests;results[label].reportBodyBytes+=reportBytes;results[label].pageErrors.push(...errors);
  console.log(label,JSON.stringify(results[label]));
  await context.close();
 }
 await browser.close();
 const summaries=[];
 for(const scenario of ['main→A','A→B','B→C','C→D','D→A']){
  const row={scenario};
  for(const label of ['main','phase1','phase2']){const values=results.runs.filter(x=>x.label===label&&x.scenario===scenario).map(x=>x.durationMs).sort((a,b)=>a-b);row[label]={n:values.length,median:(values[4]+values[5])/2,p90:values[8]};}
  row.phase1VsMainPercent=(row.main.median-row.phase1.median)/row.main.median*100;row.phase2VsMainPercent=(row.main.median-row.phase2.median)/row.main.median*100;row.phase2VsPhase1Percent=(row.phase1.median-row.phase2.median)/row.phase1.median*100;summaries.push(row);
 }
 for(const label of ['main','phase1','phase2']){const rows=results.documentResponses.filter(r=>r.label===label);assert.equal(rows.length,results[label].reportRequests);assert.equal(rows.reduce((sum,r)=>sum+r.responseBodySize,0),results[label].reportBodyBytes);assert.equal(rows.length,label==='main'?50:10,'each traversal starts after confirmed analysis unmount');}
 results.summary=summaries;fs.writeFileSync('.performance/transition-three-way.json',JSON.stringify(results,null,2));console.log(JSON.stringify(summaries,null,2));
})().catch(e=>{fs.writeFileSync('.performance/transition-three-way-partial.json',JSON.stringify(results,null,2));console.error(e);process.exit(1);});
