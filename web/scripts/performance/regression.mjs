import path from 'node:path';
import {pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(path.resolve('.performance/tools/node_modules/playwright/index.mjs')).href);
import fs from 'node:fs';import assert from 'node:assert/strict';
const out={date:new Date().toISOString(),checks:[],errors:[],memory:[]};
const pass=(name,detail)=>{out.checks.push({name,status:'PASS',detail});console.log('PASS',name);};
async function ready(page,part){
 await page.waitForURL(u=>u.pathname==='/protected/'+part.toLowerCase());
 await page.waitForSelector('iframe');let f;for(let i=0;i<100;i++){f=page.frames().find(f=>f.url().includes('/api/dashboard-report'));if(f)break;await page.waitForTimeout(20);}
 await f.waitForLoadState('load');await f.waitForSelector('#tgl-page-'+part+':not([hidden])');if(part==='C')await f.waitForSelector('#root canvas');
 await f.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));return f;
}
async function login(page,base,role='user'){
 await page.goto(base+(role==='admin'?'/auth/admin':'/auth/login'));
 await page.locator('input[name=email]').fill(role+'@fixture.local');await page.locator('input[name=password]').fill('FixtureOnly123!');
 await page.locator('button[type=submit]').click();await page.waitForURL('**/protected/executive');
}
const series=(ids)=>ids.map((id,j)=>({id,label:id,unit:id==='KCCI'?'pt':'fixture-unit',observations:Array.from({length:365},(_,i)=>({date:new Date(Date.UTC(2025,11,8+i)).toISOString().slice(0,10),value:100+j*10+i/10}))}));
(async()=>{
 for(const channel of ['chrome','msedge']){
  const browser=await chromium.launch({channel,headless:true});
  const context=await browser.newContext({viewport:{width:1600,height:900},acceptDownloads:true});const page=await context.newPage();
  page.on('pageerror',e=>out.errors.push({channel,message:e.message}));
  const base='http://127.0.0.1:4321';
  const unauth=await context.request.get(base+'/api/dashboard-report');assert.equal(unauth.status(),401);assert.equal(unauth.headers()['cache-control'],'no-store');
  const sessionCheck=await context.request.get(base+'/api/auth/session');assert.equal(sessionCheck.status(),401);assert.equal(sessionCheck.headers()['cache-control'],'private, no-store');pass(channel+': session probe denies unauthenticated access without response data');
  await page.goto(base+'/protected/c');assert.ok(page.url().endsWith('/auth/login'));pass(channel+': unauthenticated page/API denied');
  let failOil=false;
  await page.route('**/api/market/*',route=>{const key=new URL(route.request().url()).pathname.split('/').pop();return route.fulfill({status:key==='oil'&&failOil?502:200,contentType:'application/json',body:JSON.stringify(key==='oil'&&failOil?{success:false,data:null,source:'fixture',fetchedAt:null,error:'Fixture network failure'}:{success:true,data:{series:series(key==='oil'?['RWTC','RBRTE']:key==='freight'?['KCCI','KUWI','KUEI','KNEI']:['EXIM_USDKRW'])},source:'fixture',fetchedAt:'2026-12-07T00:00:00Z',error:null})});});
  await login(page,base);await page.waitForFunction(()=>document.querySelectorAll('.recharts-wrapper').length===3);pass(channel+': login and three main charts');
  assert.equal((await context.request.get(base+'/api/auth/session')).status(),204);pass(channel+': session probe confirms authenticated access without response data');
  try{
   await context.request.get('http://127.0.0.1:4319/fixture/auth-failure?status=503');
   assert.equal((await context.request.get(base+'/api/auth/session')).status(),503);
  }finally{await context.request.get('http://127.0.0.1:4319/fixture/auth-failure?status=0');}
  assert.equal((await context.request.get(base+'/api/auth/session')).status(),204);pass(channel+': auth provider failure remains unavailable, not expired session');
  const oil=page.locator('.boost-market-panel').first();await oil.getByRole('button',{name:'1년',exact:true}).click();assert.equal(await oil.getByRole('button',{name:'1년',exact:true}).getAttribute('aria-pressed'),'true');
  await page.locator('#freight-chart-series').selectOption('index');assert.equal(await page.locator('#freight-chart-series').inputValue(),'index');pass(channel+': main period and freight series filters');
  const downloadWait=page.waitForEvent('download');await oil.getByRole('button',{name:'전체 관측값 CSV'}).click();const download=await downloadWait;const stream=await download.createReadStream();let csv='';for await(const chunk of stream)csv+=chunk;assert.ok(csv.includes('RWTC'));assert.equal(csv.trim().split(/\r?\n/).length,366);pass(channel+': main CSV preserves 365 observations');
  failOil=true;await oil.getByRole('button',{name:'새로고침'}).click();await oil.getByRole('alert').waitFor();failOil=false;await oil.getByRole('button',{name:'새로고침'}).click();await oil.getByRole('alert').waitFor({state:'detached'});pass(channel+': network failure and explicit refresh recovery');
  await page.goto(base+'/protected/admin');await page.waitForURL('**/protected/executive');pass(channel+': user cannot open admin route');
  for(const failure of ['abort','500','partial']){
   await page.goto(base+'/protected/executive');let attempts=0;
   const failFirst=route=>{attempts++;if(attempts===1)return failure==='abort'?route.abort('connectionfailed'):route.fulfill({status:failure==='500'?500:200,contentType:'text/html',body:failure==='partial'?'<section id="tgl-page-A">fixture incomplete report</section>':'fixture report failure'});return route.continue();};
   await page.route('**/api/dashboard-report',failFirst);
   const failedResponse=failure==='abort'?page.waitForEvent('requestfailed',r=>new URL(r.url()).pathname==='/api/dashboard-report'):page.waitForResponse(r=>new URL(r.url()).pathname==='/api/dashboard-report'&&r.status()===(failure==='500'?500:200));
   await page.locator('a[href="/protected/a"]').first().click();await failedResponse;await page.waitForTimeout(250);
   assert.equal(attempts,1,'a failed report does not automatically retry');
   await page.locator('a[href="/protected/b"]').first().click();await ready(page,'B');assert.equal(attempts,2);assert.equal(await page.locator('.boost-header').count(),1);
   await page.unroute('**/api/dashboard-report',failFirst);pass(channel+': report '+failure+' recovers on next navigation without crash or retry loop');
  }
  await page.goto(base+'/protected/executive');
  await page.locator('a[href="/protected/a"]').first().click();let f=await ready(page,'A');
  const origin=await f.evaluate(()=>performance.timeOrigin);const id=await f.evaluate(()=>{window.__testDocumentId=crypto.randomUUID();return window.__testDocumentId;});
  for(const part of ['B','C','D','A']){await page.locator('a[href="/protected/'+part.toLowerCase()+'"]').first().click();f=await ready(page,part);assert.equal(await f.evaluate(()=>window.__testDocumentId),id);}
  pass(channel+': A/B/C/D keep the same document');
  await f.locator('#tgl-page-A .tgl-pager a[data-tgl="B"]').click();f=await ready(page,'B');assert.equal(await f.evaluate(()=>performance.timeOrigin),origin);pass(channel+': report footer uses host client navigation');
  await page.goBack();f=await ready(page,'A');await page.goForward();f=await ready(page,'B');pass(channel+': host back and forward synchronize frame');
  const current=page.url();await page.evaluate(()=>window.postMessage({type:'tw:report-navigation',hash:'D'},location.origin));
  await f.evaluate(()=>parent.postMessage({type:'tw:report-navigation',hash:'A/../../admin'},location.origin));await page.waitForTimeout(150);assert.equal(page.url(),current);pass(channel+': forged source and invalid navigation rejected');
  await page.goto(base+'/protected/a');f=await ready(page,'A');const anchor=await f.locator('#tgl-page-A .report-nav a[href^="#"]').first().getAttribute('href');
  const deep='A/'+anchor.slice(1);await page.goto(base+'/protected/a?reportHash='+encodeURIComponent(deep));f=await ready(page,'A');assert.equal(await f.evaluate(()=>decodeURIComponent(location.hash)),'#'+deep);assert.equal(await f.locator('#tgl-page-A').locator(anchor).count(),1);pass(channel+': direct deep link targets existing section');
  const anchorLinks=await f.locator('#tgl-page-A .report-nav a[href^="#"]').evaluateAll(xs=>xs.map(x=>x.getAttribute('href')).filter((x,i,a)=>a.indexOf(x)===i).slice(0,3));assert.ok(anchorLinks.length>=3);
  const anchorDocument=await f.evaluate(()=>performance.timeOrigin);
  async function clickAnchor(href){
   await f.locator('#tgl-page-A .report-nav a[href="'+href+'"]').click();const expected='A/'+href.slice(1);
   await page.waitForFunction(expected=>new URL(location.href).searchParams.get('reportHash')===expected,expected);
   assert.equal(await f.evaluate(()=>decodeURIComponent(location.hash)),'#'+expected);assert.equal(await f.evaluate(()=>performance.timeOrigin),anchorDocument);assert.equal(await page.locator('.boost-header').count(),1);
  }
  await context.setOffline(true);await clickAnchor(anchorLinks[1]);await context.setOffline(false);pass(channel+': offline same-analysis anchor preserves frame and shell');
  let anchorRequests=0;const failAnchorHost=route=>{anchorRequests++;return route.fulfill({status:500,contentType:'text/html',body:'fixture host failure'});};
  await page.route('**/protected/**',failAnchorHost);await clickAnchor(anchorLinks[2]);await page.waitForTimeout(150);assert.equal(anchorRequests,0);await page.unroute('**/protected/**',failAnchorHost);pass(channel+': same-analysis anchor sends no protected request under host 500');
  await clickAnchor(anchorLinks[0]);await clickAnchor(anchorLinks[1]);await context.setOffline(true);await page.goBack();
  await page.waitForFunction(expected=>new URL(location.href).searchParams.get('reportHash')===expected,'A/'+anchorLinks[0].slice(1));assert.equal(await f.evaluate(()=>performance.timeOrigin),anchorDocument);assert.equal(await page.locator('.boost-header').count(),1);
  await page.goForward();await page.waitForFunction(expected=>new URL(location.href).searchParams.get('reportHash')===expected,'A/'+anchorLinks[1].slice(1));await context.setOffline(false);pass(channel+': offline anchor back/forward preserves frame and URL');
  await page.goto(base+'/protected/a?reportHash=B&reportHash=A');f=await ready(page,'A');assert.equal(await f.evaluate(()=>decodeURIComponent(location.hash)),'#A');pass(channel+': duplicate invalid anchors fall back');
  for(const hash of ['context','compare','forecast']){
   await page.goto(base+'/protected/c?reportHash='+hash);f=await ready(page,'C');assert.equal(await f.evaluate(()=>location.hash),'#'+hash);
   await f.waitForTimeout(700);const canvases=await f.locator('#root canvas').count();assert.ok(canvases>0);pass(channel+': C '+hash+' charts',canvases);
  }
  const controls=await f.locator('#root select').count();if(controls){const select=f.locator('#root select').first();const options=await select.locator('option').evaluateAll(xs=>xs.map(x=>x.value));if(options.length>1){await select.selectOption(options[1]);await f.waitForTimeout(200);pass(channel+': C model/period selector');}}
  await page.locator('a[href="/protected/d"]').first().click();f=await ready(page,'D');
  await f.locator('#d-share').fill('50');await f.locator('#d-share').dispatchEvent('input');await f.locator('#d-margin').fill('2');await f.locator('#d-margin').dispatchEvent('input');
  assert.equal(await f.locator('#d-profit').innerText(),'+77.75억 원');pass(channel+': D simulation formula');
  const retained=await f.evaluate(()=>{window.__offlineDocumentId=crypto.randomUUID();return window.__offlineDocumentId;});
  await context.setOffline(true);
  for(const event of ['focus','visibilitychange']){
   await page.evaluate(event=>(event==='focus'?window:document).dispatchEvent(new Event(event)),event);await page.waitForTimeout(250);
   assert.equal(await page.locator('.boost-header').count(),1);assert.equal(await f.evaluate(()=>window.__offlineDocumentId),retained);assert.equal(await f.locator('#d-share').inputValue(),'50');
  }
  await page.goBack();await ready(page,'C');await page.goForward();f=await ready(page,'D');assert.equal(await f.evaluate(()=>window.__offlineDocumentId),retained);assert.equal(await f.locator('#d-share').inputValue(),'50');pass(channel+': offline history preserves report and simulation');
  await context.setOffline(false);pass(channel+': offline focus/visibility preserve report and simulation');
  const failSession=route=>route.fulfill({status:500,contentType:'text/html',body:'fixture session failure'});await page.route('**/api/auth/session',failSession);
  for(const event of ['focus','visibilitychange']){
   // Fault injection needs a fresh verification, rather than the new success/backoff hint.
   // All original response, state-preservation and no-redirect assertions stay unchanged.
   await page.evaluate(()=>window.dispatchEvent(new Event('tw:session-change')));
   const response=page.waitForResponse(r=>new URL(r.url()).pathname==='/api/auth/session');await page.evaluate(event=>(event==='focus'?window:document).dispatchEvent(new Event(event)),event);await response;await page.waitForTimeout(80);
   assert.equal(await page.locator('.boost-header').count(),1);assert.equal(await f.evaluate(()=>window.__offlineDocumentId),retained);assert.equal(await f.locator('#d-share').inputValue(),'50');
  }
  await page.unroute('**/api/auth/session',failSession);pass(channel+': session 500 on focus/visibility preserves report and simulation');
  await page.locator('a[href="/protected/a"]').first().click();await ready(page,'A');await page.locator('a[href="/protected/d"]').first().click();f=await ready(page,'D');assert.equal(await f.locator('#d-share').inputValue(),'50');pass(channel+': revisit preserves simulation input');
  await page.evaluate(()=>{for(const p of ['b','c','d'])document.querySelector('a[href="/protected/'+p+'"]').click();});f=await ready(page,'D');pass(channel+': rapid navigation settles on final destination');
  const cdp=await context.newCDPSession(page);await cdp.send('HeapProfiler.enable');
  for(let cycle=0;cycle<15;cycle++){
   for(const part of ['A','B','C','D']){await page.locator('a[href="/protected/'+part.toLowerCase()+'"]').first().click();f=await ready(page,part);}
   if([4,9,14].includes(cycle)){await cdp.send('HeapProfiler.collectGarbage');const dom=await cdp.send('Memory.getDOMCounters');out.memory.push({channel,cycles:cycle+1,...dom,bootedScripts:await f.locator('body > script:not([id])').count()});}
  }pass(channel+': 60 repeated transitions complete');
  for(const width of [1920,1600,1366]){
   await page.setViewportSize({width,height:width===1920?1080:width===1600?900:768});
   for(const part of ['A','B','C','D']){await page.locator('a[href="/protected/'+part.toLowerCase()+'"]').first().click();f=await ready(page,part);await f.waitForTimeout(250);await page.screenshot({path:'.performance/'+channel+'-'+width+'-'+part+'.png'});assert.equal(await page.locator('iframe').count(),1);assert.equal(await f.evaluate(()=>document.documentElement.scrollWidth<=innerWidth),true);}
   pass(channel+': four reports at '+width);
  }
  await page.locator('a[href="/protected/account"]').click();await page.getByRole('heading',{name:'마이페이지 · 설정'}).waitFor();assert.equal(await page.locator('iframe').count(),0);pass(channel+': account page unmounts report');
  await page.getByRole('button',{name:'로그아웃',exact:true}).click();await page.waitForURL('**/auth/login');assert.equal((await context.request.get(base+'/api/dashboard-report')).status(),401);pass(channel+': logout clears authenticated report access');
  await login(page,base);await page.locator('a[href="/protected/a"]').first().click();await ready(page,'A');await page.locator('a[href="/protected/b"]').first().click();await ready(page,'B');
  await context.clearCookies();await page.goBack();await page.waitForURL('**/auth/login');assert.equal(await page.locator('iframe').count(),0);pass(channel+': history restore revalidates after another tab removes session');
  await login(page,base);await page.locator('a[href="/protected/a"]').first().click();await ready(page,'A');await context.clearCookies();await page.evaluate(()=>window.dispatchEvent(new Event('focus')));await page.waitForURL('**/auth/login');assert.equal(await page.locator('iframe').count(),0);pass(channel+': focus revalidates removed session');
  await page.goBack();await page.waitForURL('**/auth/login');assert.equal(await page.locator('.boost-header').count(),0);assert.equal(await page.locator('iframe').count(),0);pass(channel+': back after expired session cannot restore cached shell');
  await login(page,base,'admin');assert.ok(await page.locator('a[href="/protected/admin"]').count());pass(channel+': admin login and menu; member operations not tested');
  await page.getByRole('button',{name:'Logout',exact:true}).click();await page.waitForURL('**/auth/login');await login(page,base);assert.equal(await page.locator('a[href="/protected/admin"]').count(),0);pass(channel+': account switch isolates role');
  await browser.close();
 }
 fs.writeFileSync('.performance/regression.json',JSON.stringify(out,null,2));console.log('REGRESSION_COMPLETE',out.checks.length,'checks',out.errors.length,'page errors');
})().catch(e=>{out.failure=e.message;fs.writeFileSync('.performance/regression.json',JSON.stringify(out,null,2));console.error(e);process.exit(1)});
