// Strict v3 scientific-contract/aggregation unit regressions, independent of legacy invariance.
import test from 'node:test';
import assert from 'node:assert/strict';
import {STATE_KEYS,DOMAINS,MODES,AXES,sha256,canonicalRecordSha256,normalizeWhitespace,
 sourceText,extractSourceItems,extractGraphItems,graphLeafText,graphCitations,validateClaim,
 validateRecord,validateRecords,claimDisposition,aggregateView,aggregateRecords,validateAggregation,resolveRecord}
 from './rank-v3-evidence.mjs';
const source=(changes={})=>({key:'acute/0',section:'acute',index:0,text:'Akathisia improved within 2 days after drug initiation.',sourceSha256:'frozen',raw:{finding:'Akathisia improved within 2 days after drug initiation.',grade:'E2',context:{population:'human patients',latency:'2 days'},citations:[{id:'PMID:123',title:'Study',year:2001}]},...changes});
const claim=(changes={})=>({quote:'Akathisia improved',phenotype:'akathisia',subject:'Test agent',relation:'direct',domain:'human',kind:'benefit',states:['acute'],timingBasis:'Symptom onset within two days after drug initiation.',context:'Human observed symptom endpoint; no incidence inferred.',study:'PMID:123',citationIndices:[0],id:'test/acute/0#0',sourceId:'test/acute/0',...changes});
const input=(changes={})=>({id:'test',name:'Test agent',families:['Test family'],inputSha256:'original',files:{akathisia:{path:'pathways/akathisia/test.json'}},items:[source()],...changes});
const record=(changes={})=>({id:'test',inputSha256:'original',items:[{key:'acute/0',sourceSha256:'frozen',reason:'Observed human akathisia improvement with explicit onset.',claims:[claim()]}],graphReview:{graphs:'Full first graph read; no extra akathisia outcome.',graphs2:'Full second graph read; no extra akathisia outcome.'},omissions:[],duplicates:[],cautions:[],disagreements:[],...changes});
const view=(claims,changes={})=>aggregateView(claims,{state:'acute',domain:'human',mode:'direct',recordId:'test',...changes});

test('v3 has five timing lanes, explicit species domains, and independent axes',()=>{
 assert.deepEqual(STATE_KEYS,['acute','tardive','withdrawal','chronic_persistent','unspecified']);
 assert.deepEqual(DOMAINS,['human','animal','all']);assert.deepEqual(MODES,['direct','all']);assert.deepEqual(AXES,['benefit','harm','tolerability']);
});
test('canonical record hashes ignore property order but pin every substantive decision',()=>{
 assert.equal(canonicalRecordSha256({b:2,a:1}),canonicalRecordSha256({a:1,b:2}));
 const r=record();assert.notEqual(canonicalRecordSha256(r),canonicalRecordSha256({...r,cautions:['changed']}));
});
test('biomarker rationale and all substantive source fields survive source extraction',()=>{
 assert.equal(sourceText({marker:'ferritin',measure:'serum',rationale:'Association only, not intervention.'}),'ferritin — serum — Association only, not intervention.');
 const raw={states:Object.fromEntries(STATE_KEYS.filter(s=>s!=='unspecified').map(s=>[s,{findings:[]}])),mechanisms:[],biomarkers:[{marker:'marker',rationale:'Complete rationale.'}],human_reports:[],eps_inventory:[]};
 const items=extractSourceItems(raw);assert.equal(items.length,1);assert.equal(items[0].key,'bio/0');assert.ok(items[0].text.includes('Complete rationale.'));
});
test('exact quote validation tolerates ordinary whitespace, not paraphrase or truncation',()=>{
 const s=source({text:'Akathisia\n  improved within 2 days after drug initiation.'});assert.doesNotThrow(()=>validateClaim(claim(),s));
 assert.throws(()=>validateClaim(claim({quote:'Akathisia resolved'}),s),/exact.*substring/);
 assert.equal(normalizeWhitespace(' a\n b '),'a b');
});
test('full source suffix beyond old excerpt boundary is pinned by item fingerprints',()=>{
 const raw={finding:'x'.repeat(500)+' actual harmful result',grade:'E2',citations:[]};
 assert.notEqual(sha256(JSON.stringify(raw)),sha256(JSON.stringify({...raw,finding:raw.finding+' changed'})));
 assert.throws(()=>validateRecord(record({items:[{...record().items[0],sourceSha256:'changed'}]}),input()),/stale item/);
});
test('missing, duplicate, extra source decisions and zero-evidence records fail closed',()=>{
 assert.throws(()=>validateRecord(record({items:[]}),input()),/item coverage/);
 assert.throws(()=>validateRecord(record({items:[...record().items,...record().items]}),input()),/duplicate/);
 assert.throws(()=>validateRecords([], [input()]),/record coverage/);
 const empty=input({items:[]});const r=record({items:[]});assert.doesNotThrow(()=>validateRecords([r],[empty]));
});
test('original grade is preserved metadata, not a scoring weight or species oracle',()=>{
 const s=source({raw:{...source().raw,grade:'E1'}});const r=resolveRecord(record(),input({items:[s]}));
 assert.equal(r.items[0].originalGrade,'E1');assert.equal(view(r.claims).benefit,1);
 const ungraded=source({raw:{...source().raw,grade:''}});const u=resolveRecord(record(),input({items:[ungraded]}));assert.equal(view(u.claims).benefit,1);
});
test('dyskinesia, catalepsy, RLS/restlessness and biochemical findings cannot score akathisia',()=>{
 for(const phenotype of ['dyskinesia','tardive_dyskinesia','parkinsonism_catalepsy','restlessness_other','biomarker','receptor_signaling']){
  const c=claim({phenotype,states:[]});assert.equal(claimDisposition(c),'excluded_phenotype_domain');assert.equal(view([c]).benefit,0);
 }
});
test('assays, opposite ligand, target, inferred and background evidence never become observed agent support',()=>{
 for(const relation of ['target','opposite','inferred','background'])assert.equal(view([claim({relation})],{mode:'all'}).benefit,0);
 assert.equal(view([claim({domain:'assay'})],{domain:'all',mode:'all'}).benefit,0);
});
test('mechanism, unassessed and failed therapeutic endpoint remain distinct and unscored',()=>{
 for(const kind of ['mechanism','unassessed','efficacy_null','context']){
  const c=claim({kind,states:[]});assert.ok(claimDisposition(c).startsWith('excluded_kind'));assert.deepEqual([view([c]).benefit,view([c]).harm,view([c]).tolerability],[0,0,0]);
 }
});
test('benefit, harm and tolerability are independent, never netted',()=>{
 const c=[claim(),claim({id:'test/acute/1#0',sourceId:'test/acute/1',kind:'harm'}),claim({id:'test/acute/2#0',sourceId:'test/acute/2',kind:'tolerability_null'})];
 const v=view(c);assert.deepEqual([v.benefit,v.harm,v.tolerability],[1,1,1]);
});
test('dedup counts one study-claim cluster while retaining all source representations',()=>{
 const a=claim(),b=claim({id:'test/inv/0#0',sourceId:'test/inv/0'});const v=view([a,b]);
 assert.equal(v.benefit,1);assert.equal(v.drivers.benefit[0].members.length,2);assert.equal(v.drivers.benefit[0].sources.length,2);assert.equal(v.counts.claims,2);
});
test('known overlapping meta-analysis/trial aliases can conservatively share a canonical cluster',()=>{
 const a=claim({study:'trial',cluster:'overlapping-cohort'}),b=claim({study:'meta-analysis',cluster:'overlapping-cohort',id:'test/human/0#0',sourceId:'test/human/0'});
 const v=view([a,b]);assert.equal(v.benefit,1);assert.deepEqual(v.drivers.benefit[0].studies,['meta-analysis','trial']);
});
test('opposing outcomes of one study remain separate rather than canceling through deduplication',()=>{
 const v=view([claim(),claim({kind:'harm',id:'test/acute/0#1'})]);assert.equal(v.benefit,1);assert.equal(v.harm,1);
});
test('all/direct use identical uncapped aggregation; direct is always a subset',()=>{
 const direct=Array.from({length:7},(_,i)=>claim({study:'study'+i,id:'test/acute/'+i+'#0',sourceId:'test/acute/'+i}));
 const borrowed=claim({study:'borrowed',relation:'class',id:'test/inv/8#0',sourceId:'test/inv/8'});
 assert.equal(view([...direct,borrowed]).benefit,7);assert.equal(view([...direct,borrowed],{mode:'all'}).benefit,8);
 assert.equal(view(direct).drivers.benefit.length,7);
});
test('class and component observations are visible only in explicitly borrowed all-evidence view',()=>{
 for(const relation of ['class','component']){
  const c=claim({relation,subject:'Actually tested other ligand'});assert.equal(view([c]).benefit,0);assert.equal(view([c],{mode:'all'}).benefit,1);
 }
});
test('human and explicit animal akathisia-like endpoints remain separated by default',()=>{
 const human=claim(),animal=claim({phenotype:'akathisia_like',domain:'animal',id:'test/inv/0#0',sourceId:'test/inv/0',relation:'class'});
 assert.equal(view([human,animal],{mode:'all'}).benefit,1);assert.equal(view([human,animal],{domain:'animal',mode:'all'}).benefit,1);assert.equal(view([human,animal],{domain:'all',mode:'all'}).benefit,2);
 assert.equal(view([claim({domain:'animal',phenotype:'akathisia'})],{domain:'all'}).benefit,0);
});
test('unspecified timing is not multiplied into four named akathisia states',()=>{
 const c=claim({states:['unspecified'],timingBasis:'No onset or symptom duration supplied.'});
 for(const state of STATE_KEYS)assert.equal(view([c],{state}).benefit,state==='unspecified'?1:0);
 assert.throws(()=>validateClaim({...c,states:['acute','unspecified']},source()),/unspecified cannot coexist/);
});
test('phenotype/domain/kind and state combinations reject arbitrary motor timing',()=>{
 assert.throws(()=>validateClaim(claim({phenotype:'dyskinesia'}),source()),/invalid phenotype/);
 assert.throws(()=>validateClaim(claim({states:[]}),source()),/invalid phenotype/);
 assert.throws(()=>validateClaim(claim({kind:'mechanism'}),source()),/invalid phenotype/);
 assert.throws(()=>validateClaim(claim({states:['chronic_persistent']}),source()),/timing lacks source support/);
});
test('historical first-pass state errors stay inspectable but cannot resolve as accepted final claims',()=>{
 const r=record();r.items[0].claims[0]={...claim(),phenotype:'tremor',kind:'tolerability_null',states:['acute']};
 assert.throws(()=>validateRecord(r,input(),{semanticGuard:false}),/invalid phenotype/);
 assert.doesNotThrow(()=>validateRecord(r,input(),{semanticGuard:false,enforceStateContract:false}));
 assert.throws(()=>resolveRecord(r,input()),/invalid phenotype/);
 const changed=structuredClone(r);changed.items[0].sourceSha256='unreviewed';assert.throws(()=>validateRecord(changed,input(),{semanticGuard:false,enforceStateContract:false}),/stale item/);
});
test('a record epistemic status cannot invent benefit or suppress a reviewed sparse case',()=>{
 const r=resolveRecord(record(),input(),{statusByState:{acute:'insufficient'}});assert.equal(view(r.claims).benefit,1);
 const context=claim({phenotype:'parkinsonism_catalepsy',states:[]});assert.equal(view([context]).benefit,0);
});
test('citation traces preserve originals and validate selected index bounds',()=>{
 const r=resolveRecord(record(),input());assert.deepEqual(r.items[0].originalCitations,source().raw.citations);assert.deepEqual(r.claims[0].selectedCitations,source().raw.citations);
 assert.throws(()=>validateClaim(claim({citationIndices:[1]}),source()),/invalid citation/);assert.throws(()=>validateClaim(claim({citationIndices:[0,0]}),source()),/invalid citation/);
});
test('aggregation model retains zero rows and per-view maxima use actual units',()=>{
 const records=[{id:'one',claims:[claim()]},{id:'zero',claims:[]}];const out=aggregateRecords(records);
 assert.equal(out.records.length,2);assert.equal(out.records[1].views.acute.human.direct.benefit,0);assert.equal(out.maxima.acute.human.direct.benefit,1);assert.equal(out.maxima.withdrawal.human.direct.benefit,0);
});
function timingFixture(){
 const repeated=source({key:'inv/0',section:'inv',index:0,sourceSha256:'repeat',text:'Akathisia improved in the same study.',raw:{finding:'Akathisia improved in the same study.',grade:'E2',citations:source().raw.citations}});
 const inp=input({items:[source(),repeated]});
 const rec=record({items:[record().items[0],{key:'inv/0',sourceSha256:'repeat',reason:'Repeated claim has explicit one-hop timing source, not a new unspecified study.',claims:[claim({id:'test/inv/0#0',sourceId:'test/inv/0',timingSourceKeys:['acute/0']})]}]});
 return{inp,rec};
}
test('same-study repeated claim can use explicit independent timing source without a new unknown bucket',()=>{
 const{inp,rec}=timingFixture();assert.doesNotThrow(()=>validateRecord(rec,inp));const out=resolveRecord(rec,inp);
 assert.deepEqual(out.claims[1].timingSourceIds,['test/acute/0']);assert.equal(view(out.claims).benefit,1);assert.equal(view(out.claims).drivers.benefit[0].members.length,2);
});
test('explicit cross-record same-study timing is traced without importing a missing endpoint or agent event',()=>{
 const{inp,rec}=timingFixture();const anchor=record({id:'anchor',items:[structuredClone(rec.items[0])]});const anchorInput=input({id:'anchor',items:[structuredClone(inp.items[0])]});
 const target=record({id:'target',items:[structuredClone(rec.items[1])]});const targetInput=input({id:'target',items:[structuredClone(inp.items[1])]});target.items[0].claims[0].timingSourceKeys=['corpus/anchor/acute/0'];
 assert.doesNotThrow(()=>validateRecords([anchor,target],[anchorInput,targetInput]));
 const resolved=resolveRecord(target,targetInput,{}, {timingRecords:[anchor,target],timingInputs:[anchorInput,targetInput]});assert.deepEqual(resolved.claims[0].timingSourceIds,['anchor/acute/0']);assert.equal(view(resolved.claims).benefit,1);
 const aggregated=aggregateRecords([resolveRecord(anchor,anchorInput),resolved]);assert.doesNotThrow(()=>validateAggregation(aggregated));
 const lost=structuredClone(aggregated);lost.records[1].claims[0].timingSourceIds=['missing/source'];assert.throws(()=>validateAggregation(lost),/timing provenance/);
 const unknown=structuredClone(target);unknown.items[0].claims[0].timingSourceKeys=['corpus/unknown/acute/0'];assert.throws(()=>validateRecords([anchor,unknown],[anchorInput,targetInput]),/unknown/);
 const wrong=structuredClone(target);wrong.items[0].claims[0].subject='Untested different ligand';assert.throws(()=>validateRecords([anchor,wrong],[anchorInput,targetInput]),/same-study/);
 const cyclic=structuredClone(anchor);cyclic.items[0].claims[0].timingSourceKeys=['corpus/target/inv/0'];assert.throws(()=>validateRecords([cyclic,target],[anchorInput,targetInput]),/same-study/);
 const missing=structuredClone(targetInput);missing.items[0].text='Motor score improved in the same study.';const missingRecord=structuredClone(target);missingRecord.items[0].claims[0].quote='improved in the same study';assert.throws(()=>validateRecords([anchor,missingRecord],[anchorInput,missing]),/akathisia endpoint absent/);
});
test('timing provenance rejects self, unknown source, different actual study, subject, kind or state',()=>{
 for(const change of ['self','unknown','study','subject','kind','state']){const{inp,rec}=timingFixture();const repeated=rec.items[1].claims[0];
  if(change==='self')repeated.timingSourceKeys=['inv/0'];if(change==='unknown')repeated.timingSourceKeys=['acute/99'];
  if(change==='study')repeated.study='other-study';if(change==='subject')repeated.subject='Other actually tested ligand';if(change==='kind')repeated.kind='harm';if(change==='state')repeated.states=['tardive'];
  assert.throws(()=>validateRecord(rec,inp),undefined,change);
 }
});
test('real non-scoring target/background/opposite observations retain factual timing without gaining numeric support',()=>{
 for(const relation of ['target','background','opposite']){const{inp,rec}=timingFixture();for(const item of rec.items)item.claims[0].relation=relation;
  assert.doesNotThrow(()=>validateRecord(rec,inp));const resolved=resolveRecord(rec,inp);assert.deepEqual(resolved.claims[1].timingSourceIds,['test/acute/0']);
  const v=view(resolved.claims,{mode:'all',domain:'all'});assert.deepEqual([v.benefit,v.harm,v.tolerability],[0,0,0]);assert.ok(resolved.claims.every(c=>c.eligible===false));
 }
 const inferred=timingFixture();for(const item of inferred.rec.items)item.claims[0].relation='inferred';assert.throws(()=>validateRecord(inferred.rec,inferred.inp),/same-study/);
 const unsupported=timingFixture();for(const item of unsupported.rec.items)item.claims[0].relation='target';unsupported.inp.items[0].text='Akathisia improved.';unsupported.inp.items[0].raw.context={};assert.throws(()=>validateRecord(unsupported.rec,unsupported.inp),/timing lacks source support/);
 const absent=timingFixture();for(const item of absent.rec.items)item.claims[0].relation='target';absent.inp.items[1].text='Motor score improved.';absent.rec.items[1].claims[0].quote='improved';assert.throws(()=>validateRecord(absent.rec,absent.inp),/akathisia endpoint absent/);
});
test('shared overlap cluster is not permission to transfer timing between different studies',()=>{
 const{inp,rec}=timingFixture();rec.items[0].claims[0].cluster='known-overlap';rec.items[1].claims[0].cluster='known-overlap';rec.items[1].claims[0].study='different-included-trial';
 assert.throws(()=>validateRecord(rec,inp),/not an independent same-study/);
});
test('timing provenance rejects chains/cycles and cannot borrow an absent phenotype endpoint',()=>{
 const cycle=timingFixture();cycle.rec.items[0].claims[0].timingSourceKeys=['inv/0'];assert.throws(()=>validateRecord(cycle.rec,cycle.inp),/independent same-study/);
 const missing=timingFixture();missing.inp.items[1].text='Motor disability improved in the same study.';missing.rec.items[1].claims[0].quote='improved in the same study';assert.throws(()=>validateRecord(missing.rec,missing.inp),/akathisia endpoint absent/);
});
test('timing words about dosing, tardive dyskinesia or dechallenge do not establish akathisia state',()=>{
 for(const[text,state]of [['Drug-induced akathisia was described.','acute'],['Akathisia was unassessed; tardive dyskinesia improved.','tardive'],['Akathisia resolved after discontinuation.','withdrawal'],['Ten years of medication exposure; akathisia was reported.','chronic_persistent']]){
  const s=source({text,raw:{finding:text,citations:source().raw.citations}});const quote=text.includes('akathisia')?'akathisia':'Akathisia';assert.throws(()=>validateClaim(claim({quote,states:[state]}),s),/timing lacks source support/);
 }
});
test('explicit akathisia as sole/presenting manifestation OF opioid withdrawal is not rejected as dechallenge',()=>{
 for(const text of ['Akathisia as the sole presenting symptom of intrathecal (morphine) opioid withdrawal, resolving fully on opioid reinstatement.','Akathisia has been reported as the sole manifestation of intrathecal opioid withdrawal, resolving on reinstatement.']){
  const s=source({text,raw:{finding:text,context:{latency:'within days of reduction/cessation'},citations:source().raw.citations}});assert.doesNotThrow(()=>validateClaim(claim({quote:'Akathisia',kind:'harm',states:['withdrawal'],timingBasis:'Explicit manifestation of opioid withdrawal, relieved on reinstatement.'}),s));
 }
 for(const text of ['Akathisia symptoms resolved after drug withdrawal.','Akathisia was the only symptom of a drug reaction that resolved on withdrawal.','Akathisia was the sole symptom of the adverse reaction; withdrawal improved it.']){
  const s=source({text,raw:{finding:text,context:{},citations:source().raw.citations}});assert.throws(()=>validateClaim(claim({quote:'Akathisia',kind:'harm',states:['withdrawal']}),s),/timing lacks source support/);
 }
});
test('graph-only sources resolve exact pinned objects and full citation context',()=>{
 const edge={id:'p46',source:'compound',target:'akathisia',notes:'Akathisia improved in a human case; timing unspecified.',evidence:{grade:'E2',species:'human',inferred:false,citations:[{id:'PMID:11270931',title:'Case report',year:2001}]}};
 const graphs={graphs:{nodes:[],edges:[]},graphs2:{nodes:[],edges:[edge]}};const sources=extractGraphItems(graphs,'pira');assert.equal(sources.length,1);assert.equal(sources[0].key,'graphs2/edges/p46');assert.equal(sources[0].sourceSha256,sha256(JSON.stringify(edge)));assert.ok(graphLeafText(edge).join(' — ').includes(edge.notes));assert.equal(graphCitations(edge)[0].id,'PMID:11270931');
 const c=claim({quote:'Akathisia improved',states:['unspecified'],timingBasis:'Case lacks onset/duration.',study:'PMID:11270931'});
 const inp=input({id:'pira',items:[],graphSources:sources});const rec=record({id:'pira',items:[],graphItems:[{key:sources[0].key,sourceSha256:sources[0].sourceSha256,reason:'Graph-only observed case not in raw inventory.',claims:[c]}]});
 assert.doesNotThrow(()=>validateRecord(rec,inp));const result=resolveRecord(rec,inp);assert.equal(result.items[0].path,'pathways/graphs2/pira.json');assert.equal(result.items[0].originalGrade,'E2');assert.equal(result.items[0].originalCitations[0].id,'PMID:11270931');
 assert.throws(()=>validateRecord({...rec,graphItems:[{...rec.graphItems[0],sourceSha256:'bad'}]},inp),/stale item/);
});
