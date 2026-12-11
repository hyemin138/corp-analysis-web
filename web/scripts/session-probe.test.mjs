import test from 'node:test';
import assert from 'node:assert/strict';
import { createSessionProbe } from '../lib/auth/session-probe.ts';
import { safeReturnPath } from '../lib/auth/return-path.ts';
import { authFailureStatus } from '../lib/auth/failure-status.mjs';

test('concurrent callers share one request and healthy focus bursts use a 30s UX hint', async () => {
 let calls=0,clock=1000,finish;const p=createSessionProbe(()=>{calls++;return new Promise(r=>finish=r)},()=>clock);
 const a=p.check(),b=p.check();assert.equal(a,b);assert.equal(calls,1);finish(new Response(null,{status:204}));await a;
 for(let i=0;i<20;i++)assert.equal((await p.check()).cached,true);assert.equal(calls,1);
 clock+=30001;const c=p.check();finish(new Response(null,{status:204}));await c;assert.equal(calls,2);
});
test('hidden tabs make no request and expiry hints bypass the success TTL', async()=>{
 let calls=0;const p=createSessionProbe(async()=>{calls++;return new Response(null,{status:204,headers:{'x-session-expires-at':'3'}})},()=>1000);
 await p.check({visible:false});assert.equal(calls,0);await p.check();await p.check();assert.equal(calls,2);
});
for(const status of [401,403])test(`${status} never grants success or loops before explicit invalidation`,async()=>{
 let calls=0;const p=createSessionProbe(async()=>{calls++;return new Response(null,{status})});
 assert.equal((await p.check()).status,status);await p.check({force:true});assert.equal(calls,1);p.invalidate();await p.check();assert.equal(calls,2);
});
for(const retry of ['12','Thu, 01 Jan 1970 00:00:20 GMT'])test(`429 respects Retry-After ${retry} and has no automatic retry`,async()=>{
 let clock=1000,calls=0;const p=createSessionProbe(async()=>{calls++;return new Response(null,{status:429,headers:{'Retry-After':retry}})},()=>clock);
 const result=await p.check();assert.equal(result.status,429);for(let i=0;i<20;i++)await p.check({force:true});assert.equal(calls,1);
 clock=result.retryAt;await p.check();assert.equal(calls,2);
});
for(const status of [429,500,503])test(`${status} without Retry-After backs off, preserves state and recovers`,async()=>{
 let clock=0,calls=0;const p=createSessionProbe(async()=>new Response(null,{status:++calls===1?status:204}),()=>clock);
 const first=await p.check();assert.equal(first.status,status);assert.equal(first.retryAt,2000);await p.check();assert.equal(calls,1);
 clock=2000;assert.equal((await p.check()).status,204);
});
test('network failures and timeout preserve state with a bounded retry gate',async()=>{
 const p=createSessionProbe(async()=>{throw Error('offline')},()=>1000);assert.equal((await p.check()).status,503);assert.equal((await p.check()).retryAt,3000);
});
test('a stalled transport is aborted after five seconds without an automatic retry',async(t)=>{
 t.mock.timers.enable({apis:['setTimeout']});let calls=0;
 const p=createSessionProbe((_url,options)=>{calls++;return new Promise((_resolve,reject)=>options.signal.addEventListener('abort',()=>reject(new Error('aborted'))))},()=>1000);
 const pending=p.check();t.mock.timers.tick(5001);assert.equal((await pending).status,503);assert.equal(calls,1);t.mock.timers.reset();
});
test('invalidation prevents an old account request from publishing success',async()=>{
 let finish;const p=createSessionProbe(()=>new Promise(r=>finish=r));const pending=p.check();p.invalidate();finish(new Response(null,{status:204}));assert.equal((await pending).status,0);
});
test('a changed server identity/role version is detected without authorizing from the hint',async()=>{
 let id='user';const p=createSessionProbe(async()=>new Response(null,{status:204,headers:{'x-session-version':id}}));await p.check();id='admin';assert.equal((await p.check({force:true})).changed,true);p.invalidate();assert.equal((await p.check()).changed,false);
});
test('login return paths are a strict internal allowlist',()=>{
 for(const value of ['https://evil.test','//evil.test','/protected/a?next=https://evil.test','/api/dashboard-report/pdf','/protected/a/../admin','/\\evil','%2f%2fevil',{},null])assert.equal(safeReturnPath(value),'/protected/executive');
 for(const value of ['/protected/a','/protected/b','/protected/c','/protected/d','/protected/executive'])assert.equal(safeReturnPath(value),value);
});
test('the first verified identity is compared to the server-rendered identity hint',async()=>{
 const p=createSessionProbe(async()=>new Response(null,{status:204,headers:{'x-session-version':'new-account'}}));p.seedVersion('old-account');assert.equal((await p.check()).changed,true);
});
test('bad JWT403 requires login, true403 stays forbidden, and transient errors stay temporary',()=>{
 assert.equal(authFailureStatus({status:403,code:'bad_jwt'}),401);assert.equal(authFailureStatus({status:403,code:'session_not_found'}),401);assert.equal(authFailureStatus({status:403,code:'forbidden'}),403);assert.equal(authFailureStatus({status:429}),429);assert.equal(authFailureStatus({status:500}),503);
});
