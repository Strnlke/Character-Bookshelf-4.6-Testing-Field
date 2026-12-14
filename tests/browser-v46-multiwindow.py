"""Full Test 1: real Chromium tabs, Web Locks, BroadcastChannel and native OPFS handles.
The folder picker is substituted with a disposable browser filesystem. No USB or Edge claims.
Run with adjacent cb45 baseline folder if testing rollback; otherwise use --baseline path.
"""
import argparse, functools, http.server, threading, pathlib, tempfile, json, time, os, traceback, zipfile
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
parser=argparse.ArgumentParser();parser.add_argument('--baseline',type=pathlib.Path,default=ROOT.parent/'cb45');args=parser.parse_args()
BASE=args.baseline.resolve();passed=[];errors=[]
class Handler(http.server.SimpleHTTPRequestHandler):
 def log_message(self,*a):pass
 def translate_path(self,path):
  from urllib.parse import urlsplit,unquote
  p=unquote(urlsplit(path).path);parts=p.split('/');root=BASE if len(parts)>1 and parts[1]=='old' else ROOT;return str(root.joinpath(*[x for x in parts[2:] if x not in ('','.','..')]))
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Handler);threading.Thread(target=server.serve_forever,daemon=True).start();url=f'http://127.0.0.1:{server.server_port}/new/index.html';oldurl=url.replace('/new/','/old/')
def check(name,c):
 assert c,name
 passed.append(name);print('PASS',name,flush=True)
fixture='''async()=>{const root=await navigator.storage.getDirectory();const lib=await root.getDirectoryHandle('qa-library',{create:true});const enc=new TextEncoder();async function put(d,n,x){const h=await d.getFileHandle(n,{create:true}),w=await h.createWritable();await w.write(JSON.stringify(x,null,2)+'\\n');await w.close();}const writer=await lib.getDirectoryHandle('Writer',{create:true});const novel=await writer.getDirectoryHandle('Book',{create:true});const chars=await novel.getDirectoryHandle('characters',{create:true});await novel.getDirectoryHandle('portraits',{create:true});const c1=blankCharacter('Alice'),c2=blankCharacter('Bob');c1.id='alice-qa';c2.id='bob-qa';await put(lib,'character-archive-manifest.json',{type:'character-archive',version:1,createdAt:'2026-12-13T00:00:00.000Z',writers:[{id:'w',name:'Writer',folder:'Writer'}]});await put(novel,'novel.json',{type:'character-archive-novel',id:'n',name:'Book',folder:'Book',createdAt:'2026-12-13T00:00:00.000Z'});await put(chars,'Alice.json',c1);await put(chars,'Bob.json',c2);return true;}'''
setup='''async()=>{window.showDirectoryPicker=async()=>await (await navigator.storage.getDirectory()).getDirectoryHandle('qa-library');}'''
read='''async(name)=>{const root=await navigator.storage.getDirectory(),lib=await root.getDirectoryHandle('qa-library'),w=await lib.getDirectoryHandle('Writer'),n=await w.getDirectoryHandle('Book'),d=await n.getDirectoryHandle('characters');return JSON.parse(await (await (await d.getFileHandle(name)).getFile()).text());}'''
def wire(p):p.set_default_timeout(7000);p.on('pageerror',lambda e:errors.append(str(e)));p.on('dialog',lambda d:d.accept())
def ready(p):p.wait_for_function("typeof CB46!=='undefined' && document.readyState==='complete'")
def attach(p,mode):
 ready(p);p.evaluate(setup);p.locator('#cb46Mode').select_option(mode);p.locator('#selectFolderBtn').click();p.wait_for_function('!!state.root');p.evaluate("chooseWriter('w')");p.evaluate("chooseNovel('n')");p.wait_for_function("state.novel?.id==='n'")
def note(p):return p.locator('[data-section=freeform][data-field=notes] textarea')
def click_popup(p,selector):
 with p.expect_popup() as pop:p.locator(selector).click()
 q=pop.value;wire(q);ready(q);q.wait_for_function("!!state.root && state.novel?.id==='n'");return q
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);ctx=browser.new_context(accept_downloads=True)
 try:
  p=ctx.new_page();wire(p);p.goto(url);ready(p);p.evaluate(fixture);attach(p,'full');check('full mode opens existing library without migration',p.evaluate("state.manifest.version===1&&state.characters.length===2&&CB46.mode()==='full'"));p.evaluate("chooseCharacter('alice-qa')");note(p).fill('Full editing baseline');check('full mode existing autosave succeeds',p.evaluate('flush()') and p.evaluate(read,'Alice.json')['freeform']['notes']=='Full editing baseline')
  view=click_popup(p,'#cb46Open');check('popup receives native folder handle and pinned editor route',view.evaluate("CB46.mode()==='view'&&state.active.id==='alice-qa'&&state.writer.id==='w'"));check('viewer raw mutation barrier',view.evaluate("async()=>{try{await state.active._handle.createWritable();return false}catch(e){return e.name==='NotAllowedError'}}"));check('viewer cannot create library file',view.evaluate("async()=>{try{await state.charsDir.getFileHandle('BAD.json',{create:true});return false}catch(e){return e.name==='NotFoundError'}}"))
  blocked=ctx.new_page();wire(blocked);blocked.goto(url);ready(blocked);blocked.evaluate(setup);blocked.locator('#cb46Mode').select_option('parallel');blocked.locator('#selectFolderBtn').click();blocked.wait_for_function("!$('folderError').classList.contains('hidden')");check('exclusive full mode blocks parallel writer lease',not blocked.evaluate('!!state.root'));blocked.close();view.close();p.close();
  p=ctx.new_page();wire(p);p.goto(url);attach(p,'parallel');p.evaluate('showTree()');check('parallel mode opens tree as read-only',p.evaluate("CB46.mode()==='parallel'&&pageType()==='tree'"));p.screenshot(path='/tmp/cb46-tree.png');a=click_popup(p,".treeNode[data-node-id='alice-qa'] .cb46NodeWindow");b=click_popup(p,".treeNode[data-node-id='alice-qa'] .cb46NodeWindow");check('two actual linked profile windows',a.evaluate("CB46.mode()==='parallel'&&state.active.id==='alice-qa'") and b.evaluate("CB46.mode()==='parallel'&&state.active.id==='alice-qa'"));
  # Hold the actual library save lock while both autosaves enqueue.
  p.evaluate("window.qaHold=new Promise(r=>window.qaRelease=r);window.qaLocked=false;void navigator.locks.request('character-bookshelf-v46:2026-12-13T00:00:00.000Z:profile-write',async()=>{window.qaLocked=true;await qaHold})");p.wait_for_function('qaLocked');note(a).fill('Competing A');note(b).fill('Competing B');a.evaluate('void flushProfile()');b.evaluate('void flushProfile()');p.wait_for_function("async()=> (await navigator.locks.query()).pending.filter(x=>x.name.endsWith(':profile-write')).length===2");check('two distinct clients queued for one exclusive profile write lock',p.evaluate("async()=>new Set((await navigator.locks.query()).pending.filter(x=>x.name.endsWith(':profile-write')).map(x=>x.clientId)).size===2"));p.evaluate('qaRelease()');a.wait_for_function('!state.saving');b.wait_for_function('!state.saving');disk=p.evaluate(read,'Alice.json');check('exactly one competing version is written',disk['freeform']['notes'] in ['Competing A','Competing B']);loser=b if disk['freeform']['notes']=='Competing A' else a;winner=a if loser==b else b;check('losing editor shows explicit conflict and keeps unsaved notes',loser.locator('#cb46Conflict').is_visible() and note(loser).input_value()!=disk['freeform']['notes']);loser.screenshot(path='/tmp/cb46-conflict.png');
  with p.expect_download() as dl:p.locator('#cb46DraftDownload').click()
  payload=json.loads(pathlib.Path(dl.value.path()).read_text());check('cross-window recovery includes competing unsaved draft',any(x['draft']['freeform']['notes']==note(loser).input_value() for x in payload['drafts']));check('conflict kept original verified saved version intact',p.evaluate(read,'Alice.json')==disk);loser.locator('#cb46UseDisk').click();loser.wait_for_function("!hasUnsaved() && $('cb46Conflict').hidden");check('use disk archives losing draft and reloads saved version',note(loser).input_value()==disk['freeform']['notes'] and loser.evaluate("Object.keys(localStorage).some(k=>k.includes('archive-'))"));
  # New character launched from tree in independent popup.
  with p.expect_popup() as pop:p.locator('#cb46TreeNew').click()
  new=pop.value;wire(new);ready(new);new.locator('#nameInput').fill('Charlie');new.locator('#nameForm').evaluate("f=>f.requestSubmit()");new.wait_for_function("state.active?.name==='Charlie'");check('tree launches independent new character editor',new.evaluate("CB46.mode()==='parallel'&&state.active.name==='Charlie'"));p.bring_to_front();p.evaluate('refreshCurrentView()');check('new character is present in tree after sync',p.locator('.treeNodeOpen').filter(has_text='Charlie').count()==1);check('parent remains on tree',p.evaluate("pageType()==='tree'"));
  # Separate profile saves use distinct records and do not overwrite each other.
  p.evaluate("chooseCharacter('bob-qa')");note(p).fill('Bob parallel');note(winner).fill('Alice parallel');p.evaluate('void flushProfile()');winner.evaluate('void flushProfile()');p.wait_for_function('!state.saving&&!hasUnsaved()');winner.wait_for_function('!state.saving&&!hasUnsaved()');check('different character saves preserve both records',p.evaluate(read,'Alice.json')['freeform']['notes']=='Alice parallel' and p.evaluate(read,'Bob.json')['freeform']['notes']=='Bob parallel');
  # Persistent local journal survives a page reload after a held write.
  p.evaluate("window.qaHold2=new Promise(r=>window.qaRelease2=r);window.qaLocked2=false;void navigator.locks.request('character-bookshelf-v46:2026-12-13T00:00:00.000Z:profile-write',async()=>{window.qaLocked2=true;await qaHold2})");p.wait_for_function('qaLocked2');note(new).fill('Crash journal test');check('unsaved draft journal written immediately',new.evaluate("Object.values(localStorage).some(v=>v.includes('Crash journal test'))"));new.close(run_before_unload=False);p.evaluate('qaRelease2()');
  with p.expect_download() as dl:p.locator('#cb46DraftDownload').click()
  data=json.loads(pathlib.Path(dl.value.path()).read_text());check('closed window draft still exported from another window',any(x['draft']['freeform']['notes']=='Crash journal test' for x in data['drafts']));
  for tab in [a,b,p]:tab.close(run_before_unload=False)
  if BASE.is_dir():
   old=ctx.new_page();wire(old);old.goto(oldurl);old.wait_for_function("typeof state!=='undefined'&&document.readyState==='complete'");old.evaluate(setup);old.locator('#selectFolderBtn').click();old.wait_for_function('!!state.root');old.evaluate("chooseWriter('w')");old.evaluate("chooseNovel('n')");check('v4.5.10 opens the same post-4.6 library',old.evaluate("APP_VERSION==='4.5.10'&&state.manifest.version===1&&state.characters.length===3"));old.evaluate("chooseCharacter('alice-qa')");check('v4.5.10 reads the exact 4.6 saved notes',note(old).input_value()=='Alice parallel');note(old).fill('Rollback edit');check('v4.5.10 saves after downgrade',old.evaluate('flush()') and old.evaluate(read,'Alice.json')['freeform']['notes']=='Rollback edit');old.close();
  check('no unexpected page errors',not errors)
 except Exception:
  traceback.print_exc();print('PAGE ERRORS',errors,flush=True);raise
 finally:
  pathlib.Path('/tmp/cb46-browser-results.json').write_text(json.dumps({'passed':passed,'pageErrors':errors},indent=2));browser.close();server.shutdown()
