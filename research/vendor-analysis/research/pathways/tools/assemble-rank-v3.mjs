// Assemble COMPLETE independently reviewed family clones into a DRAFT for global review.
// Never auto-accepts119 records, writes a final ledger, builds the ranking or refreshes hashes.
import fs from 'node:fs';import path from 'node:path';import{fileURLToPath}from'node:url';import{spawnSync}from'node:child_process';
import{inspectFrozenInputs,FROZEN}from'./rank-akathisia-v3.mjs';
import{sha256,stableStringify,canonicalRecordSha256,exactSet,validateRecords,resolveRecord,aggregateRecords,validateAggregation}from'./rank-v3-evidence.mjs';
const PW=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..'),OUT=path.join(PW,'rank/repass-v3-20261015');
const load=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));const plan=load(path.join(OUT,'family-plan.json'));const mode=process.argv[2]||'--assemble';
if(!['--assemble','--status'].includes(mode)||process.argv.length>3)throw Error('Usage: node tools/assemble-rank-v3.mjs [--status|--assemble]');
const required=family=>['-review.json','-notes.md','-records.json','-materialization.json'].map(s=>'reconciliation/'+family+s);
const availability=plan.families.map(f=>({family:f.id,batches:f.batches,missing:required(f.id).filter(p=>!fs.existsSync(path.join(OUT,p)))}));
if(mode==='--status'){console.log(JSON.stringify({status:'not-final-acceptance',completeFamilies:availability.filter(f=>!f.missing.length).map(f=>f.family),pendingFamilies:availability.filter(f=>f.missing.length)},null,2));}
else{
 const absent=availability.filter(f=>f.missing.length);if(absent.length)throw Error('Cannot assemble partial families: '+absent.map(f=>f.family).join(', '));
 const inputs=inspectFrozenInputs();exactSet(plan.families.flatMap(f=>f.batches),inputs.assignments.batches.map(b=>b.id),'family plan vs all39 original batches');
 const refs=[],originals=[];for(const batch of inputs.assignments.batches){const relative='reviews/'+batch.id+'.json',content=fs.readFileSync(path.join(OUT,relative)),review=JSON.parse(content);if(review.version!==3||review.batch!==batch.id||review.reviewerRoute!=='openrouter/~openai/gpt-latest'||review.inputManifestSha256!==FROZEN.manifestSha256)throw Error('Invalid original review '+relative);exactSet(review.records.map(r=>r.id),batch.records,'original assigned records '+batch.id);refs.push({path:relative,sha256:sha256(content)});originals.push(...review.records);}
 exactSet(fs.readdirSync(path.join(OUT,'reviews')).filter(f=>f.endsWith('.json')),inputs.assignments.batches.map(b=>b.id+'.json'),'exact39 original review directory files');
 validateRecords(originals,inputs.reviewInputs,{semanticGuard:false,enforceStateContract:false});
 const records=[],familyReferences=[],reconciliationFiles=[];
 const addFile=relative=>{if(relative.includes('..')||path.isAbsolute(relative)||relative.includes('\\'))throw Error('Unsafe reconciliation reference '+relative);const entry={path:relative,sha256:sha256(fs.readFileSync(path.join(OUT,relative)))};const existing=reconciliationFiles.find(f=>f.path===relative);if(existing&&existing.sha256!==entry.sha256)throw Error('Conflicting file reference');if(!existing)reconciliationFiles.push(entry);return entry;};
 for(const family of plan.families){
  // Reconstruct from the immutable originals + exact reviewed patchset. A forged
  // materialized record/report hash pair must not bypass the actual scientific decisions.
  const replay=spawnSync(process.execPath,[path.join(PW,'tools/materialize-rank-v3-family.mjs'),family.id,'--check'],{cwd:PW,stdio:'inherit'});
  if(replay.error||replay.status!==0)throw Error('Guarded family reconstruction failed '+family.id+(replay.error?': '+replay.error.message:''));
  const stem='reconciliation/'+family.id,index=load(path.join(OUT,'family-input',family.id+'.json'));
  const reviewBytes=fs.readFileSync(path.join(OUT,stem+'-review.json')),review=JSON.parse(reviewBytes),materialized=load(path.join(OUT,stem+'-records.json')),report=load(path.join(OUT,stem+'-materialization.json'));
  const expectedIds=inputs.assignments.batches.filter(b=>family.batches.includes(b.id)).flatMap(b=>b.records);
  if(review.version!==3||review.status!=='family-reviewed-not-final'||review.family!==family.id||review.inputPacketSha256!==index.packet.sha256||materialized.familyReviewSha256!==sha256(reviewBytes)||report.familyReviewSha256!==sha256(reviewBytes))throw Error('Stale family review/materialization binding '+family.id);
  if(materialized.version!==3||materialized.status!=='family-reviewed-not-final'||materialized.inputManifestSha256!==inputs.inputManifestSha256)throw Error('Invalid family records '+family.id);
  exactSet(materialized.records.map(r=>r.id),expectedIds,'family exact record coverage '+family.id);exactSet(review.recordNotes.map(r=>r.id),expectedIds,'family semantic note coverage '+family.id);
  const relevantRefs=refs.filter(r=>family.batches.some(b=>r.path==='reviews/'+b+'.json'));
  exactSet(review.reviewFiles.map(r=>r.path),relevantRefs.map(r=>r.path),'family original file set '+family.id);for(const ref of review.reviewFiles)if(relevantRefs.find(r=>r.path===ref.path)?.sha256!==ref.sha256)throw Error('Changed first-pass family input '+family.id);
  for(const record of materialized.records){const decision=report.recordDecisions.find(d=>d.id===record.id);if(!decision?.reason?.trim()||decision.recordSha256!==canonicalRecordSha256(record))throw Error('Missing/changed explicit family record decision '+record.id);}
  for(const file of required(family.id))addFile(file);addFile('family-input/'+family.id+'.json');addFile(index.packet.path);
  if(sha256(fs.readFileSync(path.join(OUT,index.packet.path)))!==review.inputPacketSha256)throw Error('Changed full family source packet '+family.id);
  for(const ref of review.supportingFiles||[]){const verified=addFile(ref.path);if(verified.sha256!==ref.sha256)throw Error('Changed explicit supporting artifact '+ref.path);}
  records.push(...materialized.records);familyReferences.push({family:family.id,recordIds:expectedIds,reviewSha256:sha256(reviewBytes),recordsSha256:sha256(fs.readFileSync(path.join(OUT,stem+'-records.json'))),limitations:review.limitations||[],unresolved:review.unresolved||[]});
 }
 validateRecords(records,inputs.reviewInputs);
 // Verify global source trace and aggregation without publishing or confusing source coverage
 // with final scientific acceptance. Every family is still subject to final global review.
 const resolved=records.map(r=>resolveRecord(r,inputs.reviewInputs.find(i=>i.id===r.id),{}, {timingRecords:records,timingInputs:inputs.reviewInputs}));const aggregate=aggregateRecords(resolved);validateAggregation(aggregate);
 for(const file of ['GRAPH-ADDENDUM.md','TIMING-ADDENDUM.md','FIRST-PASS-VALIDATION.md','primary-verification.md','primary-graph-verification.md','FAMILY-REVIEWER-INSTRUCTIONS.md'])addFile(file);
 const data={version:3,status:'assembled-awaiting-global-review',inputManifestSha256:inputs.inputManifestSha256,contractSha256:inputs.contractSha256,reviewFiles:refs.sort((a,b)=>a.path.localeCompare(b.path)),reconciliationFiles:reconciliationFiles.sort((a,b)=>a.path.localeCompare(b.path)),familyReferences,coverage:{records:records.length,rawItems:records.reduce((n,r)=>n+r.items.length,0),graphItems:records.reduce((n,r)=>n+(r.graphItems?.length||0),0),claims:resolved.reduce((n,r)=>n+r.claims.length,0)},records:inputs.reviewInputs.map(i=>records.find(r=>r.id===i.id)),warning:'DRAFT ONLY. Requires independent global evidence/overlap/provenance review, parent adjudication and an explicit119-record accepted semantic ledger before final ranking build.'};
 const target=path.join(OUT,'reconciliation/assembled-draft.json');if(fs.existsSync(target))throw Error('Assembled draft exists; preserve/version rather than overwrite');fs.writeFileSync(target+'.tmp',JSON.stringify(data,null,2)+'\n',{flag:'wx'});fs.renameSync(target+'.tmp',target);
 console.log(JSON.stringify({status:data.status,coverage:data.coverage,originalReviews:refs.length,families:familyReferences.length,sha256:sha256(fs.readFileSync(target)),noFinalOutputsWritten:true},null,2));
}
