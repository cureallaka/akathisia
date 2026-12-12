// Apply EXPLICIT independently reviewed family patches to clones, never to original reviews.
// This validates traceability/coverage/contracts, not scientific truth or final119 acceptance.
import fs from 'node:fs';import path from 'node:path';import{fileURLToPath}from'node:url';
import{inspectFrozenInputs}from'./rank-akathisia-v3.mjs';
import{sha256,stableStringify,canonicalRecordSha256,validateRecords}from'./rank-v3-evidence.mjs';
const PW=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),OUT=path.join(PW,'rank/repass-v3-20261015');
const[family,flag,...extra]=process.argv.slice(2);const checkOnly=flag==='--check';if(!/^C\d+[a-z]?$/.test(family||'')||(flag&&!checkOnly)||extra.length)throw Error('Supply exact family ID and optional --check, e.g. C01 --check');
const load=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));const equal=(a,b)=>stableStringify(a)===stableStringify(b);
const inputs=inspectFrozenInputs(),index=load(path.join(OUT,'family-input',family+'.json'));
const reviewPath=path.join(OUT,'reconciliation',family+'-review.json'),reviewBytes=fs.readFileSync(reviewPath),review=JSON.parse(reviewBytes);
if(review.version!==3||review.status!=='family-reviewed-not-final'||review.family!==family||review.inputPacketSha256!==index.packet.sha256)throw Error('Family identity/status/packet binding mismatch');
if(sha256(fs.readFileSync(path.join(OUT,index.packet.path)))!==index.packet.sha256)throw Error('Changed full family packet');
const refs=review.reviewFiles||[];if(!equal([...refs].sort((a,b)=>a.path.localeCompare(b.path)),[...index.reviewFiles].sort((a,b)=>a.path.localeCompare(b.path))))throw Error('Family source review hash list mismatch');
const originals=[];for(const ref of refs){const content=fs.readFileSync(path.join(OUT,ref.path));if(sha256(content)!==ref.sha256)throw Error('Changed original first-pass review '+ref.path);originals.push(...JSON.parse(content).records);}
if(!equal(originals.map(r=>r.id).sort(),index.records.slice().sort()))throw Error('Incomplete family original records');
const records=structuredClone(originals),byId=new Map(records.map(r=>[r.id,r]));
if(!Array.isArray(review.recordNotes)||!equal(review.recordNotes.map(r=>r.id).sort(),index.records.slice().sort()))throw Error('Every family record needs explicit reviewed notes');
if(!equal((review.coverage?.records||[]).slice().sort(),index.records.slice().sort())||review.coverage.rawItems!==index.sourceItems||!review.coverage.rawReading?.trim())throw Error('Full family source-reading coverage declaration required');
const allowed=new Set(['quote','subject','relation','domain','kind','states','timingBasis','context','study','cluster','citationIndices','timingSourceKeys','verification']);
const changes=[];
for(const replacement of review.claimReplacements||[]){const r=byId.get(replacement.record),item=r?.items.find(i=>i.key===replacement.key);if(!item||!replacement.reason?.trim()||!Array.isArray(replacement.claims)||replacement.expectedClaimsSha256!==sha256(stableStringify(item.claims)))throw Error('Unbound full-claim replacement '+replacement.record+'/'+replacement.key);item.claims=structuredClone(replacement.claims);item.reason+='\nReconciled '+family+': '+replacement.reason;changes.push(replacement);}
const recordScope=p=>p.scope==='record';
for(const p of (review.patches||[]).filter(recordScope)){const r=byId.get(p.record),m=String(p.field).match(/^graphReview\.(graphs|graphs2)$/);if(!r||!m||!p.reason?.trim()||typeof p.value!=='string'||!equal(r.graphReview[m[1]],p.expected))throw Error('Unbound record-review prose correction '+p.record+'/'+p.field);r.graphReview[m[1]]=p.value;changes.push(p);}
const itemScope=p=>p.scope==='item'&&p.field==='claims'&&p.claimIndex===null;
const replacedItems=new Set((review.claimReplacements||[]).map(p=>p.record+'/'+p.key));
for(const p of (review.patches||[]).filter(itemScope)){const r=byId.get(p.record),item=[...(r?.items||[]),...(r?.graphItems||[])].find(i=>i.key===p.key);const key=p.record+'/'+p.key;if(!item||replacedItems.has(key)||!p.reason?.trim()||!Array.isArray(p.expected)||!Array.isArray(p.value)||!equal(item.claims,p.expected))throw Error('Unbound/duplicate item claim-array replacement '+key);item.claims=structuredClone(p.value);item.reason+='\nReconciled '+family+': '+p.reason;replacedItems.add(key);changes.push(p);}
for(const p of (review.patches||[]).filter(p=>!itemScope(p)&&!recordScope(p))){const r=byId.get(p.record),item=[...(r?.items||[]),...(r?.graphItems||[])].find(i=>i.key===p.key),claim=item?.claims?.[p.claimIndex];if(replacedItems.has(p.record+'/'+p.key))throw Error('Do not mix original-index claim patches with a replaced item array '+p.record+'/'+p.key);if(!claim||!allowed.has(p.field)||!p.reason?.trim())throw Error('Invalid explicit family patch '+p.record+'/'+p.key+'#'+p.claimIndex);
 if(p.expectedAbsent===true){if(Object.hasOwn(claim,p.field))throw Error('Expected absent field '+p.record+'/'+p.key+'/'+p.field);}else if(!Object.hasOwn(p,'expected')||!equal(claim[p.field],p.expected))throw Error('Patch expected value mismatch '+p.record+'/'+p.key+'/'+p.field);
 if(p.remove===true)delete claim[p.field];else{if(!Object.hasOwn(p,'value'))throw Error('Patch replacement value required');claim[p.field]=structuredClone(p.value);}item.reason+='\nReconciled '+family+': '+p.reason;changes.push(p);
}
for(const addition of review.graphItemsAdd||[]){const r=byId.get(addition.record);if(!r||!addition.key||!addition.reason?.trim()||!Array.isArray(addition.claims))throw Error('Invalid supplemental graph decision');r.graphItems??=[];if(r.graphItems.some(i=>i.key===addition.key))throw Error('Duplicate supplemental source');const{record,...decision}=addition;r.graphItems.push(structuredClone(decision));changes.push({record,graphItem:addition.key,reason:addition.reason});}
for(const addition of review.verificationAdditions||[]){if(!Array.isArray(addition.targets)||!addition.verification?.label||!addition.reason?.trim())throw Error('Explicit verified-metadata target list/reason required');for(const target of addition.targets){const m=String(target).match(/^([^/]+)\/(.+)#(\d+)$/);const r=m&&byId.get(m[1]),item=r&&[...r.items,...(r.graphItems||[])].find(i=>i.key===m[2]),claim=item?.claims?.[Number(m?.[3])];if(!claim||claim.verification!==undefined)throw Error('Unknown/already annotated verification target '+target);claim.verification=structuredClone(addition.verification);changes.push({verificationTarget:target,reason:addition.reason});}}
for(const note of review.recordNotes){const r=byId.get(note.id);if(!note.reason?.trim())throw Error('Record-specific scientific reconciliation reason required '+note.id);
 for(const[field,key]of [['cautions','cautionsAdd'],['duplicates','duplicatesAdd'],['omissions','omissionsAdd']]){const values=note[key]||[];if(!Array.isArray(values)||values.some(v=>typeof v!=='string'||!v.trim()))throw Error('Invalid record-note array '+key);for(const value of values)r[field].push('Reconciled '+family+': '+value);}
 for(const value of note.disagreementsResolved||[]){if(typeof value!=='string'||!value.trim())throw Error('Invalid resolution');r.disagreements.push('Resolved '+family+': '+value);}
 r.reconciliation=[...(r.reconciliation||[]),{family,...structuredClone(note),sourceVerification:structuredClone(review.sourceVerification||null)}];
}
const selectedInputs=inputs.reviewInputs.filter(i=>index.records.includes(i.id));validateRecords(records,selectedInputs);
const output={version:3,status:'family-reviewed-not-final',family,inputManifestSha256:inputs.inputManifestSha256,inputPacketSha256:index.packet.sha256,familyReviewSha256:sha256(reviewBytes),reviewFiles:refs,coverage:{records:records.length,rawItems:records.reduce((n,r)=>n+r.items.length,0),graphItems:records.reduce((n,r)=>n+(r.graphItems?.length||0),0),claims:records.reduce((n,r)=>n+[...r.items,...(r.graphItems||[])].reduce((m,i)=>m+i.claims.length,0),0)},records};
const report={version:3,status:'family-materialization-validated-not-final',family,originalReviewFilesUnchanged:true,inputManifestSha256:inputs.inputManifestSha256,familyReviewSha256:sha256(reviewBytes),coverage:output.coverage,explicitChanges:changes,recordDecisions:review.recordNotes.map(n=>({id:n.id,reason:n.reason,recordSha256:canonicalRecordSha256(byId.get(n.id))})),recordNotes:review.recordNotes,sourceVerification:review.sourceVerification||null,limitations:review.limitations||[],unresolved:review.unresolved||[]};
const outputs=[{path:path.join(OUT,'reconciliation',family+'-records.json'),value:output},{path:path.join(OUT,'reconciliation',family+'-materialization.json'),value:report}];
if(checkOnly){
 const existing=outputs.map(o=>fs.existsSync(o.path));if(existing.some(Boolean)&&!existing.every(Boolean))throw Error('Partial family output pair; inspect/recover/version '+family);
 if(existing.every(Boolean))for(const o of outputs)if(!equal(load(o.path),o.value))throw Error('Existing family records/report differ from guarded reconstruction; inspect/version rather than refresh '+family);
 console.log(JSON.stringify({family,status:'read-only-family-check-passed',coverage:output.coverage,changes:changes.length,existingRecordsMatched:existing.every(Boolean),existingReportMatched:existing.every(Boolean),noFilesWritten:true},null,2));
}else{
 // Both destinations and both serializations are checked before committing either file.
 for(const o of outputs)if(fs.existsSync(o.path))throw Error('Family output exists; preserve/version instead of overwrite '+o.path);
 const token='.'+process.pid+'.'+Date.now()+'.tmp',staged=[],committed=[];
 try{
  for(const o of outputs){const temp=o.path+token;const fd=fs.openSync(temp,'wx');staged.push(temp);try{fs.writeFileSync(fd,JSON.stringify(o.value,null,2)+'\n');}finally{fs.closeSync(fd);}}
  for(let i=0;i<outputs.length;i++){if(fs.existsSync(outputs[i].path))throw Error('Family destination appeared; refusing overwrite');fs.renameSync(staged[i],outputs[i].path);committed.push(outputs[i].path);}
 }catch(error){const failures=[];for(const file of committed.reverse())try{fs.unlinkSync(file);}catch(e){failures.push(e.message);}if(failures.length)throw Error(error.message+'; partial-pair recovery needed: '+failures.join('; '));throw error;
 }finally{for(const temp of staged)if(fs.existsSync(temp))fs.unlinkSync(temp);}
 console.log(JSON.stringify({family,status:report.status,coverage:output.coverage,changes:changes.length,files:[family+'-records.json',family+'-materialization.json']},null,2));
}

