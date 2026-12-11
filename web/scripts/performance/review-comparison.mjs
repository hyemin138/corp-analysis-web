// Run from repository root. Local reverse proxies retain real HTTP cache behavior.
import fs from 'node:fs';
import assert from 'node:assert/strict';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(path.resolve('.performance/tools/node_modules/playwright/index.mjs')));
const versions=[['main',4330],['phase1',4332],['phase2',4333],['review',4331]].filter(x=>!process.env.PERF_VERSION||x[0]===process.env.PERF_VERSION);
const samples=Number(process.env.PERF_SAMPLES||10);
const output=process.env.PERF_OUTPUT||'.performance/review-comparison.json';
const out={environment:{date:new Date().toISOString(),node:process.version,samples,versions,order:'rotated four versions each repeat, sequential',apiFixture:'loopback proxy 150ms; 7 synthetic series; no production requests',authFixture:'loopback Auth protocol',cache:'Cold: CDP disabled+cleared; warm: enabled and explicitly primed, served-from-cache events recorded',readiness:'A observed DOM/SVG readiness plus two RAFs, an automation upper-bound not exact first paint; CSS end reported separately; transitions add document load, CSS end and 100ms canvas draw quiet',react:'React devtools commit callback when production renderer supports it; null means not available, not zero renders',cpu:'Direct entry: CDP cumulative ScriptDuration/LayoutDuration for the new document, not a difference across navigations; transitions: within-document delta. This is not pure React CPU.',chart:'A uses native SVG, so no separate chart library initialization; injected A script duration is measured separately'},runs:[]};
function observe(){
 window.__review={data:null,svg:null,boot:[],commits:0,react:false};
 window.__reviewDraws=new WeakMap();
 for(const name of ['fill','stroke','fillRect','strokeRect','clearRect','drawImage','fillText','strokeText']){const fn=CanvasRenderingContext2D.prototype[name];CanvasRenderingContext2D.prototype[name]=function(...args){window.__reviewDraws.set(this.canvas,performance.now());return fn.apply(this,args)}}
 const append=Node.prototype.appendChild;Node.prototype.appendChild=function(node){const start=performance.now();const result=append.call(this,node);if(node.nodeName==='SCRIPT'&&node.textContent.length>1000)window.__review.boot.push({bytes:node.textContent.length,ms:performance.now()-start});return result};
 window.__REACT_DEVTOOLS_GLOBAL_HOOK__={supportsFiber:true,renderers:new Map(),inject(){window.__review.react=true;return 1},onCommitFiberRoot(){window.__review.commits++},onCommitFiberUnmount(){},onPostCommitFiberRoot(){}};
}
async function frameFor(p){await p.waitForSelector('iframe');for(let i=0;i<200;i++){const f=p.frames().find(f=>f.url().includes('/api/dashboard-report'));if(f)return f;await p.waitForTimeout(10)}throw Error('Missing report frame')}
async function aReady(p,start){
 const f=await frameFor(p);
 let dataMs,svgMs;
 try {
  await f.waitForFunction(()=>{const a=document.getElementById('tgl-page-A');return a&&!a.hidden&&document.getElementById('tgl-style-A')?.media==='all'});
  await f.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));dataMs=Date.now()-start;
  await f.waitForFunction(()=>document.querySelectorAll('#tgl-page-A svg polygon').length>=2&&document.querySelectorAll('#tgl-page-A svg circle').length>=2);
  await f.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));svgMs=Date.now()-start;
 }
 catch(error){fs.writeFileSync(output+'.diagnostic.json',JSON.stringify({url:p.url(),frame:f.url(),state:await f.evaluate(()=>({ready:window.__review,A:!!document.getElementById('tgl-page-A'),hidden:document.getElementById('tgl-page-A')?.hidden,media:document.getElementById('tgl-style-A')?.media,polygons:document.querySelectorAll('#tgl-page-A svg polygon').length,circles:document.querySelectorAll('#tgl-page-A svg circle').length,status:document.readyState}))},null,2));throw error;}
 const points=await f.evaluate(()=>({origin:performance.timeOrigin,...window.__review}));
 await f.waitForFunction(()=>!document.getElementById('tgl-page-A').getAnimations({subtree:true}).some(x=>x.playState==='running'));
 const steadyMs=Date.now()-start;await f.waitForLoadState('load');
 const nav=await f.evaluate(()=>{const n=performance.getEntriesByType('navigation')[0];return{ttfb:n.responseStart-n.requestStart,download:n.responseEnd-n.responseStart}});
 return {f,dataMs,svgMs,steadyMs,loadMs:Date.now()-start,boot:points.boot,nav};
}
async function partReady(p,part){
 const f=await frameFor(p);await f.waitForLoadState('load');await f.waitForSelector('#tgl-page-'+part+':not([hidden])');
 if(part==='C')await f.waitForSelector('#root canvas');
 await f.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));
 await f.waitForFunction(k=>{const s=document.getElementById('tgl-page-'+k);return !s.getAnimations({subtree:true}).some(a=>a.playState==='running')&&[...s.querySelectorAll('canvas')].filter(c=>c.getBoundingClientRect().width&&c.getBoundingClientRect().height).every(c=>performance.now()-(window.__reviewDraws?.get(c)||0)>100)},part);
 return f;
}
const cpu=async c=>Object.fromEntries((await c.send('Performance.getMetrics')).metrics.map(x=>[x.name,x.value]));
const browser=await chromium.launch({channel:'chrome',headless:true});out.environment.chrome=browser.version();
try{
for(const profile of (process.env.PERF_PROFILE?[process.env.PERF_PROFILE]:['loopback','12Mbps-40ms']))for(let repeat=0;repeat<samples;repeat++)for(let slot=0;slot<versions.length;slot++){
 const [version,port]=versions[(repeat+slot)%versions.length],base='http://127.0.0.1:'+port;
 const ctx=await browser.newContext({viewport:{width:1600,height:900}});await ctx.addInitScript(observe);
 const p=await ctx.newPage();const errors=[];p.on('pageerror',e=>errors.push(e.message));
 const cdp=await ctx.newCDPSession(p);await cdp.send('Network.enable');await cdp.send('Performance.enable');
 if(profile!=='loopback')await cdp.send('Network.emulateNetworkConditions',{offline:false,latency:40,downloadThroughput:1500000,uploadThroughput:750000});
 let servedCache=0;cdp.on('Network.requestServedFromCache',()=>servedCache++);
 let sessionCount=0;const reports=[];p.on('request',r=>{if(new URL(r.url()).pathname==='/api/auth/session')sessionCount++});
 p.on('response',r=>{if(new URL(r.url()).pathname==='/api/dashboard-report'&&r.request().resourceType()==='document')reports.push(r)});
 await p.goto(base+'/auth/login');await p.locator('[name=email]').fill('bench@fixture.local');await p.locator('[name=password]').fill('FixtureOnly123!');await p.locator('button[type=submit]').click();await p.waitForURL('**/protected/executive');
 for(const cache of ['cold','warm']){
  await cdp.send('Network.setCacheDisabled',{cacheDisabled:cache==='cold'});
  if(cache==='cold')await cdp.send('Network.clearBrowserCache');
  else {await p.goto(base+'/protected/a');await partReady(p,'A');await p.goto(base+'/protected/executive');}
  const beforeAuth=await(await ctx.request.get('http://127.0.0.1:4319/events')).json();const countStart=sessionCount,cacheStart=servedCache;
  let from=await cpu(cdp),start=Date.now();await p.goto(base+'/protected/a',{waitUntil:'commit'});
  const direct=await aReady(p,start);const to=await cpu(cdp);const react=await p.evaluate(()=>window.__review.react?window.__review.commits:null);
  const directResult={dataMs:direct.dataMs,svgMs:direct.svgMs,steadyMs:direct.steadyMs,loadMs:direct.loadMs,reportTtfbMs:direct.nav.ttfb,reportDownloadMs:direct.nav.download,scriptMs:to.ScriptDuration*1000,layoutMs:to.LayoutDuration*1000,reactCommits:react,AbootMs:direct.boot.filter(x=>x.bytes<50000).reduce((n,x)=>n+x.ms,0),chartLibraryMs:null};
  await p.goto(base+'/protected/executive');await p.waitForSelector('.boost-header');await p.waitForFunction(()=>!document.querySelector('iframe'));
  reports.length=0;const transitions=[];let firstA;
  for(const part of ['A','B','C','D','A']){
   start=Date.now();from=await cpu(cdp);await p.locator('a[href="/protected/'+part.toLowerCase()+'"]').first().click();await p.waitForURL('**/protected/'+part.toLowerCase());
   if(!firstA&&part==='A'){const a=await aReady(p,start);firstA={dataMs:a.dataMs,svgMs:a.svgMs,steadyMs:a.steadyMs,reportTtfbMs:a.nav.ttfb};}
   await partReady(p,part);const metrics=await cpu(cdp);transitions.push({part,ms:Date.now()-start,scriptMs:(metrics.ScriptDuration-from.ScriptDuration)*1000});
  }
  const bodies=[];for(const r of reports)bodies.push((await r.request().sizes()).responseBodySize);
  const afterAuth=await(await ctx.request.get('http://127.0.0.1:4319/events')).json();const auth=afterAuth.slice(beforeAuth.length);
  assert.equal(reports.length,version==='main'?5:1,'report reuse preserved');assert.equal(errors.length,0);
  const run={version,profile,repeat,cache,direct:directResult,menuFirstA:firstA,transitions,reportRequests:reports.length,reportBytes:bodies.reduce((n,x)=>n+x,0),responseBodies:bodies,servedFromCache:servedCache-cacheStart,sessionRequests:sessionCount-countStart,supabaseAuthRequests:auth.length,supabaseAuthMs:auth.reduce((n,x)=>n+x.durationMs,0),errors};out.runs.push(run);
  fs.writeFileSync(output,JSON.stringify(out,null,2));console.log(JSON.stringify({version,profile,repeat,cache,svg:directResult.svgMs,menuSvg:firstA.svgMs,requests:reports.length,cacheHits:run.servedFromCache}));
 }
 await ctx.close();
}
}finally{await browser.close();fs.writeFileSync(output,JSON.stringify(out,null,2));}
console.log('REVIEW_COMPARISON_COMPLETE',out.runs.length);
