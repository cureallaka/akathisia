// Coverage and scientific-review triage only. Never fills or accepts missing decisions.
import fs from 'node:fs';
import path from 'node:path';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {validateRecord,validateClaim,extractGraphItems} from './rank-v3-evidence.mjs';
const PW=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const OUT=path.join(PW,'rank/repass-v3-20261015');
const load=f=>JSON.parse(fs.readFileSync(f,'utf8').replace(/^\uFEFF/,''));
const hash=x=>createHash('sha256').update(x).digest('hex');
const norm=s=>String(s).replace(/\s+/g,' ').trim();
const manifest=load(path.join(OUT,'input-manifest.json'));
const assignments=load(path.join(OUT,'assignments.json'));
const ids=manifest.records.map(r=>r.id).sort();
if(JSON.stringify(ids)!==JSON.stringify(assignments.batches.flatMap(b=>b.records).sort()))throw Error('Assignments must cover exactly119 unique records');
const dir=path.join(OUT,'reviews');
const files=fs.existsSync(dir)?fs.readdirSync(dir).filter(f=>/^B\d+\.json$/.test(f)).sort():[];
const rows=[],errors=[],contractIssues=[],candidates=[],distributions={kind:{},relation:{},phenotype:{},domain:{}};
let itemCount=0,claimCount=0,graphItemCount=0;
for(const filename of files){
 const review=load(path.join(dir,filename));const batch=assignments.batches.find(b=>b.id===review.batch);
 if(!batch){errors.push('Unknown batch '+filename);continue;}
 if(JSON.stringify(review.records.map(r=>r.id).sort())!==JSON.stringify([...batch.records].sort()))errors.push('Record coverage '+filename);
 if(review.inputManifestSha256!==hash(fs.readFileSync(path.join(OUT,'input-manifest.json'))))errors.push('Stale manifest '+filename);
 for(const r of review.records){
  const source=manifest.records.find(s=>s.id===r.id);
  if(!source){errors.push('Unknown record '+r.id);continue;}
  if(r.inputSha256!==source.inputSha256)errors.push('Stale record '+r.id);
  if(JSON.stringify(r.items.map(i=>i.key).sort())!==JSON.stringify(source.items.map(i=>i.key).sort()))errors.push('Item coverage '+r.id);
  try {
   const graphs=Object.fromEntries(['graphs','graphs2'].map(dir=>[dir,load(path.join(PW,'..',source.files[dir].path))]));
   const fullInput={...source,graphSources:extractGraphItems(graphs,r.id)};
   // Preserve a first-pass semantic mistake as historical data; it is NOT an accepted final
   // annotation. Source bindings, coverage, exact quotes/citations/enums always stay strict.
   validateRecord(r,fullInput,{semanticGuard:false,enforceStateContract:false});
   const sourceMap=new Map([...fullInput.items,...fullInput.graphSources].map(i=>[i.key,i]));
   for(const d of [...r.items,...(r.graphItems||[])])for(const[i,c]of d.claims.entries())try{validateClaim(c,sourceMap.get(d.key),r.id+'/'+d.key+'#'+i,{semanticGuard:false});}catch(e){contractIssues.push({record:r.id,key:d.key,claimIndex:i,message:e.message,claim:c,reason:d.reason,fullSource:sourceMap.get(d.key)?.raw});}
  } catch(e) { errors.push('Structural/source review validation '+r.id+': '+e.message); }
  itemCount+=r.items.length;graphItemCount+=(r.graphItems||[]).length;
  for(const d of [...r.items,...(r.graphItems||[])]){
   const original=source.items.find(i=>i.key===d.key);
   if(original&&original.sourceSha256!==d.sourceSha256)errors.push('Stale item '+r.id+'/'+d.key);
   if(!d.reason?.trim()||!Array.isArray(d.claims))errors.push('No explicit decision '+r.id+'/'+d.key);
   for(const [i,c]of(d.claims||[]).entries()){
    claimCount++;for(const k of Object.keys(distributions))distributions[k][c[k]]=(distributions[k][c[k]]||0)+1;
    if(original&&!norm(original.text).includes(norm(c.quote)))errors.push('Bad quote '+r.id+'/'+d.key+'#'+i);
    if(['benefit','harm','tolerability_null'].includes(c.kind)&&['akathisia','akathisia_like'].includes(c.phenotype))candidates.push({record:r.id,key:d.key,claimIndex:i,...c,fullSource:original?.raw||null,graphOnly:!original});
   }
  }
  rows.push({id:r.id,batch:review.batch,items:r.items.length,claims:r.items.reduce((n,d)=>n+d.claims.length,0),graphItems:(r.graphItems||[]).length,cautions:r.cautions,omissions:r.omissions,duplicates:r.duplicates,disagreements:r.disagreements});
 }
}
const reviewed=rows.map(r=>r.id);const missing=ids.filter(id=>!reviewed.includes(id));
if(new Set(reviewed).size!==reviewed.length)errors.push('Duplicate reviewed records');
const summary={version:3,status:errors.length?'invalid':missing.length?(contractIssues.length?'incomplete-with-review-contract-issues':'incomplete'):(contractIssues.length?'coverage-complete-with-contract-issues-not-reconciled':'coverage-complete-not-reconciled'),reviewFiles:files.length,expectedReviewFiles:assignments.batches.length,records:rows.length,expectedRecords:119,sourceItems:itemCount,expectedSourceItems:2650,graphItems:graphItemCount,claims:claimCount,distributions,missingRecords:missing,errors,firstPassContractIssueCount:contractIssues.length,akathisiaCandidateCount:candidates.length};
fs.mkdirSync(path.join(OUT,'triage'),{recursive:true});
for(const[name,value]of [['coverage',summary],['record-notes',rows],['akathisia-candidates',candidates],['first-pass-contract-issues',contractIssues]])fs.writeFileSync(path.join(OUT,'triage',name+'.json'),JSON.stringify(value,null,2)+'\n');
// Readable no-clipping candidate view. Full raw items remain attached for scientific reconciliation.
const wrap=line=>{const out=[];let rest=line;while(rest.length>170){let n=rest.lastIndexOf(' ',165);if(n<35)n=165;out.push(rest.slice(0,n));rest=rest.slice(n+(rest[n]===' '?1:0));}out.push(rest);return out.join('\n');};
const text=['# Akathisia candidate claims — complete source context','Triage, NOT final acceptance. Review actual agent/species/phenotype/timing/ascertainment and duplication.'];
for(const c of candidates)text.push(`## ${c.record}/${c.key}#${c.claimIndex}`,JSON.stringify(c,null,2).split('\n').map(wrap).join('\n'));
fs.writeFileSync(path.join(OUT,'triage/akathisia-candidates.md'),text.join('\n\n')+'\n');
const issuesText=['# Preserved first-pass contract issues — MUST reconcile before acceptance','These are not silently normalized or counted as accepted scientific annotations. Original reviews remain unchanged; final records must satisfy every strict contract check.'];
for(const issue of contractIssues)issuesText.push(`## ${issue.record}/${issue.key}#${issue.claimIndex}`,JSON.stringify(issue,null,2).split('\n').map(wrap).join('\n'));
fs.writeFileSync(path.join(OUT,'triage/first-pass-contract-issues.md'),issuesText.join('\n\n')+'\n');
console.log(JSON.stringify({...summary,missingRecords:undefined,missingRecordCount:missing.length},null,2));if(errors.length)process.exitCode=1;
