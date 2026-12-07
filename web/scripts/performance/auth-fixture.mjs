// 로컬 프로덕션 비교 전용 Supabase Auth 프로토콜 fixture. 운영 인증·DB에 연결하지 않는다.
import http from 'node:http';
import crypto from 'node:crypto';
const counts = {};
const events = [];
const users = new Map();
let authFailure = 0;
let authDelay = 0;
const encode = o => Buffer.from(JSON.stringify(o)).toString('base64url');
function token(user) {
  const body = encode({alg:'HS256',typ:'JWT'})+'.'+encode({sub:user.id,email:user.email,role:'authenticated',aud:'authenticated',iat:Math.floor(Date.now()/1000),exp:Math.floor(Date.now()/1000)+3600});
  const t = body+'.'+crypto.createHmac('sha256','local-fixture-only-no-production-access').update(body).digest('base64url');
  users.set(t,user); return t;
}
http.createServer(async (req,res) => {
  const pathname = new URL(req.url,'http://localhost').pathname;
  const started=Date.now();
  res.once('finish',()=>{if(pathname.startsWith('/auth/')){events.push({method:req.method,path:pathname,start:started,durationMs:Date.now()-started,status:res.statusCode});if(events.length>20000)events.shift();}});
  counts[req.method+' '+pathname] = (counts[req.method+' '+pathname]||0)+1;
  res.setHeader('Content-Type','application/json');
  if (pathname==='/counts') return res.end(JSON.stringify(counts));
  if (pathname==='/events') return res.end(JSON.stringify(events));
  if (pathname==='/fixture/auth-delay') {authDelay=Math.max(0,Math.min(1000,Number(new URL(req.url,'http://localhost').searchParams.get('ms'))||0));return res.end(JSON.stringify({delayMs:authDelay}));}
  if (pathname==='/fixture/auth-failure') {
    authFailure=Number(new URL(req.url,'http://localhost').searchParams.get('status'))||0;
    return res.end(JSON.stringify({status:authFailure}));
  }
  if (pathname==='/auth/v1/token') {
    let body='';for await (const chunk of req) body+=chunk;
    const data=JSON.parse(body);
    if(data.password!=='FixtureOnly123!') {res.statusCode=400;return res.end(JSON.stringify({error:'invalid_grant',error_description:'Invalid login credentials'}));}
    const user={id:'00000000-0000-4000-8000-'+(data.email.startsWith('admin')?'000000000002':'000000000001'),email:data.email,aud:'authenticated',role:'authenticated',app_metadata:{provider:'email',role:data.email.startsWith('admin')?'admin':'user'},user_metadata:{},created_at:'2026-01-01T00:00:00Z'};
    return res.end(JSON.stringify({access_token:token(user),refresh_token:crypto.randomUUID(),expires_in:3600,token_type:'bearer',user}));
  }
  if(pathname==='/auth/v1/user') {
    if(authDelay)await new Promise(resolve=>setTimeout(resolve,authDelay));
    if(authFailure){res.statusCode=authFailure;return res.end(JSON.stringify({message:'Fixture auth provider failure',code:'unexpected_failure'}));}
    const user=users.get((req.headers.authorization||'').replace('Bearer ',''));
    if(!user)res.statusCode=401;
    return res.end(JSON.stringify(user||{message:'Invalid JWT'}));
  }
  if(pathname==='/auth/v1/logout') {users.delete((req.headers.authorization||'').replace('Bearer ',''));res.statusCode=204;return res.end();}
  res.statusCode=404;res.end(JSON.stringify({message:'Fixture endpoint not implemented'}));
}).listen(4319,'127.0.0.1',()=>console.log('LOCAL_AUTH_FIXTURE_READY 4319'));
