// Minimal loopback static preview of the ACTUAL vendor-analysis directory (not DSH GUI).
// Start only after checking ownership/free port: node pathways/tools/serve-rank-v3-preview.mjs
import http from 'node:http';import fs from 'node:fs';import fsp from 'node:fs/promises';import path from 'node:path';import{fileURLToPath}from'node:url';
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const PORT=Number(process.argv[2]||8765);if(!Number.isSafeInteger(PORT)||PORT<1024||PORT>65535)throw Error('Invalid preview port');
const types={'.html':'text/html; charset=utf-8','.js':'text/javascript; charset=utf-8','.mjs':'text/javascript; charset=utf-8','.json':'application/json; charset=utf-8','.md':'text/plain; charset=utf-8','.txt':'text/plain; charset=utf-8','.css':'text/css; charset=utf-8','.png':'image/png','.jpg':'image/jpeg','.svg':'image/svg+xml'};
const server=http.createServer(async(req,res)=>{
 try{
  if(!['GET','HEAD'].includes(req.method)){res.writeHead(405,{'Allow':'GET, HEAD'});res.end();return;}
  const url=new URL(req.url,'http://127.0.0.1:'+PORT);const decoded=decodeURIComponent(url.pathname);if(decoded.includes('\0'))throw Error('Invalid path');
  const relative=decoded.replace(/^\/+/, '')||'akathisia-rank.html';let filename=path.resolve(ROOT,relative);
  let rel=path.relative(ROOT,filename);if(rel.startsWith('..')||path.isAbsolute(rel)){res.writeHead(403);res.end();return;}
  let stat=await fsp.stat(filename);if(stat.isDirectory()){filename=path.join(filename,'index.html');stat=await fsp.stat(filename);}
  if(!stat.isFile())throw Error('Not a file');const real=await fsp.realpath(filename);rel=path.relative(await fsp.realpath(ROOT),real);if(rel.startsWith('..')||path.isAbsolute(rel)){res.writeHead(403);res.end();return;}
  res.writeHead(200,{'Content-Type':types[path.extname(filename).toLowerCase()]||'application/octet-stream','Content-Length':stat.size,'Cache-Control':'no-store','X-Content-Type-Options':'nosniff'});
  if(req.method==='HEAD'){res.end();return;}const stream=fs.createReadStream(filename);stream.on('error',()=>res.destroy());stream.pipe(res);
 }catch(error){res.writeHead(error.code==='ENOENT'?404:400,{'Content-Type':'text/plain; charset=utf-8'});res.end(error.code==='ENOENT'?'Not found':'Invalid request');}
});
server.on('error',error=>{console.error('Preview failed; never replace another process: '+error.message);process.exitCode=1;});
server.listen(PORT,'127.0.0.1',()=>console.log(`Serving actual root ${ROOT}\nRanking URL http://127.0.0.1:${PORT}/akathisia-rank.html\nPID ${process.pid}; loopback only; no-store.`));
for(const signal of ['SIGINT','SIGTERM'])process.on(signal,()=>server.close(()=>process.exit(0)));
