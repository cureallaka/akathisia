// Real Chrome/Edge raw-CDP verification of the ACTUAL served v3 ranking page.
// Node24+, no npm install, private disposable profile. No replacement application server.
import fs from 'node:fs';
import fsp from 'node:fs/promises';
import path from 'node:path';
import os from 'node:os';
import {spawn,spawnSync} from 'node:child_process';
import {fileURLToPath} from 'node:url';
import {createHash} from 'node:crypto';
import {setTimeout as delay} from 'node:timers/promises';
const PW=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
// Report + screenshot go to the OS temp dir unless --bank is given; --bank overwrites the banked
// repass-v3-20261015/browser-validation.json + browser-verification.png (re-banking only; 2026-10-16).
const ARGS=process.argv.slice(2);const BANK=ARGS.includes('--bank');
const OUT=BANK?path.join(PW,'rank/repass-v3-20261015'):path.join(os.tmpdir(),'vendor-analysis-rank-v3-check');
const ROOT=path.resolve(PW,'..');const hash=value=>createHash('sha256').update(value).digest('hex');
const url=new URL(ARGS.find(arg=>!arg.startsWith('--'))||'http://127.0.0.1:8765/akathisia-rank.html');
if(!['http:','https:'].includes(url.protocol))throw Error('Target must be HTTP(S)');
const STATES=['acute','tardive','withdrawal','chronic_persistent','unspecified'];
const DOMAINS=['human','animal','all'],MODES=['direct','all'],AXES=['benefit','harm','tolerability'];
const report={version:3,status:'running',url:url.href,assertions:0,combinations:[],scenarios:[],diagnostics:{exceptions:[],consoleErrors:[],httpErrors:[],failedRequests:[]},screenshots:[],cleanup:{browserStopped:false,profileRemoved:false},limitations:['UI counts are checked against reviewed supplied data; this does not independently verify every primary citation.','External citations are syntax-validated, not all network-fetched.']};
let child,profile,logFd,cdp,page,loaded=false;
const check=(ok,message,detail)=>{if(!ok)throw Error(message+(detail===undefined?'':'\n'+JSON.stringify(detail)));report.assertions++;};
async function until(label,fn,ms=15000){const start=Date.now();let last;while(Date.now()-start<ms){try{const x=await fn();if(x)return x;}catch(e){last=e;}await delay(80);}throw Error('Timeout: '+label+(last?' '+last.message:''));}
class CDP{
 constructor(socket){this.socket=socket;this.n=0;this.pending=new Map();this.events=new Map();socket.addEventListener('message',e=>{const m=JSON.parse(typeof e.data==='string'?e.data:Buffer.from(e.data).toString());if(m.id!==undefined){const p=this.pending.get(m.id);if(!p)return;clearTimeout(p.timer);this.pending.delete(m.id);m.error?p.reject(Error(p.method+': '+m.error.message)):p.resolve(m.result||{});}else for(const fn of this.events.get((m.sessionId||'')+':'+m.method)||[])fn(m.params||{});});socket.addEventListener('close',()=>{for(const p of this.pending.values()){clearTimeout(p.timer);p.reject(Error('CDP closed'));}this.pending.clear();});}
 static async connect(url){const socket=new WebSocket(url);await new Promise((resolve,reject)=>{socket.addEventListener('open',resolve,{once:true});socket.addEventListener('error',reject,{once:true});});return new CDP(socket);}
 send(method,params={},sessionId){const id=++this.n;return new Promise((resolve,reject)=>{const timer=setTimeout(()=>{this.pending.delete(id);reject(Error('CDP timeout '+method));},15000);this.pending.set(id,{resolve,reject,timer,method});this.socket.send(JSON.stringify({id,method,params,...(sessionId?{sessionId}:{})}));});}
 on(method,fn,sessionId){const key=(sessionId||'')+':'+method;if(!this.events.has(key))this.events.set(key,[]);this.events.get(key).push(fn);}
 session(id){return{send:(method,params)=>this.send(method,params,id),on:(method,fn)=>this.on(method,fn,id)};}
}
async function evaluate(fn,...args){const r=await page.send('Runtime.evaluate',{expression:`(${fn.toString()})(...${JSON.stringify(args)})`,returnByValue:true,awaitPromise:true});if(r.exceptionDetails)throw Error(r.exceptionDetails.exception?.description||r.exceptionDetails.text);return r.result?.value;}
async function frames(){await evaluate(()=>new Promise(resolve=>requestAnimationFrame(()=>requestAnimationFrame(resolve))));}
async function browser(){
 const candidates=[process.env.CHROME_PATH,process.env.EDGE_PATH,'C:/Program Files/Google/Chrome/Application/chrome.exe','C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe'].filter(Boolean);
 const exe=candidates.find(p=>fs.existsSync(p));if(!exe)throw Error('No installed Chrome/Edge');
 profile=await fsp.mkdtemp(path.join(os.tmpdir(),'akathisia-v3-browser-'));logFd=fs.openSync(path.join(profile,'browser.log'),'a');
 child=spawn(exe,['--headless=new','--remote-debugging-port=0','--remote-debugging-address=127.0.0.1','--user-data-dir='+profile,'--no-first-run','--no-default-browser-check','--disable-extensions','--disable-background-networking','--disable-sync','--disable-component-update','--noerrdialogs','--window-size=2000,1400','about:blank'],{stdio:['ignore','ignore',logFd],windowsHide:true});
 let spawnError;child.once('error',e=>spawnError=e);
 const portInfo=await until('private Chrome CDP port',async()=>{if(spawnError)throw spawnError;if(child.exitCode!==null)throw Error('Browser exited '+child.exitCode);try{const text=await fsp.readFile(path.join(profile,'DevToolsActivePort'),'utf8');const[port,endpoint]=text.trim().split(/\r?\n/);return /^\d+$/.test(port)&&endpoint?{port,endpoint}:false;}catch{return false;}});
 cdp=await CDP.connect(`ws://127.0.0.1:${portInfo.port}${portInfo.endpoint}`);const version=await cdp.send('Browser.getVersion');report.browser={executable:exe,...version};
 const{targetId}=await cdp.send('Target.createTarget',{url:'about:blank'});const{sessionId}=await cdp.send('Target.attachToTarget',{targetId,flatten:true});page=cdp.session(sessionId);
 page.on('Runtime.exceptionThrown',e=>report.diagnostics.exceptions.push(e.exceptionDetails));
 page.on('Runtime.consoleAPICalled',e=>{if(['error','assert'].includes(e.type))report.diagnostics.consoleErrors.push(e.args.map(a=>a.value??a.description));});
 page.on('Network.responseReceived',e=>{if(e.response.status>=400&&!e.response.url.endsWith('/favicon.ico'))report.diagnostics.httpErrors.push({url:e.response.url,status:e.response.status});});
 page.on('Network.loadingFailed',e=>report.diagnostics.failedRequests.push(e));
 await page.send('Page.enable');await page.send('Runtime.enable');await page.send('Network.enable');await page.send('Network.setCacheDisabled',{cacheDisabled:true});await page.send('Emulation.setDeviceMetricsOverride',{width:2000,height:1400,deviceScaleFactor:1,mobile:false});
 const nav=await page.send('Page.navigate',{url:url.href});check(!nav.errorText,'Page navigation failed',nav);
 await until('served v3 controls and all119 records',()=>evaluate(()=>document.readyState==='complete'&&window.AKATHISIA_RANK?.version===3&&document.querySelectorAll('#tb tr[data-id]').length===119));loaded=true;await frames();
}
async function setView(state,domain,mode,axis){await evaluate((state,domain,mode,axis)=>{document.querySelector(`#tabs button[data-k="${state}"]`).click();for(const[id,value]of[['fDomain',domain],['fMode',mode],['fSort',axis]]){const e=document.getElementById(id);e.value=value;e.dispatchEvent(new Event('change',{bubbles:true}));}},state,domain,mode,axis);await frames();}
async function snapshot(){return evaluate(()=>({
 state:document.querySelector('#tabs button[aria-selected="true"]')?.dataset.k||document.querySelector('#tabs button.on')?.dataset.k,
 tabs:[...document.querySelectorAll('#tabs button[data-k]')].map(b=>b.dataset.k),domain:document.querySelector('#fDomain').value,mode:document.querySelector('#fMode').value,axis:document.querySelector('#fSort').value,hash:location.hash,
 rows:[...document.querySelectorAll('#tb tr[data-id]')].map(r=>{const q=r.querySelector('.top-driver .driver-quote');return{id:r.dataset.id,rank:r.querySelector('.rk')?.textContent.trim(),scores:Object.fromEntries(['benefit','harm','tolerability'].map(a=>[a,Number(r.querySelector('.score-'+a)?.dataset.value)])),driver:r.querySelector('.top-driver')?.innerText||'',quote:q?.innerText||'',quoteVisible:!!q&&q.getClientRects().length>0&&getComputedStyle(q).display!=='none'&&getComputedStyle(q).visibility!=='hidden'&&!q.closest('details:not([open])'),details:!!r.querySelector('.record-details')};}),
 top:document.querySelector('#top5')?.textContent||'',topIDs:[...document.querySelectorAll('#top5 button[data-jump]')].map(b=>b.dataset.jump),nosig:document.querySelector('#nosig')?.textContent||'',warnings:[...document.querySelectorAll('.hyp,.derived')].map(e=>e.textContent),body:document.body.innerText,
 notice:document.querySelector('#dataNotice')?.textContent||''}));}
async function allViews(data){
 const byId=new Map(data.records.map(r=>[r.id,r]));
 for(const state of STATES)for(const domain of DOMAINS)for(const mode of MODES)for(const axis of AXES){
  await setView(state,domain,mode,axis);const s=await snapshot();
  check(JSON.stringify(s.tabs)===JSON.stringify(STATES),'Five timing tabs including unspecified required',s.tabs);
  check(s.state===state&&s.domain===domain&&s.mode===mode&&s.axis===axis,'Stale state/filter selection',{state,domain,mode,axis,s});
  check(s.rows.length===119&&new Set(s.rows.map(r=>r.id)).size===119,'All119 including zero evidence must remain discoverable');
  check(s.hash.includes(state)&&s.hash.includes(domain)&&s.hash.includes(mode)&&s.hash.includes(axis),'Canonical hash missing view',s.hash);
  let previous=Infinity,positive=0;
  for(const row of s.rows){const r=byId.get(row.id);check(!!r,'Unknown row '+row.id);const v=r.views[state][domain][mode];for(const a of AXES)check(row.scores[a]===v[a],`Stale ${state}/${domain}/${mode}/${row.id}/${a}`);
   check(v[axis]<=previous,'Sort must follow selected axis');previous=v[axis];check(v[axis]>0?Number(row.rank)===++positive:/^[—–-]$/.test(row.rank),'Zero rows cannot get numeric rank',row);
   check(row.details,'Source/context details missing '+row.id);
   if(v[axis]>0){const representative=v.drivers[axis][0]?.representative;check(!!representative,'Positive count lacks representative');check(row.driver.includes(representative.subject),'Top driver lacks actual tested subject '+row.id);check(row.quoteVisible&&row.quote.includes(representative.quote),'Top driver quote must be actually rendered outside collapsed details '+row.id);}
  }
  check(JSON.stringify(s.topIDs)===JSON.stringify(s.rows.filter(r=>byId.get(r.id).views[state][domain][mode][axis]>0).slice(0,5).map(r=>r.id)),'Coverage leaders must follow positive selected-axis ordering');
  if(!positive)check(/no positive|no eligible|none/i.test(s.top),'Empty coverage leaders need explicit text');
  check(s.warnings.length>=2&&s.warnings.every(w=>w.length>40),'Visible research/derived warnings required');
  check(/no eligible evidence scored|unknown/i.test(s.nosig),'Unknown zero interpretation missing');
  report.combinations.push({state,domain,mode,axis,rows:s.rows.length,positive});
 }
 check(report.combinations.length===90,'Must check all5×3×2×3 combinations');
}
async function inspectRecord(id){await evaluate(id=>{const r=[...document.querySelectorAll('#tb tr[data-id]')].find(r=>r.dataset.id===id);if(!r)throw Error('Record missing '+id);const d=r.querySelector('.record-details');d.open=true;},id);await frames();await evaluate(id=>{const r=[...document.querySelectorAll('#tb tr[data-id]')].find(r=>r.dataset.id===id);for(const d of r.querySelectorAll('details'))d.open=true;},id);await frames();return evaluate(id=>{const r=[...document.querySelectorAll('#tb tr[data-id]')].find(r=>r.dataset.id===id);return{html:r.innerHTML,text:r.innerText,links:[...r.querySelectorAll('a[href]')].map(a=>({href:a.getAttribute('href'),target:a.target,rel:a.rel})),sourceDetails:r.querySelectorAll('details').length};},id);}
async function scenarios(data){
 await setView('acute','human','direct','harm');let s=await snapshot();check(s.rows.length===119,'Default human/direct discovery coverage');
 for(const id of ['a2a','kw6356','istra','5ht5a','isrib','klow','tudca']){const row=s.rows.find(r=>r.id===id);check(!!row,'Zero/context record disappeared '+id);const d=await inspectRecord(id);check(/source|item|review/i.test(d.text),'No source context '+id);check(/unknown|no eligible|unassessed|mechanis/i.test(d.text),'Missing qualification '+id);check(d.links.some(a=>a.href.includes('pathways/akathisia/'+id+'.json')),'Raw source link missing '+id);}
 const kw=await inspectRecord('kw6356');check(/dyskinesia/i.test(kw.text),'KW mixed dyskinesia context omitted');check(/Bonaventura|heteromer|heterotetramer|alloster/i.test(kw.text),'KW shared-target caution omitted');
 for(const id of ['pira','hbt1']){const d=await inspectRecord(id);check(d.links.some(a=>a.href.includes('pathways/graphs2/'+id+'.json')),'Graph-only source link missing '+id);}
 // Positive search and accessible skip navigation must not alter the selected view.
 await evaluate(()=>{const e=document.querySelector('#fSearch');e.value='KW-6356';e.dispatchEvent(new Event('input',{bubbles:true}));});await frames();s=await snapshot();check(s.rows.length===1&&s.rows[0].id==='kw6356','Positive name search must locate the named record');
 await evaluate(()=>{const e=document.querySelector('#fSearch');e.value='';e.dispatchEvent(new Event('input',{bubbles:true}));});await frames();
 await setView('withdrawal','animal','all','harm');const beforeSkip=await snapshot();await evaluate(()=>document.querySelector('.skip').click());await frames();s=await snapshot();check(s.state===beforeSkip.state&&s.domain===beforeSkip.domain&&s.mode===beforeSkip.mode&&s.axis===beforeSkip.axis&&s.hash===beforeSkip.hash,'Skip link must preserve all filters/hash');check(await evaluate(()=>document.activeElement?.id==='rankPanel'),'Skip link must focus the evidence panel');
 // Actual input control empty-search rendering; no filesystem/source mutation.
 await evaluate(()=>{const e=document.querySelector('#fSearch');e.value='__NO_MATCHING_RECORD_7ab49__';e.dispatchEvent(new Event('input',{bubbles:true}));});await frames();check(await evaluate(()=>!!document.querySelector('#tb .empty')&&document.querySelectorAll('#tb tr[data-id]').length===0),'Empty search must explain no matches');
 await evaluate(()=>{const e=document.querySelector('#fSearch');e.value='';e.dispatchEvent(new Event('input',{bubbles:true}));});await frames();check((await snapshot()).rows.length===119,'Search clear must restore all119');
 const before=await evaluate(()=>({theme:document.documentElement.dataset.theme,bg:getComputedStyle(document.body).backgroundColor}));await evaluate(()=>document.querySelector('#thm').click());await frames();const after=await evaluate(()=>({theme:document.documentElement.dataset.theme,bg:getComputedStyle(document.body).backgroundColor}));check(after.theme!==before.theme&&after.bg!==before.bg,'Theme toggle must change rendered colors');
 await page.send('Page.reload',{ignoreCache:true});await until('v3 reload',()=>evaluate(()=>document.readyState==='complete'&&document.querySelectorAll('#tb tr[data-id]').length===119));await frames();check((await evaluate(()=>document.documentElement.dataset.theme))===after.theme,'Theme persistence on reload');
 await evaluate(()=>{location.hash='#unspecified.animal.all.benefit';});await frames();s=await snapshot();check(s.domain==='animal'&&s.mode==='all'&&s.axis==='benefit'&&s.hash.includes('unspecified'),'Hash navigation must select all view dimensions');
 await evaluate(()=>{location.hash='#acute.direct.pro';});await frames();s=await snapshot();check(s.axis==='harm'&&s.domain==='human'&&s.mode==='direct','Legacy pro hash must map to human/direct harm');
 // Real browser history must restore complete view state, not only the URL text.
 for(const hash of ['#acute.human.direct.benefit','#tardive.animal.all.harm','#unspecified.human.all.tolerability']){await evaluate(hash=>{location.hash=hash;},hash);await until('hash view '+hash,()=>evaluate(hash=>location.hash===hash&&document.querySelector('#fSort').value===hash.split('.').at(-1),hash));await frames();}
 await evaluate(()=>history.back());await until('history back view',()=>evaluate(()=>location.hash==='#tardive.animal.all.harm'&&document.querySelector('#fDomain').value==='animal'&&document.querySelector('#fMode').value==='all'&&document.querySelector('#fSort').value==='harm'));await frames();
 await evaluate(()=>history.forward());await until('history forward view',()=>evaluate(()=>location.hash==='#unspecified.human.all.tolerability'&&document.querySelector('#fDomain').value==='human'&&document.querySelector('#fSort').value==='tolerability'));await frames();
 await setView('unspecified','human','all','harm');await inspectRecord('hbt1');await inspectRecord('pira');await inspectRecord('h1a');
 check(await evaluate(()=>{const a=document.querySelector('article[data-claim-id="h1a/graphs2/edges/p31#0"]');const d=a&&[...a.querySelectorAll('details')].find(d=>d.firstElementChild?.textContent.startsWith('Claim citations / links'));return !!d&&d.querySelector('li')?.value===3&&d.querySelector('li').innerText.includes('[3]');}), 'Selected citation must preserve original index3 rather than renumber0');
 const links=await evaluate(()=>[...document.querySelectorAll('a[href]')].map(a=>({href:a.getAttribute('href'),target:a.target,rel:a.rel})));
 const local=new Set();for(const l of links){check(!/^(javascript|data):/i.test(l.href),'Unsafe data href',l.href);const u=new URL(l.href,url);if(l.target==='_blank')check(/noopener|noreferrer/.test(l.rel),'Newtab link must isolate opener');if(u.origin===url.origin){u.hash='';local.add(u.href);}}
 for(const href of local){const response=await fetch(href,{method:'HEAD',signal:AbortSignal.timeout(15000)});check(response.ok,'Served local source/report link missing',{href,status:response.status});await response.body?.cancel();}
 report.localLinksChecked=local.size;
 // Disposable-browser-only malformed-data fixture: actual served files are never changed.
 const injected=await page.send('Page.addScriptToEvaluateOnNewDocument',{source:"(()=>{let value;Object.defineProperty(window,'AKATHISIA_RANK',{configurable:true,get(){return value},set(v){if(v?.version===3&&Array.isArray(v.records))v.records.pop();value=v;}});})();"});
 try{await page.send('Page.reload',{ignoreCache:true});await until('fail-closed malformed data',()=>evaluate(()=>document.readyState==='complete'&&window.AKATHISIA_RANK?.records?.length===118&&!document.querySelector('#dataNotice').hidden&&document.querySelector('#fMode').disabled&&document.querySelectorAll('#tb tr[data-id]').length===0));check(await evaluate(()=>/requires reviewed|rebuild|119/i.test(document.querySelector('#dataNotice').innerText)),'Malformed118-record data must show explicit rebuild notice, not partial ranking');}
 finally{await page.send('Page.removeScriptToEvaluateOnNewDocument',{identifier:injected.identifier});await page.send('Page.reload',{ignoreCache:true});await until('restore exact real119 build',()=>evaluate(()=>document.readyState==='complete'&&window.AKATHISIA_RANK?.records?.length===119&&document.querySelectorAll('#tb tr[data-id]').length===119&&!document.querySelector('#fMode').disabled));await frames();}
 report.scenarios.push('positive name search','skip-link preserves view and focuses panel','browser history back/forward','original selected citation index3','browser-only malformed118-record rejection and real119 restoration','all119 discoverable including zero-old-anchor records','A2A/KW/istradefylline phenotype, unknown and mechanism details','piracetam/HBT1 supplemental graph source traces','empty search and full restoration','theme rendered toggle and persisted reload','canonical and legacy hash navigation','served same-origin source/report links');
}
async function crossPageCoverage(){
 const mpr=new URL('akathisia-mpr.html',url);
 await page.send('Page.navigate',{url:mpr.href});
 await until('MPR unique coverage link',()=>evaluate(()=>!!document.querySelector('a[href="akathisia-rank.html?record=ss31#unspecified.human.direct.tolerability"]')));
 check(await evaluate(()=>window.MPR_DATA.v3Coverage.ss31===3),'MPR SS-31 coverage must count three unique clusters');
 await evaluate(()=>document.querySelector('a[href="akathisia-rank.html?record=ss31#unspecified.human.direct.tolerability"]').click());
 await until('linked rank record opened',()=>evaluate(()=>location.search==='?record=ss31'&&document.querySelector('tr[data-id="ss31"] .record-details')?.open));
 check(await evaluate(()=>location.hash==='#unspecified.human.direct.tolerability'&&document.querySelector('tr[data-id="ss31"]').classList.contains('highlight')),'MPR link must select the matching view and open the named record');
 check(await evaluate(()=>{const notice=document.querySelector('#scopeNotice');return !!notice&&[119,241,122].every(n=>notice.textContent.includes(String(n)))&&!!notice.querySelector('a[href="akathisia-v2.html"]');}),'Rank must disclose its partial review and link the full evidence corpus');
 report.scenarios.push('MPR deduplicated coverage links to matching view and open compound','partial rank scope notice');
 await page.send('Page.navigate',{url:url.href});
 await until('rank restored after cross-page check',()=>evaluate(()=>document.querySelectorAll('#tb tr[data-id]').length===119));
}
async function screenshot(){await evaluate(()=>{window.scrollTo(0,0);const w=document.querySelector('.wrapT');w.scrollLeft=0;w.scrollTop=0;});await frames();const{data}=await page.send('Page.captureScreenshot',{format:'png',fromSurface:true,captureBeyondViewport:false});const p=path.join(OUT,'browser-verification.png');await fsp.writeFile(p,Buffer.from(data,'base64'));report.screenshots.push(p);}
async function cleanup(){
 report.cleanup.profileCreated=!!profile;
 if(cdp){try{await cdp.send('Browser.close');}catch{}try{cdp.socket.close();}catch{}}
 if(child?.pid&&child.exitCode===null){
  await Promise.race([new Promise(resolve=>child.once('exit',resolve)),delay(1500)]);
  if(child.exitCode===null){const result=spawnSync('taskkill.exe',['/PID',String(child.pid),'/T','/F'],{stdio:'ignore',windowsHide:true});report.cleanup.forcedKillStatus=result.status;await Promise.race([new Promise(resolve=>child.once('exit',resolve)),delay(2500)]);}
 }
 report.cleanup.browserStopped=!child?.pid||child.exitCode!==null||child.signalCode!==null;
 if(logFd!==undefined){try{fs.closeSync(logFd);}catch{}}
 if(profile){try{await fsp.rm(profile,{recursive:true,force:true,maxRetries:8,retryDelay:150});report.cleanup.profileRemoved=true;}catch(e){report.cleanup.error=e.message;}}else report.cleanup.profileRemoved=true;
}
try{
 const localScript=fs.readFileSync(path.join(ROOT,'akathisia-rank-data.js')),localHTML=fs.readFileSync(path.join(ROOT,'akathisia-rank.html'));const scriptText=localScript.toString('utf8');const approvedData=JSON.parse(scriptText.slice(scriptText.indexOf('=')+1).replace(/;\s*$/,''));
 check(approvedData.version===3&&approvedData.records?.length===119,'Local approved v3 build required before browser test');const approvedReconciled=hash(fs.readFileSync(path.join(PW,'rank/repass-v3-20261015/reconciled.json')));check(approvedData.method?.reconciledSha256===approvedReconciled,'Local data is not bound to current approved reconciled bytes');
 report.servedIdentity={htmlSha256:hash(localHTML),dataSha256:hash(localScript),reconciledSha256:approvedReconciled};
 for(const[resource,expected]of [[url.href,localHTML],[new URL('akathisia-rank-data.js',url).href,localScript]]){const response=await fetch(resource,{signal:AbortSignal.timeout(15000)});check(response.ok,'Approved served artifact inaccessible',{resource,status:response.status});const content=Buffer.from(await response.arrayBuffer());check(hash(content)===hash(expected),'Wrong/stale served root or artifact bytes',{resource,expected:hash(expected),served:hash(content)});}
 await browser();const data=await evaluate(()=>window.AKATHISIA_RANK);check(data.version===3&&data.records.length===119,'Actual served payload is not complete v3');check(JSON.stringify(data)===JSON.stringify(approvedData),'Browser payload differs from exact approved local script');report.generated=data.generated;report.coverage=data.coverage;
 await allViews(data);await scenarios(data);await crossPageCoverage();await screenshot();for(const[k,v]of Object.entries(report.diagnostics))check(v.length===0,'Browser diagnostics '+k,v);report.status='passed';
}catch(e){report.status='failed';report.error=e.stack||String(e);console.error(report.error);if(loaded)try{await screenshot();}catch{}process.exitCode=1;
}finally{await cleanup();if(report.status==='passed'&&(!report.cleanup.browserStopped||!report.cleanup.profileRemoved)){report.status='failed';report.error='Private browser/profile cleanup not confirmed: '+JSON.stringify(report.cleanup);process.exitCode=1;console.error(report.error);}if(report.status==='passed')console.log('PASS: '+report.combinations.length+' views, '+report.assertions+' assertions; private browser/profile cleanup confirmed at '+url.href);await fsp.mkdir(OUT,{recursive:true});await fsp.writeFile(path.join(OUT,'browser-validation.json'),JSON.stringify(report,null,2)+'\n');}
