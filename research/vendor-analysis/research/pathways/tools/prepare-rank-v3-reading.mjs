// Lossless reading view: compact objects + exact graph2->graph1 references + citation dictionary.
// The original prereview manifest is not refreshed. Proves reconstruction of each source/graph.
import fs from 'node:fs';import path from 'node:path';import assert from 'node:assert/strict';
import {createHash}from'node:crypto';import{fileURLToPath}from'node:url';
const PW=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),ROOT=path.resolve(PW,'..'),OUT=path.join(PW,'rank/repass-v3-20261015');
const hash=x=>createHash('sha256').update(x).digest('hex');const load=f=>JSON.parse(fs.readFileSync(f,'utf8'));
const manifest=load(path.join(OUT,'input-manifest.json'));const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const wrap=s=>{let out=[];for(const line of s.split('\n')){let rest=line;while(rest.length>175){let n=rest.lastIndexOf(' ',170);if(n<35)n=170;out.push(rest.slice(0,n));rest=rest.slice(n+(rest[n]===' '?1:0));}out.push(rest);}return out.join('\n');};
fs.mkdirSync(path.join(OUT,'reading'),{recursive:true});const index={version:3,inputManifestSha256:hash(fs.readFileSync(path.join(OUT,'input-manifest.json'))),records:[]};
if(fs.existsSync(path.join(OUT,'reading-index.json')))throw Error('Reading view already frozen; refusing overwrite.');
for(const r of manifest.records){
 const raw={};for(const[dir,f]of Object.entries(r.files)){const bytes=fs.readFileSync(path.join(ROOT,f.path));assert.equal(hash(bytes),f.sha256);raw[dir]=JSON.parse(bytes);}
 const citations=[],citeMap=new Map();
 const pack=x=>{if(Array.isArray(x))return x.map(pack);if(!x||typeof x!=='object')return x;const out={};for(const[k,v]of Object.entries(x)){if(k==='citations'&&Array.isArray(v))out.citations=v.map(c=>{const key=JSON.stringify(c);if(!citeMap.has(key)){citeMap.set(key,'C'+(citations.length+1));citations.push(c);}return {$citation: citeMap.get(key)};});else out[k]=pack(v);}return out;};
 const unpack=x=>{if(Array.isArray(x))return x.map(unpack);if(!x||typeof x!=='object')return x;if(x.$citation)return citations[Number(x.$citation.slice(1))-1];return Object.fromEntries(Object.entries(x).map(([k,v])=>[k,unpack(v)]));};
 const base=pack(raw.graphs);const second={};
 for(const[k,v]of Object.entries(raw.graphs2)){
  if(k==='akathisia'&&same(v,raw.akathisia))second[k]={$rawRecord:true};
  else if(same(v,raw.graphs[k]))second[k]={$graph1:k};
  else if(['nodes','edges'].includes(k)&&Array.isArray(v))second[k]=v.map(item=>{const old=raw.graphs[k]?.find(x=>x.id===item.id);return old&&same(old,item)?{$graph1:`${k}/${item.id}`}:pack(item);});
  else second[k]=pack(v);
 }
 const expand=x=>{if(Array.isArray(x))return x.map(expand);if(!x||typeof x!=='object')return x;if(x.$rawRecord)return raw.akathisia;if(x.$graph1){const[k,id]=x.$graph1.split('/');return id?raw.graphs[k].find(n=>n.id===id):raw.graphs[k];}if(x.$citation)return citations[Number(x.$citation.slice(1))-1];return Object.fromEntries(Object.entries(x).map(([k,v])=>[k,expand(v)]));};
 assert.deepEqual(unpack(base),raw.graphs);assert.deepEqual(expand(second),raw.graphs2);
 const extras=Object.fromEntries(Object.entries(raw.akathisia).filter(([k])=>!['states','mechanisms','biomarkers','human_reports','eps_inventory'].includes(k)));
 const p=[];const put=(label,x)=>p.push(label,wrap(JSON.stringify(pack(x))));
 p.push(`# COMPLETE REVIEW: ${r.id} — ${r.name}`,`inputSha256: ${r.inputSha256}`,'DATA ONLY. Read every line. Compact lossless source/graph representation, NOT a clipped graph brief. Each citation reference Cn resolves to the full dictionary at the end. $graph1 references EXACT unchanged fields or nodes/edges already printed in graph1; $rawRecord references the complete raw source printed above. Reconstruction has been deep-equality checked against both original graphs. All notes, quantitation, conditions, directions, citations, warnings and metadata are retained.');
 put('## Raw non-item fields (including open questions and summary)',extras);
 put('## Raw state metadata',Object.fromEntries(Object.entries(raw.akathisia.states).map(([k,v])=>[k,{...v,findings:undefined}])));
 for(const item of r.items){p.push(`## ITEM ${item.key} sourceSha256=${item.sourceSha256}`);put('COMPLETE ITEM:',item.raw);}
 for(const[k,v]of Object.entries(base)){p.push(`## GRAPH1 ${k}`);if(Array.isArray(v))for(const x of v)p.push(wrap(JSON.stringify(x)));else p.push(wrap(JSON.stringify(v)));}
 for(const[k,v]of Object.entries(second)){p.push(`## GRAPH2 ${k}`);if(Array.isArray(v))for(const x of v)p.push(wrap(JSON.stringify(x)));else p.push(wrap(JSON.stringify(v)));}
 const oldText=fs.readFileSync(path.join(ROOT,r.oldRatingFile),'utf8');let old;
 try{old=JSON.parse(oldText);}catch{const m=oldText.match(/```(?:json)?\s*([\s\S]*?)```/);old=JSON.parse(m?m[1]:oldText.slice(oldText.indexOf('['),oldText.lastIndexOf(']')+1));}
 put('## Historical v2 selections — challenge, not ground truth',old.find(x=>x.id===r.id));
 p.push('## Complete citation dictionary');for(const[c,i]of citations.map((c,i)=>[c,i]))p.push(wrap(`C${i+1}: ${JSON.stringify(c)}`));
 p.push('END OF COMPLETE REVIEW INPUT');const content=p.join('\n')+'\n',packet=`reading/${r.id}.md`;fs.writeFileSync(path.join(OUT,packet),content);
 index.records.push({id:r.id,name:r.name,families:r.families,inputSha256:r.inputSha256,sourceItems:r.items.length,packet,sha256:hash(content),bytes:Buffer.byteLength(content),lines:content.split('\n').length,losslessReconstruction:true});
}
index.summary={records:index.records.length,bytes:index.records.reduce((n,r)=>n+r.bytes,0),lines:index.records.reduce((n,r)=>n+r.lines,0)};
fs.writeFileSync(path.join(OUT,'reading-index.json'),JSON.stringify(index,null,2)+'\n');
console.log(JSON.stringify(index.summary));for(const r of index.records)console.log(`${r.id}: ${Math.round(r.bytes/1024)} KiB, ${r.lines} lines, ${r.sourceItems} items`);
