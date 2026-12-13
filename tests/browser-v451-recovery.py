"""Chromium recovery test, using disposable simulated file handles."""
import pathlib,re,os,zipfile,json
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
passed=[]; errors=[]
def check(n,c):
 assert c,n
 passed.append(n);print('PASS',n,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1400,'height':1000},accept_downloads=True);page.set_default_timeout(8000);page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 html=(ROOT/'index.html').read_text();html=re.sub(r'<script\b[^>]*>.*?</script>','',html,flags=re.S);html=re.sub(r'<link rel="stylesheet" href="([^"?]+)[^"]*">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',html);page.set_content(html)
 page.evaluate("if(!crypto.randomUUID)Object.defineProperty(crypto,'randomUUID',{value:()=> 'qa-'+Math.random().toString(36).slice(2)})")
 for f in ['tree-v44.js','app.js','series-v41.js','manuscript-v41.js','features-v412.js','mobile-v413.js','ui-v414.js','manuscript-v453.js']:page.add_script_tag(content=(ROOT/f).read_text())
 page.evaluate('init()')
 page.evaluate('''async()=>{
 const nf=()=>new DOMException('Not found','NotFoundError');
 class F{constructor(n){this.name=n;this.kind='file';this.data=new Blob([])}async getFile(){return new File([this.data],this.name)}async createWritable(){let v;return {write:async x=>{if(window.qaFault==='write')throw Error('Disk full');v=x},close:async()=>{this.data=new Blob([window.qaFault==='corrupt'?'bad':v])},abort:async()=>{}}}}
 class D{constructor(n){this.name=n;this.kind='directory';this.files=new Map()}async getDirectoryHandle(n,o={}){if(this.dead)throw nf();if(!this.files.has(n)){if(!o.create)throw nf();this.files.set(n,new D(n))}let f=this.files.get(n);if(f.kind!=='directory')throw new DOMException('wrong kind','TypeMismatchError');return f}async getFileHandle(n,o={}){if(this.dead)throw nf();if(!this.files.has(n)){if(!o.create)throw nf();this.files.set(n,new F(n))}let f=this.files.get(n);if(f.kind!=='file')throw new DOMException('wrong kind','TypeMismatchError');return f}async *entries(){if(this.dead)throw nf();yield* this.files.entries()}async *values(){yield* this.files.values()}async isSameEntry(x){return x===this}async resolve(x){if(x===this)return [];for(const [k,v] of this.files){if(v===x)return [k];if(v.kind==='directory'){let a=await v.resolve(x);if(a!==null)return [k,...a]}}return null}async queryPermission(){return this.denied?'denied':'granted'}async requestPermission(){return this.denied?'denied':'granted'}}
 window.qaTarget=new D('Character Bookshelf Back-up');window.qaOriginal=new D('USB');window.qaFault='';window.qaMode='ok';
 window.showDirectoryPicker=async opts=>{window.qaPickerOptions=opts;if(qaMode==='cancel')throw new DOMException('Cancelled','AbortError');if(qaMode==='reject')throw new DOMException('Protected folder','NotAllowedError');if(qaMode==='same')return state.root;if(qaMode==='inside')return state.writerDir;return qaTarget};
 const manifest={type:'character-archive',schema:1,createdAt:'2026-12-06',writers:[{id:'w',name:'QA Writer',folder:'writer'}]};
 state.root=qaOriginal;state.manifest=manifest;state.selectedLocation=qaOriginal;
 const writer=await qaOriginal.getDirectoryHandle('writer',{create:true});const novelDir=await writer.getDirectoryHandle('book',{create:true});const chars=await novelDir.getDirectoryHandle('characters',{create:true});await novelDir.getDirectoryHandle('portraits',{create:true});
 await putJSON(qaOriginal,'character-archive-manifest.json',manifest);await putJSON(novelDir,'novel.json',{type:'character-archive-novel',id:'n',name:'QA Book',folder:'book'});
 const c=blankCharacter('Sample Character');c.basic.yearBorn='1954';c.background.history='Original text';await putJSON(chars,'sample.json',c);await putJSON(writer,'extra.json',{keep:true});
 beginVolatileRecovery();while(memoryRecovery.scanning)await new Promise(r=>setTimeout(r,5));await chooseWriter('w');await chooseNovel('n');await chooseCharacter(c.id);
 window.qaRead=async root=>JSON.parse(await (await (await (await (await root.getDirectoryHandle('writer')).getDirectoryHandle('book')).getDirectoryHandle('characters')).getFileHandle('sample.json')).getFile().then(f=>f.text()));
 state.active.background.history='Unsaved text';state.revision++;memoryRecovery.pending.set('writer/extra.json',{bytes:encoder.encode('{"pending":true}'),reason:'test'});qaOriginal.dead=true;memoryRecovery.disconnected=true;memoryRecovery.lastFailure='USB disconnected';recoveryOffer('Test disconnect');
 }''')
 check('initial dialog suggests reusable folder',page.locator('#recoveryFolderName').input_value()=='Character Bookshelf Back-up')
 check('copy button present and explicit keep-open warning',page.locator('#copyRecoveryFolderBtn').is_visible() and 'Keep Character Bookshelf open' in page.locator('#recoveryDialog').inner_text())
 page.screenshot(path='/tmp/cb454-regression-recovery-v451-qa.png')
 def click(id):page.locator('#'+id).click();page.wait_for_function('!recoveryBusy')
 def setmode(m):page.evaluate('(v)=>qaMode=v',m)
 def intact():return page.evaluate("state.root===qaOriginal&&memoryRecovery.pending.size===1&&state.active.background.history==='Unsaved text'&&memoryRecovery.disconnected")
 click('retryRecoveryOriginalBtn');check('failed retry leaves memory intact',intact() and page.locator('#recoveryDialog').is_visible())
 setmode('cancel');click('saveRecoveryElsewhereBtn');check('cancel preserves original and pending work',intact() and page.locator('#recoveryFolderRejected').is_visible())
 setmode('reject');click('saveRecoveryElsewhereBtn');check('protected folder refusal shows plain-language retry',intact() and page.locator('#recoveryHeading').inner_text()=='Choose another folder')
 page.screenshot(path='/tmp/cb454-regression-recovery-v451-retry-qa.png')
 check('folder picker uses read/write and Documents starting location',page.evaluate("qaPickerOptions.mode==='readwrite'&&qaPickerOptions.startIn==='documents'"))
 setmode('same');page.evaluate('qaOriginal.dead=false');click('saveRecoveryElsewhereBtn');check('original folder rejected without writes',intact() and page.evaluate('qaOriginal.files.size===2'))
 setmode('inside');click('saveRecoveryElsewhereBtn');check('original subfolder rejected without writes',intact())
 page.evaluate('qaOriginal.dead=true;qaTarget.denied=true');setmode('ok');click('saveRecoveryElsewhereBtn');check('permission denial does not discard work',intact() and page.evaluate('qaTarget.files.size===0'))
 page.evaluate("qaTarget.denied=false;qaFault='write'");click('saveRecoveryElsewhereBtn');check('failed copy retains memory and prevents continue',intact() and page.locator('#openRecoveredLibraryBtn').is_hidden() and 'unfinished copy' in page.locator('#recoverySaveStatus').inner_text())
 page.evaluate("qaFault='corrupt'");click('saveRecoveryElsewhereBtn');check('readback mismatch prevents continue',intact() and page.locator('#openRecoveredLibraryBtn').is_hidden())
 page.evaluate("qaFault='';window.qaBefore=qaTarget.files.size");click('saveRecoveryElsewhereBtn');check('successful direct recovery enables continue',page.locator('#openRecoveredLibraryBtn').is_visible() and intact())
 check('unsaved character text preserved',page.evaluate("async()=> (await qaRead(memoryRecovery.lastRecoveryHandle)).background.history==='Unsaved text'"))
 check('pending writes included in output',page.evaluate("async()=>{const d=await memoryRecovery.lastRecoveryHandle.getDirectoryHandle('writer');const h=await d.getFileHandle('extra.json');return JSON.parse(await (await h.getFile()).text()).pending===true}"))
 check('prior attempts left untouched and separate dated folder created',page.evaluate('qaTarget.files.size===qaBefore+1'))
 page.screenshot(path='/tmp/cb454-regression-recovery-v451-saved-qa.png')
 page.evaluate('window.qaFirst=memoryRecovery.lastRecoveryHandle;window.qaFirstName=qaFirst.name;recoveryOffer("Retry test")');click('saveRecoveryElsewhereBtn');check('repeated recovery creates separate copy',page.evaluate('qaFirst!==memoryRecovery.lastRecoveryHandle&&qaTarget.files.get(qaFirstName)===qaFirst'))
 check('earlier recovery still has original recovered bytes',page.evaluate("async()=> (await qaRead(qaFirst)).background.history==='Unsaved text'"))
 page.evaluate("async()=>{const h=await memoryRecovery.lastRecoveryHandle.getFileHandle('character-archive-manifest.json');h.data=new Blob(['invalid'])}");click('openRecoveredLibraryBtn');check('reopen verification failure retains original RAM',intact() and page.locator('#saveRecoveryElsewhereBtn').is_visible())
 page.locator('.recoveryOtherOptions summary').click()
 with page.expect_download() as dl:click('downloadRecoveryZipBtn')
 with zipfile.ZipFile(dl.value.path()) as z:
  check('fallback ZIP contains pending and unsaved work',json.loads(z.read('writer/book/characters/sample.json'))['background']['history']=='Unsaved text' and json.loads(z.read('writer/extra.json'))['pending'])
  check('ZIP is stored without compression',all(i.compress_type==zipfile.ZIP_STORED for i in z.infolist()))
 check('ZIP request does not claim saved or switch location',intact() and 'Download requested' in page.locator('#recoverySaveStatus').inner_text())
 click('saveRecoveryElsewhereBtn');click('openRecoveredLibraryBtn');check('continue connects recovered folder',page.evaluate('state.root!==qaOriginal&&state.root.name.startsWith("Character Bookshelf Recovery")') and page.locator('#recoveryDialog').is_hidden())
 check('recovered profile reopens with unsaved edits',page.evaluate("state.active?.background.history==='Unsaved text'&&state.active.basic.yearBorn==='1954'"))
 page.evaluate('''async()=>{while(memoryRecovery.scanning)await new Promise(r=>setTimeout(r,5));window.qaPrevious=state.root;state.active.background.history='Second incident';state.revision++;memoryRecovery.complete=false;memoryRecovery.partialReason='Test partial snapshot';memoryRecovery.disconnected=true;memoryRecovery.lastFailure='Second incident';qaPrevious.dead=true;recoveryOffer('Second incident')}''')
 click('saveRecoveryElsewhereBtn');check('same backup parent works after switching libraries',page.evaluate('memoryRecovery.lastRecoveryHandle!==qaPrevious&&qaTarget.files.get(qaPrevious.name)===qaPrevious'))
 check('partial snapshot clearly labelled',page.locator('#recoveryHeading').inner_text()=='Partial recovery saved')
 check('second incident new edits saved in separate copy',page.evaluate("async()=> (await qaRead(memoryRecovery.lastRecoveryHandle)).background.history==='Second incident'"))
 click('openRecoveredLibraryBtn');check('partial recovery can be deliberately reopened',page.evaluate("state.active?.background.history==='Second incident'"))
 check('no browser page errors',not errors)
 b.close()
