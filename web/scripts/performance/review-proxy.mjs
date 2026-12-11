import http from 'node:http';
const data=ids=>ids.map((id,j)=>({id,label:id,unit:'fixture',observations:Array.from({length:365},(_,i)=>({date:new Date(Date.UTC(2025,11,8+i)).toISOString().slice(0,10),value:100+j*10+i/10}))}));
for(const [front,back] of [[4330,4320],[4332,4322],[4333,4323],[4331,4321]])http.createServer(async(req,res)=>{
 if(req.url.startsWith('/api/market/')){await new Promise(r=>setTimeout(r,150));const k=req.url.split('/').pop();res.writeHead(200,{'content-type':'application/json','cache-control':'no-store'});return res.end(JSON.stringify({success:true,data:{series:data(k==='oil'?['RWTC','RBRTE']:k==='freight'?['KCCI','KUWI','KUEI','KNEI']:['EXIM_USDKRW'])},source:'local fixture',fetchedAt:'2026-12-11',error:null}));}
 const upstream=http.request({hostname:'127.0.0.1',port:back,path:req.url,method:req.method,headers:req.headers},r=>{res.writeHead(r.statusCode,r.headers);r.pipe(res)});
 upstream.on('error',()=>{res.writeHead(502);res.end('Local test server unavailable')});req.pipe(upstream);
}).listen(front,'127.0.0.1',()=>console.log('LOCAL_REVIEW_PROXY',front,back));
