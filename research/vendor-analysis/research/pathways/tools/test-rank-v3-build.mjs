// Independent corpus/integrity/build regression checks. Default REQUIRES completed reconciliation.
// --allow-incomplete is an explicitly staged-only integrity probe, never final acceptance.
import fs from 'node:fs';
import path from 'node:path';
import assert from 'node:assert/strict';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import vm from 'node:vm';
import os from 'node:os';
import {inspectFrozenInputs,historicalBaseline,buildV3,writeBuild,validateAcceptedLedgers} from './rank-akathisia-v3.mjs';
import {canonicalRecordSha256} from './rank-v3-evidence.mjs';
const ROOT=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../..');
const OUT=path.join(ROOT,'pathways/rank/repass-v3-20261015');
const STATES=['acute','tardive','withdrawal','chronic_persistent','unspecified'];
const DOMAINS=['human','animal','all'],MODES=['direct','all'],AXES=['benefit','harm','tolerability'];
const hash=x=>createHash('sha256').update(x).digest('hex');
const equal=(a,b,label)=>assert.deepEqual(a,b,label);
const inputs=inspectFrozenInputs();const baseline=historicalBaseline(inputs);
const report={version:3,status:'running',frozenCoverage:inputs.coverage,fullInventorySha256:inputs.fullInventorySha256,backupFilesVerified:inputs.backup.sources.size,oldSelectedReferences:baseline.references.length,oldSelectedUniqueItems:new Set(baseline.references.map(r=>r.sourceId)).size,tests:[],numericChecks:0,driverChecks:0,maximaChecks:0,
 writeGuards:{status:'not-run',requires:'complete accepted reconciled.json',missingApprovalRejected:null,wrongExactApprovalRejected:null,staleReviewBytesRejected:null,staleLedgerBytesRejected:null,staleReconciledBytesRejected:null,mutatedDataRejected:null,mutatedAuditRejected:null,mutatedBeforeAfterRejected:null,allThreeSentinelsPreserved:null,rejectionsBeforeStaging:null},
 stagingRollback:{status:'not-run',requires:'complete accepted reconciled.json',stagingFailurePreservesAllThree:null,secondRenameFailurePreservesAllThree:null,rollbackFailureRetainsRecoverableBackup:null,crashAtomicityClaimed:false}};
const test=(name,fn)=>{fn();report.tests.push(name);};
// build-validation.json goes to the OS temp dir unless --bank is given: on 2026-10-16 failed post-seal runs
// overwrote the banked passing record. --bank overwrites repass-v3-20261015/build-validation.json (re-banking only).
const REPORT_DIR=process.argv.includes('--bank')?OUT:path.join(os.tmpdir(),'vendor-analysis-rank-v3-check');
const save=()=>{fs.mkdirSync(REPORT_DIR,{recursive:true});fs.writeFileSync(path.join(REPORT_DIR,'build-validation.json'),JSON.stringify(report,null,2)+'\n');};

// Called ONLY after the actual complete accepted reconciliation passes buildV3.
// One full captured-current-input copy serves coverage + all write regressions.
// The original verified Desktop backup is read-only; no synthetic accepted119 corpus is made.
function testDisposableWriteGuards(built){
 const fixture=fs.mkdtempSync(path.join(os.tmpdir(),'rank-v3-write-guards-'));
 const repass=path.join(fixture,'pathways/rank/repass-v3-20261015');
 try{
  for(const relative of inputs.backup.sources.keys()){
   const target=path.join(fixture,relative);fs.mkdirSync(path.dirname(target),{recursive:true});fs.copyFileSync(path.join(ROOT,relative),target);
  }
  fs.cpSync(OUT,repass,{recursive:true});
  const fixtureBuild=buildV3({root:fixture,backupDir:inputs.backup.backupDir,generated:built.options.generated});
  equal([fixtureBuild.data,fixtureBuild.audit,fixtureBuild.beforeAfter],[built.data,built.audit,built.beforeAfter],'Actual disposable-root rebuild matches accepted inputs');
  equal(fixtureBuild.options.root,path.resolve(fixture));assert.notEqual(fixtureBuild.options.root,path.resolve(ROOT));
  const approval={approvedReconciledSha256:fixtureBuild.reconciledSha256};
  const targets=[path.join(fixture,'akathisia-rank-data.js'),path.join(repass,'review-audit.json'),path.join(repass,'before-after.json')];
  const sentinels=targets.map(f=>Buffer.from('KEEP PREVIOUS OUTPUT '+path.basename(f)+'\n'));
  targets.forEach((f,i)=>fs.writeFileSync(f,sentinels[i]));
  const assertSentinels=()=>targets.forEach((f,i)=>equal(fs.readFileSync(f),sentinels[i],'Previous bytes preserved: '+path.relative(fixture,f)));
  const artifactTarget=(filename,suffix)=>typeof filename==='string'?targets.find(target=>path.dirname(filename)===path.dirname(target)&&filename.startsWith(target+'.v3-')&&filename.endsWith(suffix)):undefined;
  const artifacts=()=>targets.flatMap(target=>fs.readdirSync(path.dirname(target)).map(name=>path.join(path.dirname(target),name)).filter(filename=>artifactTarget(filename,'.tmp')===target||artifactTarget(filename,'.rollback')===target));
  const assertClean=()=>equal(artifacts(),[],'No staged/rollback residue after successful ordinary recovery');
  const rejectWithoutWrites=(candidate,options,message)=>{
   equal(candidate.options.root,path.resolve(fixture),'writeBuild is never authorized against live ROOT');
   const originalOpen=fs.openSync;let stagingAttempts=0;
   try{
    fs.openSync=function(filename,flags,...args){if(artifactTarget(filename,'.tmp')&&flags==='wx')stagingAttempts++;return originalOpen.call(this,filename,flags,...args);};
    assert.throws(()=>writeBuild(candidate,options),message);
   }finally{fs.openSync=originalOpen;}
   equal(stagingAttempts,0,'Guard must reject before opening any output staging file');assertSentinels();assertClean();
  };
  const withChangedBytes=(filename,change,fn)=>{
   const original=fs.readFileSync(filename);
   try{fs.writeFileSync(filename,change(original));fn();}finally{fs.writeFileSync(filename,original);}
  };
  const appendWhitespace=original=>Buffer.concat([original,Buffer.from('\n')]);
  const reconciledPath=path.join(repass,'reconciled.json');
  const reconciled=JSON.parse(fs.readFileSync(reconciledPath,'utf8').replace(/^\uFEFF/u,''));
  test('removing a real formerly zero-anchor record rejects an approved build before any output changes',()=>{
   assert.ok(reconciled.records.some(r=>r.id==='5ht5a'));
   withChangedBytes(reconciledPath,()=>JSON.stringify({...reconciled,records:reconciled.records.filter(r=>r.id!=='5ht5a')},null,2)+'\n',()=>rejectWithoutWrites(fixtureBuild,approval,/record coverage/));
   report.zeroRecordGuard={passed:true,removedRecord:'5ht5a',allThreeSentinelsPreserved:true,liveReviewsNeverModified:true};
  });
  report.writeGuards.status='running';
  test('writeBuild rejects missing approval before any disposable output changes',()=>{
   rejectWithoutWrites(fixtureBuild,undefined,/explicit approval of the exact reconciled\.json SHA256/);report.writeGuards.missingApprovalRejected=true;
  });
  test('writeBuild rejects a well-formed but wrong exact approval SHA256',()=>{
   const wrong=hash('E02 deliberately not the accepted reconciled bytes');assert.match(wrong,/^[a-f0-9]{64}$/);assert.notEqual(wrong,fixtureBuild.reconciledSha256);
   rejectWithoutWrites(fixtureBuild,{approvedReconciledSha256:wrong},/explicit approval of the exact reconciled\.json SHA256/);report.writeGuards.wrongExactApprovalRejected=true;
  });
  test('writeBuild revalidates stale original-review bytes before staging',()=>{
   const review=reconciled.reviewFiles[0];assert.ok(review);
   withChangedBytes(path.join(repass,review.path),appendWhitespace,()=>rejectWithoutWrites(fixtureBuild,approval,/original reviews: stale file /));
   report.writeGuards.staleReviewBytesRejected=true;report.writeGuards.reviewPath=review.path;
  });
  test('writeBuild revalidates stale accepted-ledger bytes before staging',()=>{
   const ledger=reconciled.reconciliationFiles.find(entry=>{
    if(!entry.path.endsWith('.json'))return false;
    const value=JSON.parse(fs.readFileSync(path.join(repass,entry.path),'utf8').replace(/^\uFEFF/u,''));
    return value?.version===3&&value.status==='accepted';
   });
   assert.ok(ledger,'A real accepted semantic ledger is required');
   withChangedBytes(path.join(repass,ledger.path),appendWhitespace,()=>rejectWithoutWrites(fixtureBuild,approval,/accepted reconciliation files: stale file /));
   report.writeGuards.staleLedgerBytesRejected=true;report.writeGuards.ledgerPath=ledger.path;
  });
  test('writeBuild rejects changed reconciled bytes even with unchanged JSON semantics',()=>{
   withChangedBytes(reconciledPath,appendWhitespace,()=>rejectWithoutWrites(fixtureBuild,approval,/build changed since validation\/approval/));report.writeGuards.staleReconciledBytesRejected=true;
  });
  const mutations=[
   ['data','mutatedDataRejected',data=>({...data,records:data.records.map((r,i)=>i?r:{...r,name:r.name+' E02 UNAUTHORIZED API MUTATION'})})],
   ['audit','mutatedAuditRejected',audit=>({...audit,caveats:[...audit.caveats,'E02 UNAUTHORIZED API MUTATION']})],
   ['beforeAfter','mutatedBeforeAfterRejected',beforeAfter=>({...beforeAfter,warning:beforeAfter.warning+' E02 UNAUTHORIZED API MUTATION'})],
  ];
  for(const[field,flag,mutate]of mutations)test('writeBuild rejects mutated API '+field+' without altering approved hash/options',()=>{
   const changed={...fixtureBuild,[field]:mutate(fixtureBuild[field])};equal(changed.reconciledSha256,fixtureBuild.reconciledSha256);equal(changed.options,fixtureBuild.options);
   rejectWithoutWrites(changed,approval,/build changed since validation\/approval/);report.writeGuards[flag]=true;
  });
  report.writeGuards.status='passed';report.writeGuards.allThreeSentinelsPreserved=true;report.writeGuards.rejectionsBeforeStaging=true;report.writeGuards.disposableRootOnly=true;
  report.stagingRollback.status='running';
  test('writeBuild second staging-open failure removes partial staging and preserves all three previous outputs',()=>{
   const originalOpen=fs.openSync;const attempts=[];let injected=0;
   try{
    fs.openSync=function(filename,flags,...args){
     const target=artifactTarget(filename,'.tmp');
     if(target&&flags==='wx'){
      attempts.push(target);
      if(target===targets[1]){injected++;throw Object.assign(new Error('E02 injected second staging-open failure'),{code:'EIO'});}
     }
     return originalOpen.call(this,filename,flags,...args);
    };
    assert.throws(()=>writeBuild(fixtureBuild,approval),/E02 injected second staging-open failure/);
   }finally{fs.openSync=originalOpen;}
   equal(injected,1);equal(attempts,targets.slice(0,2));assertSentinels();assertClean();report.stagingRollback.stagingFailurePreservesAllThree=true;
  });
  // Path-specific injection: only this fixture's exact output/temp/rollback pairs can fail.
  const withRenameFailure=(failRollback,fn)=>{
   const originalRename=fs.renameSync;const commits=[],rollbacks=[];
   try{
    fs.renameSync=function(from,to){
     if(targets.includes(to)&&artifactTarget(from,'.tmp')===to){
      commits.push(to);
      if(to===targets[1])throw Object.assign(new Error('E02 injected second-output rename failure'),{code:'EIO'});
     }else if(targets.includes(to)&&artifactTarget(from,'.rollback')===to){
      rollbacks.push({from,to});
      if(failRollback&&to===targets[0])throw Object.assign(new Error('E02 injected rollback rename failure'),{code:'EIO'});
     }
     return originalRename.call(this,from,to);
    };
    fn();
   }finally{fs.renameSync=originalRename;}
   equal(commits,targets.slice(0,2),'Failure is on second output commit, after first commit');
   equal(rollbacks.length,1);equal(rollbacks[0].to,targets[0]);return rollbacks[0];
  };
  test('writeBuild second-output rename failure ordinarily rolls back the first and preserves all three sentinels',()=>{
   withRenameFailure(false,()=>assert.throws(()=>writeBuild(fixtureBuild,approval),/^Error: E02 injected second-output rename failure$/));
   assertSentinels();assertClean();report.stagingRollback.secondRenameFailurePreservesAllThree=true;
  });
  test('writeBuild failed rollback explicitly retains original recovery backups rather than promising crash atomicity',()=>{
   const rollback=withRenameFailure(true,()=>assert.throws(()=>writeBuild(fixtureBuild,approval),/Output I\/O failure: E02 injected second-output rename failure; rollback also failed: .*E02 injected rollback rename failure.*Retain \.rollback files for recovery/));
   equal(fs.readFileSync(targets[0],'utf8'),'window.AKATHISIA_RANK='+JSON.stringify(fixtureBuild.data)+';\n','First output remains committed when injected rollback fails');
   for(const i of [1,2])equal(fs.readFileSync(targets[i]),sentinels[i]);
   const retained=artifacts();equal(retained.filter(f=>f.endsWith('.tmp')),[],'Partial staging is still cleaned');
   const backups=retained.filter(f=>f.endsWith('.rollback'));equal(backups.length,2);assert.ok(backups.includes(rollback.from));
   for(const backup of backups){
    const target=artifactTarget(backup,'.rollback');assert.ok(target);equal(fs.readFileSync(backup),sentinels[targets.indexOf(target)],'Recoverable original backup bytes');
   }
   report.stagingRollback.rollbackFailureRetainsRecoverableBackup=true;
   report.stagingRollback.retainedBackupTargets=backups.map(f=>path.relative(fixture,artifactTarget(f,'.rollback')).replaceAll('\\','/'));
   // Manual recovery is fixture-only and AFTER retained-backup assertions, with fs restored.
   for(const backup of backups)fs.renameSync(backup,artifactTarget(backup,'.rollback'));
   assertSentinels();assertClean();report.stagingRollback.fixtureRecoveredAfterAssertions=true;
  });
  report.stagingRollback.status='passed';report.stagingRollback.disposableRootOnly=true;
 }finally{fs.rmSync(fixture,{recursive:true,force:true,maxRetries:5,retryDelay:100});}
}

try{
 test('staged viewer inline scripts parse (not browser or corpus acceptance)',()=>{
  const html=fs.readFileSync(path.join(ROOT,'akathisia-rank.html'),'utf8');const scripts=[...html.matchAll(/<script\b[^>]*>([\s\S]*?)<\/script>/gi)].map(m=>m[1]).filter(s=>s.trim());assert.ok(scripts.length>=1);scripts.forEach((s,i)=>new vm.Script(s,{filename:'akathisia-rank.inline-'+i+'.js'}));
 });
 test('unchanged captured banked corpus, original ratings-v2, graphs, reading views and verified backup',()=>{
  equal(inputs.coverage.records,119);equal(inputs.coverage.items,2650);equal(inputs.coverage.graphFiles,238);equal(inputs.backup.sources.size,446);equal(baseline.references.length,775);equal(report.oldSelectedUniqueItems,691);
  for(const[relative,entry]of inputs.backup.sources){if(['akathisia-rank.html','akathisia-rank-data.js'].includes(relative))continue;equal(hash(fs.readFileSync(path.join(ROOT,relative))),entry.sha256,'Preserved input '+relative);}
 });
 test('real frozen-graph drift rejects before overwriting any output in a disposable fixture',()=>{
  const fixture=fs.mkdtempSync(path.join(os.tmpdir(),'rank-v3-source-drift-'));const relative='pathways/rank/repass-v3-20261015';const repass=path.join(fixture,relative);fs.mkdirSync(repass,{recursive:true});
  try{
   for(const name of ['input-manifest.json','CONTRACT.md','assignments.json','reading-index.json'])fs.copyFileSync(path.join(OUT,name),path.join(repass,name));
   const first=inputs.manifest.records[0];for(const f of Object.values(first.files)){const target=path.join(fixture,f.path);fs.mkdirSync(path.dirname(target),{recursive:true});fs.copyFileSync(path.join(ROOT,f.path),target);}
   const changed=path.join(fixture,first.files.graphs.path);const graph=JSON.parse(fs.readFileSync(changed,'utf8'));graph.nodes[0].notes=String(graph.nodes[0].notes||'')+' '+('x'.repeat(400))+' UNREVIEWED SEMANTIC DRIFT';fs.writeFileSync(changed,JSON.stringify(graph,null,2)+'\n');
   const targets=[path.join(fixture,'akathisia-rank-data.js'),path.join(repass,'review-audit.json'),path.join(repass,'before-after.json')];const sentinels=targets.map(f=>'KEEP PREVIOUS '+path.basename(f));targets.forEach((f,i)=>fs.writeFileSync(f,sentinels[i]));
   assert.throws(()=>buildV3({root:fixture,backupDir:inputs.backup.backupDir}),/stale file .*graphs/);targets.forEach((f,i)=>equal(fs.readFileSync(f,'utf8'),sentinels[i]));
   report.sourceDriftGuard={passed:true,source:first.files.graphs.path,beyondExcerptBoundary:true,allThreeSentinelsPreserved:true,liveSourcesNeverModified:true};
  }finally{fs.rmSync(fixture,{recursive:true,force:true,maxRetries:3,retryDelay:100});}
 });
 test('accepted semantic ledger rejects missing, duplicate or modified final-record decisions',()=>{
  const records=[{id:'fixture',items:[],decision:'reviewed'}],reviews=[{path:'reviews/fixture.json',sha256:'a'.repeat(64)}];
  const bound={inputManifestSha256:'b'.repeat(64),contractSha256:'c'.repeat(64),manifest:{records:[{id:'fixture'}]}};
  const final={records,reviewFiles:reviews};const decision={id:'fixture',acceptedRecordSha256:canonicalRecordSha256(records[0]),reason:'Actually reviewed fixture.'};
  const ledger={version:3,status:'accepted',inputManifestSha256:bound.inputManifestSha256,contractSha256:bound.contractSha256,reviewFiles:reviews,records:[decision]};
  assert.doesNotThrow(()=>validateAcceptedLedgers([{path:'fixture.json',value:ledger}],final,bound));
  assert.throws(()=>validateAcceptedLedgers([{path:'fixture.json',value:{...ledger,records:[]}}],final,bound));
  assert.throws(()=>validateAcceptedLedgers([{path:'fixture.json',value:{...ledger,records:[decision,decision]}}],final,bound));
  assert.throws(()=>validateAcceptedLedgers([{path:'fixture.json',value:ledger}],{...final,records:[{...records[0],decision:'changed'}]},bound));
 });
 const reconciledFile=path.join(OUT,'reconciled.json');
 if(!fs.existsSync(reconciledFile)){
  const sentinels=['akathisia-rank-data.js',OUT+'/review-audit.json',OUT+'/before-after.json'].map(p=>path.isAbsolute(p)?p:path.join(ROOT,p));
  const before=sentinels.map(f=>fs.existsSync(f)?hash(fs.readFileSync(f)):null);
  assert.throws(()=>buildV3(),/reconciled|ENOENT/);equal(sentinels.map(f=>fs.existsSync(f)?hash(fs.readFileSync(f)):null),before,'Incomplete review build must not write outputs');
  report.tests.push('incomplete reconciliation rejects build without changing any output');
  assert.ok(process.argv.includes('--allow-incomplete'),'Final acceptance requires all119 reviewed/reconciled records, not a staged-only probe');
  report.status='staged-only-incomplete';report.limitation='NO complete corpus/reconciliation/build/browser acceptance claimed.';save();console.log(JSON.stringify(report,null,2));
 }else{
  const built=buildV3({generated:'2026-10-15T00:00:00.000Z'});const again=buildV3({generated:'2026-10-15T00:00:00.000Z'});
  test('deterministic full in-memory rebuild',()=>equal([built.data,built.audit,built.beforeAfter],[again.data,again.audit,again.beforeAfter]));
  testDisposableWriteGuards(built);
  test('actual written ranking data and audits match deterministic rebuild apart from generation timestamp',()=>{
   const text=fs.readFileSync(path.join(ROOT,'akathisia-rank-data.js'),'utf8');const served=JSON.parse(text.slice(text.indexOf('=')+1).replace(/;\s*$/,''));
   const strip=x=>{const copy=structuredClone(x);delete copy.generated;return copy;};
   equal(served.version,3);equal(strip(served),strip(built.data));
   equal(strip(JSON.parse(fs.readFileSync(path.join(OUT,'review-audit.json'),'utf8'))),strip(built.audit));
   equal(strip(JSON.parse(fs.readFileSync(path.join(OUT,'before-after.json'),'utf8'))),strip(built.beforeAfter));
  });
  const data=built.data;const byId=new Map(data.records.map(r=>[r.id,r]));
  test('complete exact119 records and2650 raw source decisions, original grades/citations unchanged',()=>{
   equal(data.records.length,119);equal(byId.size,119);equal(data.records.reduce((n,r)=>n+r.items.filter(i=>i.sourceType==='raw').length,0),2650);
   for(const r of data.records){const input=inputs.reviewInputs.find(s=>s.id===r.id);for(const item of r.items){const src=[...input.items,...input.graphSources].find(s=>s.key===item.key);assert.ok(src,item.id);equal(item.sourceSha256,src.sourceSha256);equal(item.text,src.text);equal(item.raw,src.raw);equal(item.originalGrade,src.sourceType==='graph'?src.originalGrade:src.raw.grade??null);}}
  });
  const eligible=c=>['benefit','harm','tolerability_null'].includes(c.kind)&&['direct','component','class'].includes(c.relation)&&((c.phenotype==='akathisia'&&c.domain==='human')||(c.phenotype==='akathisia_like'&&c.domain==='animal'));
  test('independent every-view counts, full driver membership, zero rows and true maxima',()=>{
   for(const r of data.records)for(const c of r.claims)equal(c.eligible,eligible(c),'Independent eligibility '+c.id);
   for(const state of STATES)for(const domain of DOMAINS)for(const mode of MODES){
    const max={benefit:0,harm:0,tolerability:0};
    for(const r of data.records){const groups=new Map();const candidates=r.claims.filter(c=>eligible(c)&&c.states.includes(state)&&(domain==='all'||c.domain===domain)&&(mode==='all'||c.relation==='direct'));
     for(const c of candidates){const key=JSON.stringify([c.cluster||c.study,c.phenotype,c.domain,c.kind,state]);if(!groups.has(key))groups.set(key,[]);groups.get(key).push(c.id);}
     const v=r.views[state][domain][mode];for(const axis of AXES){const relevant=[...groups].filter(([k])=>JSON.parse(k)[3]===(axis==='tolerability'?'tolerability_null':axis));equal(v[axis],relevant.length,`${r.id}/${state}/${domain}/${mode}/${axis}`);report.numericChecks++;
      equal(v.drivers[axis].length,relevant.length);for(const[key,members]of relevant){const d=v.drivers[axis].find(d=>d.key===key);assert.ok(d);equal([...d.members].sort(),members.sort());for(const id of d.members)assert.ok(r.claims.some(c=>c.id===id));}report.driverChecks++;max[axis]=Math.max(max[axis],v[axis]);
      if(mode==='direct')assert.ok(v[axis]<=r.views[state][domain].all[axis],'Direct must be a subset');
     }
    }
    for(const axis of AXES){equal(data.maxima[state][domain][mode][axis],max[axis]);report.maximaChecks++;}
   }
  });
  test('A2A family has no invented human akathisia risk; shared SCH model is not KW/istra-direct',()=>{
   for(const id of ['a2a','kw6356','istra']){const r=byId.get(id);for(const state of STATES){equal(r.views[state].human.direct.harm,0);equal(r.views[state].human.direct.benefit,0);}equal(r.views.acute.animal.all.benefit,1);equal(r.views.acute.animal.direct.benefit,0);assert.ok(r.items.some(i=>/dyskinesia/i.test(i.text)));}
   const kw=byId.get('kw6356');const item=kw.items.find(i=>i.key==='inv/1');assert.ok(item);const claims=kw.claims.filter(c=>c.sourceId===item.id);assert.ok(claims.some(c=>c.kind==='harm'&&c.domain==='animal'&&c.phenotype==='dyskinesia'));assert.ok(claims.some(c=>c.domain==='human'&&c.relation==='class'&&c.phenotype==='dyskinesia'));assert.ok(claims.every(c=>c.states.length===0));
  });
  test('graph-only piracetam and AMPA clinical claims are explicitly adjudicated, not omitted or upgraded by tests',()=>{
   const p=byId.get('pira');const pi=p.items.find(i=>i.sourceType==='graph'&&i.key==='graphs2/edges/p46');assert.ok(pi);assert.equal(pi.path,'pathways/graphs2/pira.json');const pc=p.claims.filter(c=>c.sourceId===pi.id);assert.ok(pc.some(c=>c.phenotype==='akathisia'&&c.relation==='direct'&&/piracetam/i.test(c.subject)));assert.ok(pc.every(c=>c.verification?.label||/unverified|not.*verified|graph.report/i.test(c.context)),'Graph-only primary-access limitation must be explicit');
   const h=byId.get('hbt1');const hi=h.items.find(i=>i.sourceType==='graph'&&i.key==='graphs2/edges/p17');assert.ok(hi);const hc=h.claims.filter(c=>c.sourceId===hi.id);assert.ok(hc.some(c=>c.phenotype==='akathisia'&&c.relation!=='direct'&&/Org.?26576/i.test(c.subject)));assert.ok(hc.every(c=>c.verification?.label||/unverified|not.*verified|graph.report/i.test(c.context)),'Specific graph event not confirmed by abstract must be qualified');for(const state of STATES)equal(h.views[state].human.direct.harm,0);
   // A legitimate reconciled choice to keep an unverified claim as context/unassessed is
   // allowed. Tests do not force positive numeric support merely to keep a proposed count.
  });
  test('all four formerly zero-anchor records remain represented in every view',()=>{for(const id of ['5ht5a','isrib','klow','tudca']){const r=byId.get(id);assert.ok(r);for(const s of STATES)for(const d of DOMAINS)for(const m of MODES)assert.ok(r.views[s][d][m]);}});
  test('build metadata embeds the exact reconciled byte fingerprint',()=>{assert.match(built.reconciledSha256,/^[a-f0-9]{64}$/);equal(built.data.method.reconciledSha256,built.reconciledSha256);});
  report.status='passed';report.generated=data.generated;report.coverage=data.coverage;report.counts=built.audit.counts;save();console.log(JSON.stringify(report,null,2));
 }
}catch(e){report.status='failed';for(const group of [report.writeGuards,report.stagingRollback])if(group.status==='running')group.status='failed';report.error=e.stack||String(e);save();throw e;}
