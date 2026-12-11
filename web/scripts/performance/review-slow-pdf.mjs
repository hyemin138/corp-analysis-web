// TCP pacing is intentional: CDP throttling does not constrain native downloads reliably.
import http from 'node:http';import fs from 'node:fs';import crypto from 'node:crypto';import assert from 'node:assert/strict';import path from 'node:path';import {pathToFileURL} from 'node:url';
const {chromium}=await import(pathToFileURL(path.resolve('.performance/tools/node_modules/playwright/index.mjs')));
const original=fs.readFileSync('web/features/dashboard/report/report.html','utf8');const expected=crypto.createHash('sha256').update(Buffer.from(original.match(/<script id="tgl-research-pdf"[^>]*>([\s\S]*?)<\/script>/)[1].trim(),'base64')).digest('hex');
const server=http.createServer((req,res)=>{
 const upstream=http.request({hostname:'127.0.0.1',port:4321,path:req.url,method:req.method,headers:req.headers},r=>{
  if(req.url.startsWith('/api/dashboard-report/pdf')&&r.statusCode===200){
   const chunks=[];r.on('data',x=>chunks.push(x));r.on('end',()=>{const bytes=Buffer.concat(chunks);res.writeHead(200,r.headers);let offset=0;const width=15625;
    const timer=setInterval(()=>{if(res.destroyed){clearInterval(timer);return;}res.write(bytes.subarray(offset,offset+width));offset+=width;if(offset>=bytes.length){clearInterval(timer);res.end();}},125);res.on('close',()=>clearInterval(timer));
   });
  }else{res.writeHead(r.statusCode,r.headers);r.pipe(res)}
 });upstream.on('error',()=>{res.writeHead(502);res.end('Local test proxy unavailable')});req.pipe(upstream);
});await new Promise(r=>server.listen(4344,'127.0.0.1',r));const out=[];
try{for(const channel of ['chrome','msedge']){
 const b=await chromium.launch({channel,headless:true});try{const c=await b.newContext({acceptDownloads:true});const p=await c.newPage();await p.route('**/api/market/*',r=>r.fulfill({status:502,contentType:'application/json',body:'{"success":false,"error":"fixture"}'}));
 await p.goto('http://127.0.0.1:4344/auth/login');await p.locator('[name=email]').fill('slowpdf@fixture.local');await p.locator('[name=password]').fill('FixtureOnly123!');await p.locator('button[type=submit]').click();await p.waitForURL('**/protected/executive');await p.locator('a[href="/protected/a"]').first().click();await p.waitForSelector('iframe');
 let f;for(let i=0;i<100;i++){f=p.frames().find(f=>f.url().includes('/api/dashboard-report'));if(f)break;await p.waitForTimeout(20)}await f.waitForLoadState('load');const link=f.locator('#tgl-page-A [data-tgl-report][download]').first();await link.evaluate(x=>{for(let d=x.parentElement;d;d=d.parentElement)if(d.tagName==='DETAILS')d.open=true});
 const start=Date.now();const [download]=await Promise.all([p.waitForEvent('download',{timeout:45000}),link.click()]);const stream=await download.createReadStream();const chunks=[];for await(const x of stream)chunks.push(x);const bytes=Buffer.concat(chunks);const ms=Date.now()-start;assert.ok(ms>15000);assert.equal(crypto.createHash('sha256').update(bytes).digest('hex'),expected);out.push({channel,rateMbps:1,elapsedMs:ms,bytes:bytes.length,sha256:expected,status:'PASS'});
 }finally{await b.close()}
}}finally{await new Promise(r=>server.close(r));fs.writeFileSync('.performance/review-slow-pdf.json',JSON.stringify(out,null,2));}console.log(JSON.stringify(out));
