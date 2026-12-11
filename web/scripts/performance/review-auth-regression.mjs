import fs from 'node:fs';
import assert from 'node:assert/strict';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(path.resolve('.performance/tools/node_modules/playwright/index.mjs')));
const base='http://127.0.0.1:4321',fixture='http://127.0.0.1:4319';
const out={date:new Date().toISOString(),checks:[],counts:[],errors:[]};
const control=async uri=>{const r=await fetch(fixture+uri);assert.equal(r.status,200);return r.json()};
async function login(p,url=base){await p.goto(url+'/auth/login');await p.locator('[name=email]').fill('user@fixture.local');await p.locator('[name=password]').fill('FixtureOnly123!');await p.locator('button[type=submit]').click();await p.waitForURL('**/protected/executive');}
async function report(p){await p.locator('a[href="/protected/a"]').first().click();await p.waitForSelector('iframe');const f=await p.waitForEvent('framenavigated',{predicate:f=>f.url().includes('/api/dashboard-report'),timeout:1000}).catch(()=>p.frames().find(f=>f.url().includes('/api/dashboard-report')));assert.ok(f);await f.waitForLoadState('load');return f;}
async function reportFrame(p){for(let i=0;i<200;i++){const f=p.frames().find(f=>f.url().includes('/api/dashboard-report'));if(f)return f;await p.waitForTimeout(10)}throw Error('Report not initialized after login')}
const reveal=async el=>el.evaluate(x=>{for(let n=x;n;n=n.parentElement)if(n.tagName==='DETAILS')n.open=true;x.scrollIntoView({block:'center'})});
function pass(channel,name,detail){out.checks.push({channel,name,status:'PASS',detail});console.log('PASS',channel,name);fs.writeFileSync('.performance/review-auth-regression.json',JSON.stringify(out,null,2));}
for(const channel of ['chrome','msedge']){
 const b=await chromium.launch({channel,headless:true});const ctx=await b.newContext({viewport:{width:1600,height:900},acceptDownloads:true});const p=await ctx.newPage();p.on('pageerror',e=>out.errors.push({channel,error:e.message}));
 await p.route('**/api/market/*',r=>r.fulfill({status:502,contentType:'application/json',body:'{"success":false,"error":"fixture"}'}));
 try{
  for(const status of [401]){const r=await ctx.request.get(base+'/api/dashboard-report/pdf');assert.equal(r.status(),status);assert.equal((await r.json()).error,'AUTH_REQUIRED');pass(channel,'unauthenticated PDF keeps API401');}
  await login(p);let f=await report(p);
  const pdf=await ctx.request.get(base+'/api/dashboard-report/pdf');assert.equal(pdf.status(),200);assert.equal(pdf.headers()['content-type'],'application/pdf');pass(channel,'normal PDF authorization and MIME');
  for(const status of [401,403,429,500]){
   await control('/fixture/auth-failure?status='+status+'&retryAfter=2');
   const r=await ctx.request.get(base+'/api/auth/session');assert.equal(r.status(),status===500?503:status);if(status===429)assert.equal(r.headers()['retry-after'],'2');
   const q=await ctx.request.get(base+'/api/dashboard-report/pdf');assert.equal(q.status(),status===500?503:status);
   await control('/fixture/auth-failure?status=0');assert.equal((await ctx.request.get(base+'/api/auth/session')).status(),204);
   pass(channel,'Auth '+status+' classified without deleting valid cookies');
  }
  const download=f.locator('#tgl-page-A [data-tgl-report][download]').first();await reveal(download);
  const authCookie=(await ctx.cookies()).find(x=>x.name==='sb-127-auth-token');assert.ok(authCookie);
  const savedSession=JSON.parse(Buffer.from(authCookie.value.slice(7),'base64url').toString());
  savedSession.expires_at=Math.floor(Date.now()/1000)-10;
  await ctx.addCookies([{...authCookie,value:'base64-'+Buffer.from(JSON.stringify(savedSession)).toString('base64url')}]);
  await control('/fixture/auth-failure?status=429&retryAfter=2');assert.equal((await ctx.request.get(base+'/api/dashboard-report/pdf')).status(),429);assert.ok((await ctx.cookies()).some(x=>x.name===authCookie.name));
  await control('/fixture/auth-failure?status=0');assert.equal((await ctx.request.get(base+'/api/dashboard-report/pdf')).status(),200);pass(channel,'expired refresh429 preserves cookies and recovers to authorized PDF');
  for(const failure of ['500','delay']){
   const fresh=(await ctx.cookies()).find(x=>x.name===authCookie.name);const session=JSON.parse(Buffer.from(fresh.value.slice(7),'base64url'));session.expires_at=Math.floor(Date.now()/1000)-10;
   await ctx.addCookies([{...fresh,value:'base64-'+Buffer.from(JSON.stringify(session)).toString('base64url')}]);
   await control(failure==='500'?'/fixture/auth-failure?status=500':'/fixture/auth-delay?ms=8000');const before=await control('/counts');const started=Date.now();const failed=await ctx.request.get(base+'/api/auth/session',{timeout:12000});const elapsed=Date.now()-started;const after=await control('/counts');assert.equal(failed.status(),503);assert.ok(elapsed<7000);assert.ok((after['POST /auth/v1/token']||0)-(before['POST /auth/v1/token']||0)<=1);assert.ok((await ctx.cookies()).some(x=>x.name===authCookie.name));
   await control('/fixture/auth-failure?status=0');await control('/fixture/auth-delay?ms=0');assert.equal((await ctx.request.get(base+'/api/dashboard-report/pdf')).status(),200);pass(channel,'expired refresh '+failure+' bounded to one upstream attempt and request deadline');
  }
  await p.route('**/api/dashboard-report/pdf',r=>r.fulfill({status:401,contentType:'application/json',body:'{"error":"AUTH_REQUIRED"}'}));
  await download.click();await f.getByRole('alert').filter({hasText:'다시 로그인'}).waitFor();assert.equal(await f.locator('#tw-pdf-error a').getAttribute('href'),'/auth/login?next=/protected/a');pass(channel,'download401 is an accessible re-login notice, not a fake PDF');
  await p.unroute('**/api/dashboard-report/pdf');
  const [saved]=await Promise.all([p.waitForEvent('download'),download.click()]);const stream=await saved.createReadStream();let bytes=0;for await(const chunk of stream)bytes+=chunk.length;assert.ok(bytes>1000000);pass(channel,'download recovery preserves actual PDF bytes');
  await p.route('**/api/dashboard-report/pdf',r=>r.abort('connectionfailed'));await download.click();await f.getByRole('alert').filter({hasText:'네트워크'}).waitFor();assert.equal(new URL(p.url()).pathname,'/protected/a');pass(channel,'download network failure retains report and login state');await p.unroute('**/api/dashboard-report/pdf');
  await p.evaluate(()=>window.dispatchEvent(new Event('tw:session-change')));let requests=0;const count=r=>{if(new URL(r.url()).pathname==='/api/auth/session')requests++};p.on('request',count);await control('/fixture/reset-counts');
  for(let i=0;i<10;i++){await p.evaluate(()=>{window.dispatchEvent(new Event('focus'));document.dispatchEvent(new Event('visibilitychange'))});await p.waitForTimeout(80)}
  await p.waitForTimeout(250);assert.equal(requests,1);const counts=await control('/counts');assert.equal(counts['GET /auth/v1/user'],1);out.counts.push({channel,phase:'review',events:20,sessionRequests:requests,supabaseUserRequests:counts['GET /auth/v1/user']});pass(channel,'20 focus/visibility events share 1 session and 1 Supabase request');p.off('request',count);
  await p.evaluate(()=>{Object.defineProperty(document,'hidden',{configurable:true,get:()=>true});window.dispatchEvent(new Event('tw:session-change'))});let hidden=0;const h=r=>{if(r.url().includes('/api/auth/session'))hidden++};p.on('request',h);await p.evaluate(()=>window.dispatchEvent(new Event('focus')));await p.waitForTimeout(150);assert.equal(hidden,0);await p.evaluate(()=>delete document.hidden);p.off('request',h);pass(channel,'hidden tab makes no session request');
  for(const status of [429,500]){
   let attempts=0;await p.route('**/api/auth/session',r=>{attempts++;return r.fulfill({status,headers:status===429?{'Retry-After':'2'}:{}})});
   await p.evaluate(()=>window.dispatchEvent(new Event('tw:session-change')));
   for(let i=0;i<8;i++){await p.evaluate(()=>window.dispatchEvent(new Event('focus')));await p.waitForTimeout(90)}
   assert.equal(attempts,1);assert.equal(new URL(p.url()).pathname,'/protected/a');await p.unroute('**/api/auth/session');await p.waitForTimeout(2100);await p.evaluate(()=>window.dispatchEvent(new Event('focus')));await p.waitForTimeout(200);assert.equal(new URL(p.url()).pathname,'/protected/a');pass(channel,'client '+status+' backoff, no logout/retry loop, explicit recovery');
  }
  await control('/fixture/auth-delay?ms=8000');const timed=await ctx.request.get(base+'/api/auth/session',{timeout:15000});assert.equal(timed.status(),503);await control('/fixture/auth-delay?ms=0');assert.equal((await ctx.request.get(base+'/api/auth/session')).status(),204);pass(channel,'Auth timeout is temporary503 and cookies recover');
  await control('/fixture/next-expiry?seconds=30');const refreshCtx=await b.newContext();const rp=await refreshCtx.newPage();await rp.route('**/api/market/*',r=>r.fulfill({status:502,contentType:'application/json',body:'{"success":false,"error":"fixture"}'}));await login(rp);assert.equal((await refreshCtx.request.get(base+'/api/dashboard-report/pdf')).status(),200);await refreshCtx.close();await control('/fixture/next-expiry?seconds=3600');pass(channel,'PDF remains protected and available across SDK token refresh');
  await ctx.clearCookies();const expired=await ctx.newPage();await expired.goto(base+'/api/dashboard-report/pdf');await expired.getByRole('heading',{name:'PDF 접근 안내'}).waitFor();assert.ok((await expired.locator('body').innerText()).includes('다시 로그인'));pass(channel,'expired PDF new tab explains401');
  await expired.getByRole('link',{name:'다시 로그인하고 보고서로 돌아가기'}).click();await expired.locator('[name=email]').fill('user@fixture.local');await expired.locator('[name=password]').fill('FixtureOnly123!');await expired.locator('button[type=submit]').click();await expired.waitForURL('**/protected/a');await expired.waitForSelector('iframe');const reopened=await reportFrame(expired);await reopened.waitForLoadState('load');await reopened.waitForSelector('#tgl-page-A:not([hidden])');assert.equal((await ctx.request.get(base+'/api/dashboard-report/pdf')).status(),200);pass(channel,'re-login returns to the allowlisted report and PDF works');await expired.close();
  await p.goto(base+'/auth/login?next=https://evil.example');await p.locator('[name=email]').fill('user@fixture.local');await p.locator('[name=password]').fill('FixtureOnly123!');await p.locator('button[type=submit]').click();await p.waitForURL('**/protected/executive');pass(channel,'untrusted login return URL cannot redirect externally');
  await report(p);
  await control('/fixture/role?role=admin');await p.evaluate(()=>{window.dispatchEvent(new Event('tw:supabase-auth'));window.dispatchEvent(new Event('focus'))});await p.locator('.boost-account-id').filter({hasText:'관리자'}).waitFor();pass(channel,'server-verified role change invalidates hint and refreshes shell');
  await control('/fixture/role');
  await p.evaluate(()=>{window.dispatchEvent(new Event('tw:supabase-auth'));window.dispatchEvent(new Event('focus'))});await p.locator('.boost-account-id').filter({hasText:'사용자'}).waitFor();
  let forbidden=0;await p.route('**/api/auth/session',r=>{forbidden++;return r.fulfill({status:403})});await p.evaluate(()=>window.dispatchEvent(new Event('tw:session-change')));for(let i=0;i<6;i++){await p.evaluate(()=>window.dispatchEvent(new Event('focus')));await p.waitForTimeout(100)}assert.equal(forbidden,1);await p.unroute('**/api/auth/session');pass(channel,'403 refresh happens once without resetting the no-retry gate');
 }finally{await control('/fixture/auth-failure?status=0');await control('/fixture/auth-delay?ms=0');await control('/fixture/role');await b.close();}
}
assert.equal(out.errors.length,0);fs.writeFileSync('.performance/review-auth-regression.json',JSON.stringify(out,null,2));console.log('REVIEW_AUTH_COMPLETE',out.checks.length);
