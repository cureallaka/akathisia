// Lightweight event-driven wait for a COMPLETE materialized reviewer file.
// No polling, model requests, child processes, classification, fingerprint refresh or file writes.
import fs from 'node:fs';import path from 'node:path';import{fileURLToPath}from'node:url';
const PW=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),OUT=path.join(PW,'rank/repass-v3-20261015');
const batches=process.argv.slice(2);if(!batches.length||batches.some(b=>!/^B\d{2}$/.test(b)))throw Error('Supply exact batch IDs to await');
const assignments=JSON.parse(fs.readFileSync(path.join(OUT,'assignments.json'),'utf8')).batches;
const manifest=JSON.parse(fs.readFileSync(path.join(OUT,'input-manifest.json'),'utf8'));
const expected=new Map(batches.map(id=>{const b=assignments.find(b=>b.id===id);if(!b)throw Error('Unknown batch '+id);return[id,b];}));
const dir=path.join(OUT,'reviews');let settled=false;
const eq=(a,b)=>JSON.stringify([...a].sort())===JSON.stringify([...b].sort());
const finish=(file,review)=>{if(settled)return;settled=true;watcher.close();clearTimeout(timer);console.log(JSON.stringify({status:'complete-file-observed',file,batch:review.batch,records:review.records.length,items:review.records.reduce((n,r)=>n+r.items.length,0)}));};
function check(){
 for(const[id,batch]of expected){const file=path.join(dir,id+'.json');if(!fs.existsSync(file))continue;let r;try{r=JSON.parse(fs.readFileSync(file,'utf8'));}catch{continue;}
  if(r.version!==3||r.batch!==id||!Array.isArray(r.records)||!eq(r.records.map(r=>r.id),batch.records))continue;
  if(r.records.every(record=>{const source=manifest.records.find(s=>s.id===record.id);return source&&Array.isArray(record.items)&&eq(record.items.map(i=>i.key),source.items.map(i=>i.key));}))return finish(file,r);
 }
}
const watcher=fs.watch(dir,(_event,name)=>{if(!name||batches.some(b=>String(name)===b+'.json'))check();});
const timer=setTimeout(()=>{if(settled)return;watcher.close();console.error('Timed out waiting for a materialized review; inspect the interrupted reviewer, never count partial drafts.');process.exitCode=1;},45*60*1000);
console.log('Event-driven wait only: '+batches.join(', ')+' (no extra agents or polling).');check();
