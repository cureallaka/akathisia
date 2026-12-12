// Attach immutable prereview hashes to explicit, manually authored item decisions.
// This does NOT classify items or refresh any source hashes. Missing/extra decisions fail.
import fs from'node:fs';import path from'node:path';import{fileURLToPath}from'node:url';
import{createHash}from'node:crypto';
import{validateRecord,extractGraphItems}from'./rank-v3-evidence.mjs';
const PW=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),OUT=path.join(PW,'rank/repass-v3-20261015');
const load=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));const hash=x=>createHash('sha256').update(x).digest('hex');
const [draftName,batchName]=process.argv.slice(2);if(!draftName||!batchName)throw Error('Usage: node tools/materialize-rank-v3-review.mjs rank/repass-v3-20261015/drafts/B01.json B01');
const draft=load(path.resolve(PW,draftName)),manifest=load(path.join(OUT,'input-manifest.json')),assignment=load(path.join(OUT,'assignments.json')).batches.find(b=>b.id===batchName);
if(!assignment||draft.version!==3||draft.batch!==batchName||!Array.isArray(draft.records))throw Error('Invalid batch draft');
if(JSON.stringify(draft.records.map(r=>r.id).sort())!==JSON.stringify([...assignment.records].sort()))throw Error('Incomplete/extra batch records');
const norm=s=>String(s).replace(/\s+/g,' ').trim();
for(const r of draft.records){const input=manifest.records.find(x=>x.id===r.id);if(!input)throw Error('Unknown record '+r.id);
 for(const f of Object.values(input.files))if(hash(fs.readFileSync(path.join(PW,'..',f.path)))!==f.sha256)throw Error('Changed source: '+f.path);
 if(JSON.stringify(r.items.map(i=>i.key).sort())!==JSON.stringify(input.items.map(i=>i.key).sort()))throw Error('Missing/duplicate/extra item decisions: '+r.id);
 r.inputSha256=input.inputSha256;
 for(const d of r.items){const s=input.items.find(i=>i.key===d.key);d.sourceSha256=s.sourceSha256;if(!d.reason?.trim()||!Array.isArray(d.claims))throw Error('No explicit decision '+r.id+'/'+d.key);
 for(const c of d.claims){if(!c.quote?.trim()||!norm(s.text).includes(norm(c.quote)))throw Error('Quote not in complete source: '+r.id+'/'+d.key+' '+c.quote);}}
 if(!r.graphReview?.graphs?.trim()||!r.graphReview?.graphs2?.trim())throw Error('Both complete graph reviews required '+r.id);
 const graphs=Object.fromEntries(['graphs','graphs2'].map(dir=>[dir,load(path.join(PW,'..',input.files[dir].path))]));
 // Enums, citation indices and cross-field state contract are checked BEFORE saving.
 // Source-supported timing disagreements are left explicit for scientific reconciliation.
 validateRecord(r,{...input,graphSources:extractGraphItems(graphs,r.id)},{semanticGuard:false});
}
draft.reviewerRoute='openrouter/~openai/gpt-latest';draft.inputManifestSha256=hash(fs.readFileSync(path.join(OUT,'input-manifest.json')));
const target=path.join(OUT,'reviews',batchName+'.json');fs.mkdirSync(path.dirname(target),{recursive:true});if(fs.existsSync(target))throw Error('Review already exists; preserve/revise in separate version rather than overwrite.');
const temporary=target+`.${process.pid}.tmp`;try{fs.writeFileSync(temporary,JSON.stringify(draft,null,2)+'\n',{flag:'wx'});if(fs.existsSync(target))throw Error('Review appeared during materialization; refusing overwrite.');fs.renameSync(temporary,target);}finally{if(fs.existsSync(temporary))fs.unlinkSync(temporary);}console.log(`Saved ${target}: ${draft.records.length} records, ${draft.records.reduce((n,r)=>n+r.items.length,0)} explicit item decisions.`);
