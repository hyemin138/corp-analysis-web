import fs from 'node:fs';import path from 'node:path';import {pathToFileURL} from 'node:url';import assert from 'node:assert/strict';
const {chromium}=await import(pathToFileURL(path.resolve('.performance/tools/node_modules/playwright/index.mjs')));
const rows=[];const b=await chromium.launch({channel:'chrome',headless:true});
try{for(const [version,port] of [['phase2',4333],['review',4331]]){
 const c=await b.newContext();const p=await c.newPage();let probes=0;const stages=[];
 p.on('request',r=>{if(new URL(r.url()).pathname==='/api/auth/session')probes++});
 const events=async()=>await(await c.request.get('http://127.0.0.1:4319/events')).json();let start=(await events()).length;
 const record=async name=>{await p.waitForTimeout(200);const e=await events();stages.push({name,sessionAPI:probes,authRequests:e.length-start,userRequests:e.slice(start).filter(x=>x.path==='/auth/v1/user').length});start=e.length;probes=0};
 await p.goto('http://127.0.0.1:'+port+'/auth/login');await p.locator('[name=email]').fill('counts@fixture.local');await p.locator('[name=password]').fill('FixtureOnly123!');await p.locator('button[type=submit]').click();await p.waitForURL('**/protected/executive');await record('login');
 await p.locator('a[href="/protected/a"]').first().click();await p.waitForSelector('iframe');await p.waitForTimeout(500);await record('initial analysis entry');
 await p.locator('a[href="/protected/b"]').first().click();await p.waitForURL('**/protected/b');await record('A to B navigation');
 for(let i=0;i<10;i++){await p.evaluate(()=>{window.dispatchEvent(new Event('focus'));document.dispatchEvent(new Event('visibilitychange'))});await p.waitForTimeout(80)}await record('20 focus/visibility events');
 rows.push({version,stages});await c.close();
}assert.ok(rows[1].stages.at(-1).sessionAPI<=1);assert.ok(rows[1].stages.at(-1).userRequests<rows[0].stages.at(-1).userRequests);}finally{await b.close();fs.writeFileSync('.performance/review-session-counts.json',JSON.stringify(rows,null,2));}console.log(JSON.stringify(rows));
