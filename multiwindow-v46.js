/* Character Bookshelf 4.6 Full Test 2. Local-only workspace coordination.
   Full mode owns the entire library exclusively. Parallel mode permits only
   character-profile transactions; other workspace writes are deliberately gated.
   Existing library JSON formats are unchanged. */
(() => {
'use strict';
const VERSION='4.6 Full Test 2', win=crypto.randomUUID(), namespace='cb46:'+location.pathname.replace(/index\.html$/,'').replace(/\/$/,'')+':';
let mode=null, library=null, rawRoot=null, releaseLease=null, leaseTask=null, channel=null, conflict=null, opening=false, syncing=false, needsSync=false, syncTimer=null, busy=false, base=null, baseId=null, pendingChild=null, lastJournalError=false, navBusy=0, syncGeneration=0, pinnedWriter=null, refreshJob=null;
const children=new Map(), wrapped=new WeakMap(), rawByWrapper=new WeakMap(), pendingPaths=new Set();
const validMode=x=>["full","parallel","view"].includes(x);
let manualSync=false;
const $=id=>document.getElementById(id), raw=h=>rawByWrapper.get(h)||h;
const keyFor=(id,part)=>'character-bookshelf-v46:'+id+':'+part;
const libraryId=m=>{if(typeof m?.createdAt!=='string'||!m.createdAt)throw Error('This library has no stable creation identity. Full Test 2 cannot safely coordinate it.');return m.createdAt;};
const deny=()=>{throw new DOMException('This window is read-only outside its permitted profile editor. Use a separate Full editing session.','NotAllowedError');};
const missing=e=>e?.name==='NotFoundError';
function readonly(h){
 if(!h)return h;h=raw(h);if(wrapped.has(h))return wrapped.get(h);
 const p={get name(){return h.name;},get kind(){return h.kind;},queryPermission:(o)=>h.queryPermission?.(mode==='view'?{mode:'read'}:o)??Promise.resolve('granted'),requestPermission:(o)=>h.requestPermission?.(mode==='view'?{mode:'read'}:o)??Promise.resolve('granted'),isSameEntry:x=>h.isSameEntry(raw(x))};
 if(h.kind==='directory'){
  p.getDirectoryHandle=async(name,opts)=>readonly(await h.getDirectoryHandle(name));
  p.getFileHandle=async(name,opts)=>readonly(await h.getFileHandle(name));
  p.resolve=x=>h.resolve(raw(x));p.removeEntry=async()=>deny();
  p.entries=async function*(){for await(const [n,x] of h.entries())yield [n,readonly(x)];};
  p.values=async function*(){for await(const x of h.values())yield readonly(x);};
  p.keys=async function*(){for await(const [n] of h.entries())yield n;};p[Symbol.asyncIterator]=p.entries;
 }else{p.getFile=()=>h.getFile();p.createWritable=async()=>deny();p.remove=async()=>deny();}
 wrapped.set(h,p);rawByWrapper.set(p,h);return p;
}
async function readBytes(h){return new Uint8Array(await (await h.getFile()).arrayBuffer());}
async function verifyWrite(h,bytes){const w=await h.createWritable();try{await w.write(bytes);await w.close();}catch(e){try{await w.abort();}catch{}throw e;}if(!sameBytes(await readBytes(h),bytes))throw Error('Read-back verification failed. The draft remains available.');}
function lockName(part){return keyFor(library,part);}
async function lease(id,wanted){
 if(!navigator.locks)throw Error('Web Locks is unavailable. Use current Edge or Chrome on HTTPS.');
 if(wanted==='view')return true;
 let acquired;const ready=new Promise(r=>acquired=r);let release;
 const hold=new Promise(r=>release=r);
 const task=navigator.locks.request(keyFor(id,'session'),{mode:wanted==='full'?'exclusive':'shared',ifAvailable:true},async l=>{acquired(!!l);if(l)await hold;});
 task.catch(()=>acquired(false));
 if(!await ready){release();return false;}
 releaseLease=release;leaseTask=task;return true;
}
function release(){pendingPaths.clear();needsSync=false;manualSync=false;clearTimeout(syncTimer);releaseLease?.();releaseLease=null;leaseTask=null;channel?.close();channel=null;mode=null;library=null;rawRoot=null;base=null;baseId=null;conflict=null;}
async function resolveSelected(selected,wanted){
 if(!navigator.locks)throw Error('Web Locks is unavailable. Use current Edge or Chrome on HTTPS.');
 if(wanted==='full')return navigator.locks.request('character-bookshelf-v46:initialize',()=>resolveLibraryLocation(selected));
 const read=async root=>{const manifest=JSON.parse(await (await (await root.getFileHandle('character-archive-manifest.json')).getFile()).text());validateManifest(manifest);return {root,manifest,existing:true,direct:root===selected};};
 try{return await read(selected);}catch(e){if(!missing(e))throw e;}
 const found=[];for(const name of ['Character Bookshelf','Character Archive'])try{found.push(await selected.getDirectoryHandle(name));}catch(e){if(!missing(e))throw e;}
 if(found.length!==1)throw Error('Select an existing library folder directly. Only Full editing can initialize a new library.');return read(found[0]);
}
async function connect(root,manifest,wanted){
 if(!validMode(wanted))throw Error('Choose a valid workspace mode.');
 if(mode)throw Error('A library is already connected. Open a fresh window to change library or editing mode.');
 const id=libraryId(manifest);
 if(!await lease(id,wanted))throw Error('This library is already open in an incompatible editing mode. Close its editing windows or choose View only.');
 mode=wanted;library=id;rawRoot=raw(root);
 try{channel=new BroadcastChannel(keyFor(id,'updates'));channel.onmessage=e=>{if(e.data?.from!==win&&e.data?.library===library&&e.data?.kind==='changed'){if(typeof e.data.path==='string'&&/\/revisions\//.test(e.data.path))return;pendingPaths.add(typeof e.data.path==='string'?e.data.path:null);needsSync=true;syncGeneration++;updateBanner();scheduleSync();}};}catch(e){release();throw Error('Cross-window messaging is unavailable.');}
 document.body.dataset.cb46Mode=mode;if($('cb46ChildMode')){$('cb46ChildMode').value=mode==='parallel'?'parallel':'view';$('cb46ChildMode').disabled=mode!=='parallel';}updateBanner();return mode==='full'?root:readonly(root);
}
function modeLabel(){return mode==='full'?'Full editing · exclusive':mode==='parallel'?'Parallel profiles · other workspaces read-only':mode==='view'?'View only':'Not connected';}
function compareProfiles(local,saved){const a=new Map(),b=new Map();const walk=(v,p,m)=>{if(v&&typeof v==='object'&&!Array.isArray(v)&&Object.keys(v).length){for(const k of Object.keys(v))walk(v[k],[...p,k],m);}else m.set(p.join(' / '),v);};walk(local,[],a);walk(saved,[],b);const paths=[...new Set([...a.keys(),...b.keys()])].filter(k=>k!=='updatedAt'&&JSON.stringify(a.get(k))!==JSON.stringify(b.get(k)));const label=k=>k.split(' / ').map(x=>x.replace(/([a-z])([A-Z])/g,'$1 $2').replace(/^./,c=>c.toUpperCase())).join(' / ');const format=(m,k)=>label(k)+'\n'+(!m.has(k)?'(not present)':typeof m.get(k)==='string'?m.get(k)||'(empty)':JSON.stringify(m.get(k),null,2));return paths.length?[paths.map(k=>format(a,k)).join('\n\n'),paths.map(k=>format(b,k)).join('\n\n')]:['No differing profile fields. Saved metadata may have changed.','No differing profile fields.'];}
function updateBanner(){
 if(!$('cb46Status'))return;const label=modeLabel();if($('cb46Status').textContent!==label)$('cb46Status').textContent=label;const syncLabel=(manualSync?'Changes elsewhere · Sync from disk':needsSync?'Newer saved data available':'')+(lastJournalError?' · browser draft journal unavailable':'');if($('cb46SyncStatus').textContent!==syncLabel)$('cb46SyncStatus').textContent=syncLabel;
 $('cb46Toolbar').hidden=!mode;$('cb46Snapshot').hidden=mode==='full';$('cb46Open').disabled=!state.root||!state.writer;$('cb46OpenMaps').hidden=true;
 $('cb46TreeNew').hidden=mode!=='parallel';$('cb46TreeOpenHint').hidden=mode!=='parallel';
 $('cb46Conflict').hidden=!conflict;$('cb46Refresh').disabled=!!syncing;
 if(conflict){$('cb46ConflictText').textContent='Another window saved this character first. Your local draft is retained. Compare the versions before choosing.';const [local,saved]=compareProfiles(diskProfile(state.active),conflict.disk);$('cb46Local').textContent=local;$('cb46Disk').textContent=saved;}
}
function emit(path){if(!channel)return;channel.postMessage({kind:'changed',library,from:win,path});}
function route(){return {libraryCreatedAt:library,writerId:state.writer?.id||null,novelId:state.novel?.id||null,characterId:state.active?.id||null,view:pageType(),seriesId:state.activeSeries||null,desk:typeof msUI!=='undefined'&&msUI.mode==='desk'};}
function openWorkspace(overrides={}){
 if(!mode||!state.writer){toast('Open a writer first.',true);return;}
 const token=crypto.randomUUID(),url=new URL('index.html',location.href);url.searchParams.set('cb46child',token);
 const requested=overrides.newCharacter?'parallel':mode==='parallel'?($('cb46ChildMode').value||'view'):'view';
 if(mode!=='parallel'&&requested!=='view'){toast('The Full editing window owns this library. Open View only, or close it and start a Parallel profiles session.',true);return;}
 if(mode==='parallel'&&requested==='full'){toast('Close all Parallel profiles windows before starting Full editing.',true);return;}
 const child=window.open(url.href,'cb46-'+token,'popup,width=1180,height=850,resizable=yes,scrollbars=yes');
 if(!child){toast('Pop-up blocked. Allow pop-ups for the QA website.',true);return;}
 children.set(token,{child,root:raw(state.root),route:{...route(),...overrides},mode:requested,expires:Date.now()+60000});
}
async function attachChild(message){
 if(opening||mode)return;opening=true;
 try{
 const root=message.root;if(!root||root.kind!=='directory')throw Error('The folder connection was not transferred. Open a fresh window and select the test folder yourself.');
 if(typeof root.queryPermission==='function'&&await root.queryPermission({mode:message.mode==='view'?'read':'readwrite'})!=='granted')throw Error('Folder permission was not inherited. Select the same QA folder in this window.');
 const manifest=JSON.parse(await (await (await root.getFileHandle('character-archive-manifest.json')).getFile()).text());validateManifest(manifest);
 if(libraryId(manifest)!==message.route.libraryCreatedAt)throw Error('The library identity did not match the opener.');
 const connected=await connect(root,manifest,message.mode);pinnedWriter=message.route.writerId||null;clearRootState();state.root=connected;state.selectedLocation=connected;state.manifest=manifest;
 beginVolatileRecovery();$('folderName').textContent=root.name+' (linked workspace)';renderWriterCards();setStage('writer');
 await restorePinned(message.route);updateBanner();
 // A linked window is pinned to its originating writer, not another folder.
 if(message.route.newCharacter&&mode==='parallel'&&state.novel)await createCharacter();
 }catch(e){$('folderError').textContent=e.message;$('folderError').classList.remove('hidden');pendingChild=message;if($('cb46Mode')){$('cb46Mode').value=message.mode;$('cb46Mode').disabled=true;} if(!state.root&&mode)release();}
 finally{opening=false;}
}
async function restorePinned(r){
 if(!r.writerId)return;pinnedWriter=r.writerId;await chooseWriter(r.writerId);if(state.writer?.id!==r.writerId)throw Error('The original writer is no longer available.');
 if(r.view==='series'){state.activeSeries=r.seriesId;await showSeries();return;}if(r.view==='search'){await showLibrarySearch();return;}if(r.view==='bookshelf')return;
 if(r.novelId){await chooseNovel(r.novelId);if(state.novel?.id!==r.novelId)throw Error('The original novel is no longer available.');}
 if(r.view==='tree')await showTree();else if(r.view==='timeline')await showTimeline();else if(r.view==='manuscript'){await showManuscript();if(r.desk&&mode==='full')await msSwitch('desk');}else if(r.view==='novel-notes')await showNovelNotes();else if(r.view==='editor'&&r.characterId)await chooseCharacter(r.characterId);
}
window.addEventListener('message',e=>{
 if(e.origin!==location.origin||!e.data||typeof e.data!=='object')return;const m=e.data;
 if(m.kind==='cb46-ready'){const c=children.get(m.token);if(!c||c.child!==e.source||Date.now()>c.expires)return;children.delete(m.token);try{c.child.postMessage({kind:'cb46-connect',token:m.token,root:c.root,route:c.route,mode:c.mode},location.origin);}catch(err){c.child.postMessage({kind:'cb46-connect-failed',token:m.token,route:c.route,mode:c.mode},location.origin);}}
 if((m.kind==='cb46-connect'||m.kind==='cb46-connect-failed')&&m.token===new URLSearchParams(location.search).get('cb46child')&&e.source===window.opener){if(m.kind==='cb46-connect')void attachChild(m);else{pendingChild=m;$('cb46Mode').value=m.mode||'view';$('cb46Mode').disabled=true;$('folderError').textContent='Folder handoff was blocked. Select the exact same QA folder manually.';$('folderError').classList.remove('hidden');}}
});
// Journal entries are isolated by deployment path, library identity, and window.
function journalPrefix(){return namespace+encodeURIComponent(library)+':draft:';}
function journalKey(characterId){return journalPrefix()+win+':'+characterId;}
function currentJournal(snapshot=null){if(!library||!state.active||!state.writer||!state.novel)return null;return {kind:'character-bookshelf-window-draft',version:1,library,window:win,writerId:state.writer.id,writer:state.writer.name,novelId:state.novel.id,novel:state.novel.name,record:state.active.id,filename:state.active._filename,base:baseId===state.active.id&&base?new TextDecoder().decode(base):(()=>{const b=memoryRecovery.files.get(state.writer.folder+'/'+state.novel.folder+'/characters/'+state.active._filename);return b?new TextDecoder().decode(b):null;})(),draft:snapshot||diskProfile(state.active),updatedAt:dateNow()};}
function storeJournal(snapshot=null){const j=currentJournal(snapshot);if(!j)return false;try{localStorage.setItem(journalKey(j.record),JSON.stringify(j));lastJournalError=false;updateBanner();return true;}catch(e){lastJournalError=true;updateBanner();return false;}}
function clearJournal(id){if(!library||!id)return;try{localStorage.removeItem(journalKey(id));}catch{} }
function listDrafts(){const out=[];if(!library)return out;try{for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(!k?.startsWith(journalPrefix()))continue;try{const j=JSON.parse(localStorage.getItem(k));if(j?.library===library&&j.kind==='character-bookshelf-window-draft')out.push(j);}catch{}}}catch{lastJournalError=true;updateBanner();}return out.sort((a,b)=>b.updatedAt.localeCompare(a.updatedAt));}
function downloadDrafts(){if(state.active&&hasUnsaved())storeJournal();const drafts=listDrafts();if(state.active&&hasUnsaved()){const current=currentJournal();if(current){const i=drafts.findIndex(j=>j.window===win&&j.record===current.record);if(i>=0)drafts[i]=current;else drafts.unshift(current);}}const payload={type:'character-bookshelf-window-draft-recovery',version:1,library,createdAt:dateNow(),note:'Separate unsaved character drafts; not a live bookshelf. Review before importing. A draft may be duplicated or already saved. Browser quota or closure may limit recovery.',drafts};downloadBlob(new Blob([JSON.stringify(payload,null,2)+'\n'],{type:'application/json'}),'CB-4.6-Window-Drafts-'+Date.now()+'.json');toast(drafts.length+' journaled draft(s) downloaded.');}
async function downloadSnapshot(){if(!library)return;try{const z=new JSZip();const files=new Map(memoryRecovery.files);for(const [path,bytes] of files)z.file('last-observed/'+path,bytes);const drafts=listDrafts();const j=state.active&&hasUnsaved()?currentJournal():null;if(j){const i=drafts.findIndex(x=>x.window===win&&x.record===j.record);if(i>=0)drafts[i]=j;else drafts.push(j);}z.file('window-drafts.json',JSON.stringify({type:'character-bookshelf-window-draft-recovery',version:1,library,createdAt:dateNow(),drafts},null,2));z.file('RECOVERY_README.txt','Full Test 2 — this is a recovery reference, NOT a directly openable library. last-observed contains cached files from this window, which may be older than another window’s disk data. Imported manuscript and map reference images are excluded. Drafts are separate and never merged automatically. Browser journal failures may limit other-window recovery. Snapshot status: '+memoryRecovery.partialReason);downloadBlob(await z.generateAsync({type:'blob'}),'CB-4.6-Window-Snapshot-'+Date.now()+'.zip');toast('Separate window recovery snapshot downloaded.');}catch(e){toast('Recovery ZIP failed: '+e.message,true);}}
async function loadJournal(j){
 if(mode!=='parallel'||!state.active||j.record!==state.active.id||j.writerId!==state.writer?.id||j.novelId!==state.novel?.id||j.filename!==state.active._filename||state.saving||busy||navBusy)return;
 if(!confirm('Load this journal as an unsaved local profile? It will not overwrite the disk until you explicitly save or resolve a conflict.'))return;
 busy=true;try{const c=state.active,h=await actualProfileHandle(c),latest=await readBytes(h);const d=structuredClone(j.draft);if(d?.id!==c.id||typeof d.name!=='string')throw Error('The draft identity is invalid.');
 if(hasUnsaved()){if(!storeJournal())throw Error('Current draft could not be journaled. Download it first.');localStorage.setItem(journalPrefix()+'archive-'+crypto.randomUUID()+':'+c.id,localStorage.getItem(journalKey(c.id)));}
 clearTimeout(state.saveTimer);state.saveTimer=null;const next={...d,_handle:c._handle,_filename:c._filename};state.characters=state.characters.map(x=>x.id===c.id?next:x);state.active=next;state.revision=1;state.savedRevision=0;clearUndo();base=typeof j.base==='string'?encoder.encode(j.base):latest.slice();baseId=c.id;clearConflict();renderEditor();renderCharacterList();storeJournal();$('cb46DraftDialog').close();$('retrySaveBtn').classList.remove('hidden');$('downloadUnsavedBtn').classList.remove('hidden');
 if(typeof j.base!=='string'||!sameBytes(base,latest))setConflict(latest);else status('Recovered local draft — review and click Retry save','busy');
 }catch(e){toast('Draft could not be loaded: '+e.message,true);}finally{busy=false;}}
function showDrafts(){const list=$('cb46DraftList');list.replaceChildren();for(const j of listDrafts()){const item=el('div','cb46DraftItem');item.append(el('strong','',j.draft?.name||'Character'),el('p','helper',j.writer+' / '+j.novel+' · '+j.updatedAt+' · window '+j.window.slice(0,8)));const pre=el('pre','',JSON.stringify(j.draft,null,2));const det=el('details');det.append(el('summary','','View draft'),pre);item.append(det);if(mode==='parallel'&&state.active?.id===j.record&&state.writer?.id===j.writerId&&state.novel?.id===j.novelId&&state.active._filename===j.filename){const load=el('button','quiet','Load as unsaved profile…');load.type='button';load.onclick=()=>void loadJournal(j);item.append(load);}list.append(item);}if(!list.children.length)list.append(el('p','helper','No journaled character drafts for this library.'));$('cb46DraftDialog').showModal();}
function updateActiveBaseline(bytes,character){base=bytes.slice();baseId=character.id;const p=state.writer?.folder+'/'+state.novel?.folder+'/characters/'+character._filename;if(memoryRecovery.active)recoveryStore(p,bytes,++memoryRecovery.writeSerial);}
function parseProfile(bytes,id){const data=JSON.parse(new TextDecoder().decode(bytes));if(data.id!==id||typeof data.name!=='string')throw Error('Character identity changed. No file was overwritten.');return data;}
function setConflict(bytes){conflict={bytes:bytes.slice(),disk:parseProfile(bytes,state.active.id)};storeJournal();status('Conflict — local draft retained','bad');$('retrySaveBtn').classList.remove('hidden');$('downloadUnsavedBtn').classList.remove('hidden');updateBanner();}
function clearConflict(){conflict=null;updateBanner();}
async function actualProfileHandle(c){const dir=raw(state.charsDir);const h=await dir.getFileHandle(c._filename);const loaded=raw(c._handle);if(typeof h.isSameEntry==='function'&&!await h.isSameEntry(loaded))throw Error('Character file was replaced. No write attempted.');return h;}
async function revisionCopy(c,bytes){const novel=raw(state.novelDir);const dir=await (await novel.getDirectoryHandle('revisions',{create:true})).getDirectoryHandle(c.id,{create:true});let recent=false;for await(const [name] of dir.entries()){const stamp=Date.parse(name.slice(0,24).replace(/T(\d{2})-(\d{2})-(\d{2})-(\d{3})Z/,'T$1:$2:$3.$4Z'));if(Number.isFinite(stamp)&&Date.now()-stamp<15*60*1000){recent=true;break;}}if(recent)return;const name=dateNow().replace(/[:.]/g,'-')+'-'+crypto.randomUUID().slice(0,8)+'.json';const h=await dir.getFileHandle(name,{create:true});await verifyWrite(h,bytes);}
async function parallelFlush(){
 clearTimeout(state.saveTimer);state.saveTimer=null;if(state.saving)return state.saving;if(!state.active||!hasUnsaved())return true;if(conflict)return false;
 const c=state.active;if(baseId!==c.id||!base){toast('No verified editing baseline. Download your draft before reloading.',true);storeJournal();return false;}
 const job=(async()=>{try{return await navigator.locks.request(lockName('profile-write'),async()=>{
  while(hasUnsaved()){
   const rev=state.revision,now=dateNow(),snapshot=diskProfile({...c,updatedAt:now});storeJournal(snapshot);
   const h=await actualProfileHandle(c),disk=await readBytes(h);
   if(!sameBytes(disk,base)){setConflict(disk);return false;}
   if(JSON.stringify(parseProfile(disk,c.id))===JSON.stringify(diskProfile(c))){state.savedRevision=rev;continue;}
   const bytes=encoder.encode(JSON.stringify(snapshot,null,2)+'\n');status('Saving profile…','busy');await revisionCopy(c,disk);
   // A non-cooperating external writer could have changed the file during revision backup.
   const recheck=await readBytes(h);if(!sameBytes(recheck,disk)){setConflict(recheck);return false;}
   await verifyWrite(h,bytes);updateActiveBaseline(bytes,c);state.savedRevision=rev;c.updatedAt=now;memoryRecovery.lastVerified=now;memoryRecovery.lastFailure=null;memoryRecovery.disconnected=false;
   const p=state.writer.folder+'/'+state.novel.folder+'/characters/'+c._filename;memoryRecovery.pending.delete(p);invalidateSearchIndex();renderStorageStatus();$('lastSavedLabel').textContent='Saved '+new Date(now).toLocaleString();emit(p);
  }
  clearJournal(c.id);clearConflict();$('retrySaveBtn').classList.add('hidden');$('downloadUnsavedBtn').classList.add('hidden');status('Saved to folder');return true;
 });}catch(e){storeJournal();storageFailed(e);status('Save failed — draft retained','bad');$('retrySaveBtn').classList.remove('hidden');$('downloadUnsavedBtn').classList.remove('hidden');toast('Profile save failed: '+e.message+'. Keep this window open or download window drafts.',true);return false;}})();state.saving=job;try{return await job;}finally{if(state.saving===job)state.saving=null;if(needsSync&&!hasUnsaved()&&!conflict)scheduleSync();}
}
async function useLatest(keep){if(!conflict||busy||!state.active)return;busy=true;try{
 const c=state.active,h=await actualProfileHandle(c),latest=await readBytes(h);if(!sameBytes(latest,conflict.bytes)){setConflict(latest);toast('Saved version changed again. Review both versions.',true);return;}
 if(!keep){if(!storeJournal())throw Error('Browser journal unavailable. Download your local profile before discarding it.');const old=localStorage.getItem(journalKey(c.id));localStorage.setItem(journalPrefix()+'archive-'+crypto.randomUUID()+':'+c.id,old);clearJournal(c.id);const data=parseProfile(latest,c.id);const next={...data,_handle:c._handle,_filename:c._filename};state.characters=state.characters.map(x=>x.id===c.id?next:x);state.active=next;state.revision=state.savedRevision=0;updateActiveBaseline(latest,next);clearUndo();clearConflict();renderEditor();renderCharacterList();status('Saved version loaded');}
 else{if(!confirm('Keep your local profile as the next saved version? The current disk version will be retained in a revision copy.'))return;await navigator.locks.request(lockName('profile-write'),async()=>{const again=await readBytes(h);if(!sameBytes(again,latest)){setConflict(again);throw Error('Saved version changed again.');}const nd=raw(state.novelDir),dir=await(await nd.getDirectoryHandle('revisions',{create:true})).getDirectoryHandle(c.id,{create:true});const backup=await dir.getFileHandle(dateNow().replace(/[:.]/g,'-')+'-'+crypto.randomUUID().slice(0,8)+'.json',{create:true});await verifyWrite(backup,latest);updateActiveBaseline(latest,c);clearConflict();storeJournal();});await parallelFlush();}
 }catch(e){toast(e.message,true);}finally{busy=false;}}
async function createParallel(){
 if(!state.novel||busy||!await flush())return;busy=true;
 try{const name=await askName('Create character','Character name','The new character is saved to this test library and appears in other windows.');if(!name)return;const c=blankCharacter(name),filename=folderSafe(name)+'--'+c.id.slice(0,8)+'.json';await navigator.locks.request(lockName('profile-write'),async()=>{const dir=raw(state.charsDir);try{await dir.getFileHandle(filename);throw Error('Character filename already exists. Nothing was overwritten.');}catch(e){if(!missing(e))throw e;}const h=await dir.getFileHandle(filename,{create:true}),bytes=encoder.encode(JSON.stringify(c,null,2)+'\n');await verifyWrite(h,bytes);c._handle=readonly(h);c._filename=filename;state.characters.push(c);state.characters.sort((a,b)=>a.name.localeCompare(b.name));emit(state.writer.folder+'/'+state.novel.folder+'/characters/'+filename);});await chooseCharacter(c.id);toast('Character created and verified.');}catch(e){toast('Could not create character: '+e.message,true);}finally{busy=false;}
}
const originalChooseCharacter=chooseCharacter;
chooseCharacter=async function(id){navBusy++;try{if(mode==='parallel'){
 if(!await flush())return;const c=state.characters.find(x=>x.id===id);if(!c)return;try{const h=await actualProfileHandle(c),bytes=await readBytes(h),data=parseProfile(bytes,id);const next={...data,_handle:c._handle,_filename:c._filename};state.characters=state.characters.map(x=>x.id===id?next:x);updateActiveBaseline(bytes,next);clearConflict();}catch(e){toast('Could not verify profile: '+e.message,true);return;}
 }return await originalChooseCharacter(id);}finally{navBusy--;}};
const originalChooseNovel=chooseNovel;chooseNovel=async function(...a){navBusy++;try{return await originalChooseNovel(...a);}finally{navBusy--;}};
const originalChooseWriter=chooseWriter;chooseWriter=async function(...a){if(pinnedWriter&&a[0]!==pinnedWriter){toast('This linked workspace is pinned to its original writer.',true);return;}navBusy++;try{return await originalChooseWriter(...a);}finally{navBusy--;}};
const originalCreate=createCharacter;createCharacter=function(){if(mode==='parallel')return createParallel();if(mode==='view')return toast('View only: character creation is disabled.',true);return originalCreate();};
const originalQueue=queueSave;queueSave=function(){if(mode==='view')return;if(mode==='parallel'&&(!state.active||baseId!==state.active.id))return;originalQueue();if(mode)storeJournal();};
const originalFlush=flushProfile;flushProfile=async function(){if(mode==='parallel')return parallelFlush();if(mode==='view')return !hasUnsaved();const id=state.active?.id,ok=await originalFlush();if(mode&&ok&&!hasUnsaved()&&id){clearJournal(id);}return ok;};
const originalWrite=writeHandle;writeHandle=async function(h,c){if(mode&&mode!=='full')deny();await originalWrite(h,c);if(mode==='full')emit(await recoveryPath(h));};
const originalRemove=removeTrackedEntry;removeTrackedEntry=async function(d,n,o){if(mode&&mode!=='full')deny();await originalRemove(d,n,o);if(mode==='full')emit(null);};
const originalStage=setStage;setStage=function(s){originalStage(s);if(mode)updateBanner();};
const originalView=setWorkspaceView;setWorkspaceView=function(v){originalView(v);if(mode){updateBanner();if(needsSync)scheduleSync();}};
const priorTree=renderTree;renderTree=function(...args){const result=priorTree(...args);if(mode){for(const node of $('treeNodes').querySelectorAll('.treeNode:not(.tree44GroupCard)')){const id=node.dataset.nodeId;if(!id)continue;const b=el('button','cb46NodeWindow','↗');b.type='button';b.title='Open profile in another window';b.setAttribute('aria-label','Open profile in another window');b.onclick=e=>{e.stopPropagation();openWorkspace({view:'editor',characterId:id});};node.append(b);}}return result;};
const priorRefresh=refreshCurrentView;refreshCurrentView=async function(){if(refreshJob)return refreshJob;if(mode==='parallel'&&(conflict||hasUnsaved())){toast('Resolve or download the unsaved draft before refreshing.',true);return false;}navBusy++;const generation=syncGeneration;const job=(async()=>{const ok=await priorRefresh();if(ok&&syncGeneration===generation){pendingPaths.clear();manualSync=false;needsSync=false;updateBanner();}return ok;})();refreshJob=job;try{return await job;}finally{refreshJob=null;navBusy--;if(needsSync&&!manualSync&&!memoryRecovery.lastFailure)scheduleSync();}};
function safeToSync(){return mode&&mode!=='full'&&state.root&&state.writer&&!syncing&&!busy&&!opening&&!navBusy&&!hasUnsaved()&&!state.saving&&!conflict&&!treeUnsaved()&&!memoryRecovery.pending.size&&!document.querySelector('dialog[open]')&&!document.activeElement?.matches('input,textarea,select,[contenteditable=true]')&&document.visibilityState==='visible';}
const treeSignature=c=>JSON.stringify([c.name,c.basic?.yearBorn,c.basic?.yearDied,c.story?.role,c.relationships?.links,c.portraitFile]);
async function quietProfileSync(){
 const prefix=state.writer?.folder+'/'+state.novel?.folder+'/characters/';
 const page=pageType(), generation=syncGeneration, paths=[...pendingPaths];
 if(!state.novel||!['tree','characters','editor','timeline'].includes(page)){manualSync=true;return;}
 let treeChanged=false,listChanged=false,editorChanged=false,galleryChanged=false,timelineChanged=false;
 const staged=[];
 for(const path of paths){
  if(!path||!path.startsWith(prefix)||!path.endsWith('.json')||path.slice(prefix.length).includes('/')){manualSync=true;continue;}
  const filename=path.slice(prefix.length),old=state.characters.find(c=>c._filename===filename);
  try{const h=await state.charsDir.getFileHandle(filename),bytes=await readBytes(h),data=JSON.parse(new TextDecoder().decode(bytes));
   if(typeof data.id!=='string'||!data.id||typeof data.name!=='string'||(old&&old.id!==data.id)||(!old&&state.characters.some(c=>c.id===data.id)))throw Error('Profile identity changed');
   staged.push({path,old,next:{...data,_handle:h,_filename:filename},bytes});
  }catch(e){manualSync=true;}
 }
 if(generation!==syncGeneration||navBusy||busy||hasUnsaved()||state.saving||conflict||page!==pageType()||prefix!==state.writer?.folder+'/'+state.novel?.folder+'/characters/'||document.activeElement?.matches('input,textarea,select,[contenteditable=true]'))return;
 for(const {path,old,next,bytes} of staged){
  pendingPaths.delete(path);
  if(old&&JSON.stringify(diskProfile(old))===JSON.stringify(diskProfile(next)))continue;
  const active=state.active?.id===next.id;
  if(old)state.characters=state.characters.map(c=>c.id===next.id?next:c);else state.characters.push(next);
  recoveryStore(path,bytes,++memoryRecovery.writeSerial);invalidateSearchIndex();
  if(active){state.active=next;if(mode==='parallel')updateActiveBaseline(bytes,next);editorChanged=true;}
  undoByPage.delete([state.manifest.createdAt,state.writer.id,state.novel.id,'editor',next.id].join('/'));
  listChanged ||= !old||old.name!==next.name;
  treeChanged ||= !old||treeSignature(old)!==treeSignature(next);
  galleryChanged ||= !old||old.name!==next.name||old.story?.role!==next.story?.role||old.portraitFile!==next.portraitFile||old.updatedAt!==next.updatedAt||JSON.stringify(old.tags)!==JSON.stringify(next.tags);
  timelineChanged ||= !old||old.name!==next.name;
 }
 state.characters.sort((a,b)=>a.name.localeCompare(b.name));
 if(listChanged)renderCharacterList();
 if(page==='tree'&&treeChanged)renderTree();
 if(page==='characters'&&galleryChanged)await showCharacters();
 if(page==='timeline'&&timelineChanged)renderTimeline();
 if(page==='editor'&&editorChanged){const scroll=window.scrollY,closed=[...$('sections').querySelectorAll('details:not([open])')].map(d=>d.id);renderEditor();for(const id of closed)if($(id))$(id).open=false;window.scrollTo(0,scroll);}
 else if(page==='editor'&&treeChanged)manualSync=true;
 updateUndoButton();markRestricted();
 needsSync=pendingPaths.size>0||manualSync;
}
function scheduleSync(){clearTimeout(syncTimer);syncTimer=setTimeout(async()=>{if(!needsSync||!safeToSync()||!pendingPaths.size)return;syncing=true;const started=syncGeneration;document.body.dataset.cb46Syncing='yes';updateBanner();try{await quietProfileSync();}catch(e){manualSync=true;}finally{syncing=false;delete document.body.dataset.cb46Syncing;updateBanner();if(syncGeneration!==started)scheduleSync();}},450);}
window.addEventListener('focus',()=>{if(needsSync)scheduleSync();});document.addEventListener('visibilitychange',()=>{if(needsSync)scheduleSync();});document.addEventListener('focusout',()=>{if(needsSync)scheduleSync();});
// In restricted modes, positive allowlist for interaction. Folder wrappers are
// an independent disk-write barrier; no map iframe is launched in these modes.
const navIds=new Set(('brandHomeBtn storageStatusBtn footerStorageBtn globalSearchBtn refreshViewBtn retrySaveBtn downloadUnsavedBtn editorBackCharactersBtn editorTreeBtn editorTimelineBtn editorBackBookshelfBtn exportPdfCharacterBtn exportDocxCharacterBtn bookshelfBtn seriesNavBtn novelSelect novelCharactersBtn searchInput bookshelfViewModeBtn bookshelfSeriesBtn seriesBackShelfBtn novelBackToShelfBtn gallerySort novelTreeBtn novelTimelineBtn novelManuscriptBtn novelNotesBtn exportPdfNovelBtn exportDocxNovelBtn galleryTagFilter notesBackBtn treeShelfBtn treeCharactersBtn treeTimelineBtn exportTreePngBtn exportTreePdfBtn tree44Minus tree44Plus tree44Fit tree44Full tree44MiniToggle timelineShelfBtn timelineCharsBtn timelineTreeBtn timelineAllMode timelineCharacterMode timelineCharacterFilter manuscriptShelfBtn manuscriptNovelBtn readerSmallerBtn readerLargerBtn manuscriptPdfPage manuscriptPdfGo manuscriptPdfOpen manuscriptPrevMatch manuscriptNextMatch searchShelfBtn globalSearchInput runSearchBtn profileShelfBtn profileNovelBtn profileTreeBtn profileTimelineBtn closeStorageStatusBtn closeRecoveryDialogBtn downloadRecoveryReportBtn footerTutorialBtn gettingStartedBtn tutorialPopBtn tutorialCloseBtn releaseNotesBtn closeReleaseHistoryBtn selectFolderBtn msHighlightFilter msShowAdditionLabels').split(' '));
const safeDynamic='.writerCard,.bookCover,.bookSeriesLink,.manuscriptShelfButton,.characterCard,.characterItem,.treeNodeOpen:not(.tree44GroupCard .treeNodeOpen),.linkButton,[data-jump],.cb46NodeWindow,#cb46Toolbar *,#cb46Conflict *,#cb46DraftDialog *';
function permitted(target){if(!mode||mode==='full')return true;const t=target.closest('button,input,textarea,select,label,[contenteditable=true],a');if(!t)return true;if(t.tagName==='LABEL'&&t.htmlFor&&$(t.htmlFor))return permitted($(t.htmlFor));if(t.closest('#cb46Toolbar,#cb46Conflict,#cb46DraftDialog'))return true;if(navIds.has(t.id)||t.matches(safeDynamic))return true;if(t.closest('#msNav')&&t.dataset.mode==='reader')return true;if(mode==='parallel'){if(t.matches('#sections [data-field] input,#sections [data-field] textarea,#sections .tagsEditor input'))return true;if(['newCharacterBtn','novelViewNewCharacterBtn','cb46TreeNew','nameInput','cancelNameBtn'].includes(t.id)||t.closest('#nameForm'))return true;}return false;}
function intercept(e){if(!mode)return;if(e.type==='click'&&pinnedWriter&&e.target.closest('#switchWriterBtn,#topSwitchWriterBtn')){e.preventDefault();e.stopImmediatePropagation();toast('This linked workspace is pinned to its original writer.',true);return;}if(e.type==='click'&&e.target.closest('#changeFolderBtn,#reselectFolderBtn')){e.preventDefault();e.stopImmediatePropagation();toast('For Full Test 2, close this workspace and open a new window to switch libraries.',true);return;}
 if(mode==='full')return;
 if((navBusy>0||syncing||(busy&&!e.target.closest('#nameDialog,#cb46Conflict,#cb46DraftDialog')))&&['click','beforeinput','input','change','submit','pointerdown'].includes(e.type)&&e.target.closest('button,input,textarea,select,label,[contenteditable=true],a')){e.preventDefault();e.stopImmediatePropagation();return;}
 if(e.type==='drop'||e.type==='dragover'){e.preventDefault();e.stopImmediatePropagation();return;}
 if(e.type==='keydown'&&(e.ctrlKey||e.metaKey)&&['s','z','y'].includes(e.key.toLowerCase())){e.preventDefault();e.stopImmediatePropagation();if(e.key.toLowerCase()==='s'&&mode==='parallel')void flushProfile();return;}
 if(e.type==='pointerdown'&&e.target.closest('.treeNodeHandle,.tree44GroupDrag')){e.preventDefault();e.stopImmediatePropagation();return;}
 if(e.type==='submit'&&!(mode==='parallel'&&e.target.id==='nameForm')){e.preventDefault();e.stopImmediatePropagation();return;}
 if(!permitted(e.target)){if(e.target.matches('textarea[readonly],input[readonly]')&&['click','pointerdown','keydown'].includes(e.type))return;if(e.type==='click'||e.type==='beforeinput'||e.type==='change'||e.type==='input'||e.type==='pointerdown'||e.type==='keydown'){if(e.type==='keydown'&&['Tab','Escape','ArrowUp','ArrowDown','ArrowLeft','ArrowRight'].includes(e.key))return;e.preventDefault();e.stopImmediatePropagation();if(e.type==='click')toast('This workspace is read-only in '+modeLabel()+'. Use Full editing in a separate session.',true);}}
}
for(const evt of ['click','pointerdown','beforeinput','input','change','keydown','submit','drop','dragover'])document.addEventListener(evt,intercept,true);
function markRestricted(){if(!mode||mode==='full')return;for(const t of document.querySelectorAll('button,input,textarea,select,label[for],a')){if(t.closest('#cb46Toolbar,#cb46Conflict,#cb46DraftDialog'))continue;const allowed=permitted(t);if(t.dataset.cb46Restricted!==(allowed?'no':'yes'))t.dataset.cb46Restricted=allowed?'no':'yes';if(!allowed){if(t.matches('textarea,input:not([type]),input[type=text],input[type=search],input[type=number]'))t.readOnly=true;else if(t.matches('button,input,select'))t.disabled=true;}}}
const priorEditor=renderEditor;renderEditor=function(...a){const result=priorEditor(...a);markRestricted();return result;};
let markTimer;const observer=new MutationObserver(records=>{if(!mode||mode==='full'||!records.some(r=>[...r.addedNodes].some(n=>n.nodeType===1)))return;clearTimeout(markTimer);markTimer=setTimeout(markRestricted,40);});
function install(){
 if(APP_VERSION!==VERSION){$('folderError').textContent='Mixed release files detected. Close all QA windows and reload the complete update.';$('folderError').classList.remove('hidden');return;}
 $('selectFolderBtn').disabled=false;
 $('cb46Open').onclick=()=>openWorkspace();$('cb46TreeNew').onclick=()=>openWorkspace({view:'characters',characterId:null,newCharacter:true});$('cb46Refresh').onclick=()=>void refreshCurrentView();$('cb46Drafts').onclick=showDrafts;$('cb46DraftDownload').onclick=downloadDrafts;$('cb46Snapshot').onclick=()=>void downloadSnapshot();$('cb46DraftClose').onclick=()=>$('cb46DraftDialog').close();$('cb46UseDisk').onclick=()=>void useLatest(false);$('cb46KeepLocal').onclick=()=>void useLatest(true);$('cb46ConflictDownload').onclick=downloadDrafts;
 observer.observe(document.body,{subtree:true,childList:true});
 const token=new URLSearchParams(location.search).get('cb46child');if(token){$('cb46Mode').value='view';$('cb46Mode').disabled=true;if(window.opener)window.opener.postMessage({kind:'cb46-ready',token},location.origin);}
 updateBanner();
}
window.CB46={requestedMode:()=>{const wanted=pendingChild?.mode||$('cb46Mode').value;if(!validMode(wanted))throw Error('Choose a valid workspace mode.');return wanted;},resolveSelected,connect,release,updateBanner,openWorkspace,mode:()=>mode,readonly,raw,restorePinned,attachChild,hasConnection:()=>!!mode,connected(){updateBanner();markRestricted();},onSelectError(){if(!state.root&&mode)release();},selectedFallback:()=>pendingChild};
document.addEventListener('DOMContentLoaded',install);
})();
