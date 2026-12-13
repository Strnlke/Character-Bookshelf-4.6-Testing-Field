"""Focused v4.5 profile tests using actual editor scripts and in-memory folder handles."""
import pathlib,re,json,os,traceback,zipfile,io
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
passed=[]; errors=[]
def check(name, condition):
 assert condition,name
 passed.append(name);print('PASS',name,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1450,'height':1000},accept_downloads=True);page.set_default_timeout(6000);page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 try:
  html=(ROOT/'index.html').read_text();html=re.sub(r'<script\b[^>]*>.*?</script>','',html,flags=re.S);html=re.sub(r'<link rel="stylesheet" href="([^"?]+)[^"]*">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',html);page.set_content(html)
  page.evaluate("if(!crypto.randomUUID)Object.defineProperty(crypto,'randomUUID',{value:()=> 'qa-'+Math.random().toString(36).slice(2)})")
  for f in ['tree-v44.js','app.js','series-v41.js','manuscript-v41.js','features-v412.js','mobile-v413.js','ui-v414.js','manuscript-v453.js']:page.add_script_tag(content=(ROOT/f).read_text())
  page.evaluate('''async()=>{const nf=()=>new DOMException('Not found','NotFoundError');class F{constructor(name){this.name=name;this.kind='file';this.data=new Blob([])}async getFile(){return new File([this.data],this.name)}async createWritable(){let v;return {write:async x=>{v=x},close:async()=>{this.data=new Blob([v])},abort:async()=>{}}}}class D{constructor(name){this.name=name;this.kind='directory';this.files=new Map()}async getDirectoryHandle(n,o={}){if(!this.files.has(n)){if(!o.create)throw nf();this.files.set(n,new D(n))}return this.files.get(n)}async getFileHandle(n,o={}){if(!this.files.has(n)){if(!o.create)throw nf();this.files.set(n,new F(n))}return this.files.get(n)}async *entries(){yield* this.files.entries()}async *values(){yield* this.files.values()}async removeEntry(n){this.files.delete(n)}}window.qaDir=new D('novel');state.novel={id:'novel-qa',name:'QA novel'};state.novelDir=qaDir;state.charsDir=await qaDir.getDirectoryHandle('characters',{create:true});state.writer={id:'qa',name:'QA writer'};state.treeMeta=treeMetaBlank();state.timelineEvents=[];const legacy=blankCharacter('Sample Character');delete legacy.basic.yearBorn;delete legacy.basic.yearDied;delete legacy.developmentPrompts;legacy.personality.beliefs='Preserve this belief';legacy.basic.age='22 / 40';legacy.basic.notes='Original notes';legacy.customMetadata={keep:true};window.qaOriginal=structuredClone(legacy);let h=await putJSON(state.charsDir,'legacy.json',legacy);legacy._handle=h;legacy._filename='legacy.json';state.characters=[legacy];window.qaRead=()=>readJSON(h);setStage('workspace');await chooseCharacter(legacy.id)}''')
  born=page.locator('[data-field=yearBorn] input');died=page.locator('[data-field=yearDied] input')
  check('legacy profile opens with both years blank',born.input_value()=='' and died.input_value()=='')
  check('opening legacy record does not change disk',page.evaluate('async()=>JSON.stringify(await qaRead())===JSON.stringify(qaOriginal)'))
  check('new profiles have blank optional year fields',page.evaluate("()=>{const c=blankCharacter('New');return c.basic.yearBorn===''&&c.basic.yearDied===''&&c.developmentPrompts===2}"))
  born.fill('c. 1954');died.fill('2008');page.evaluate('flush()')
  check('years persist via existing save path',page.evaluate("async()=>{const c=await qaRead();return c.basic.yearBorn==='c. 1954'&&c.basic.yearDied==='2008'}"))
  check('age, legacy beliefs, notes and custom metadata remain intact',page.evaluate("async()=>{const c=await qaRead();return c.basic.age==='22 / 40'&&c.personality.beliefs==='Preserve this belief'&&c.basic.notes==='Original notes'&&c.customMetadata.keep===true}"))
  check('revision snapshot preserves original record',page.evaluate("async()=>{const r=await listRevisions(state.active);return r.length>0&&JSON.stringify(await readJSON(r[0].handle))===JSON.stringify(qaOriginal)}"))
  page.evaluate("async()=>{const c=state.active;Object.assign(c,await qaRead());renderEditor()}")
  check('reopen displays both saved dates',born.input_value()=='c. 1954' and died.input_value()=='2008')
  page.locator('#section-basic').scroll_into_view_if_needed();page.evaluate("$('toast').classList.add('hidden')");page.screenshot(path='/tmp/cb454-regression-profile-v45-qa.png')
  check('search uses friendly year labels and existing field keys',page.evaluate("()=>{const p=collectSearchableParts(state.active,new Map());return p.some(x=>x.label==='Basic Information / Year born'&&x.key==='yearBorn'&&matchWholeWord(x.value,'1954')>=0)&&p.some(x=>x.key==='yearDied'&&x.value==='2008')}"))
  check('profile PDF and DOCX export section model includes both years',page.evaluate("()=>{const p=exportSections(state.active)[0].entries;return p.some(x=>x.label==='Year born'&&x.value==='c. 1954')&&p.some(x=>x.label==='Year died'&&x.value==='2008')}"))
  with page.expect_download() as dl:page.evaluate("()=>{void exportDocx('character')}")
  with zipfile.ZipFile(dl.value.path()) as doc: xml=doc.read('word/document.xml').decode();check('actual DOCX export contains both years and original age','Year born' in xml and 'c. 1954' in xml and 'Year died' in xml and '2008' in xml and '22 / 40' in xml)
  check('reviewed import accepts numeric and fictional years',page.evaluate("()=>{const p=normalizeCharacterImport({name:'Sample Character',basic:{yearBorn:1954,yearDied:'Era 9'}});return p.fields.basic.yearBorn==='1954'&&p.fields.basic.yearDied==='Era 9'}"))
  check('missing imported years are not proposed for deletion',page.evaluate("()=>{const p=normalizeCharacterImport({name:'Sample Character',basic:{occupation:'Writer'}});return !Object.hasOwn(p.fields.basic,'yearBorn')&&!Object.hasOwn(p.fields.basic,'yearDied')}"))
  page.evaluate("()=>{const c=state.active;const model=importDraftFromCharacter(c),p=normalizeCharacterImport({name:c.name,basic:{occupation:'Writer'}});const host=document.createElement('div');addImportFieldGrid(host,model,p.fields,true);window.qaCompare=host;return null}")
  check('reviewed comparison retains existing year values',page.evaluate("()=>{const fields=[...qaCompare.querySelectorAll('.importExistingInput')];return fields.some(x=>x.value==='c. 1954')&&fields.some(x=>x.value==='2008')}"))
  check('unknown, BCE, and fictional years have non-inferred lifespan labels',page.evaluate("()=>characterLifespan({basic:{}})===''&&characterLifespan({basic:{yearBorn:'300 BCE'}})==='Born 300 BCE'&&characterLifespan({basic:{yearDied:'Era 9'}})==='Died Era 9'"))
  page.evaluate('showTree()');check('tree displays years on existing card',page.locator('.treeLifespan').inner_text()=='c. 1954 – 2008')
  check('tree export includes lifespan',page.evaluate("exportTreeSVG().includes('c. 1954 – 2008')"))
  page.evaluate('chooseCharacter(state.characters[0].id)');died.fill('Year 12 of the Third Era');page.evaluate('flush()');check('fictional year saves without coercion',page.evaluate("async()=> (await qaRead()).basic.yearDied==='Year 12 of the Third Era'"))
  page.evaluate('undoLast()');check('Undo restores preceding date and preserves born year',page.evaluate("async()=>{const c=await qaRead();return c.basic.yearDied==='2008'&&c.basic.yearBorn==='c. 1954'}"))
  died.fill('');page.evaluate('flush()');check('clear death year saves blank, not alive or a guessed value',page.evaluate("async()=>{const c=await qaRead();return c.basic.yearDied===''&&characterLifespan(c)==='Born c. 1954'}"))
  page.set_viewport_size({'width':390,'height':844});check('both year inputs remain visible on mobile viewport',born.is_visible() and died.is_visible());
  check('no browser page errors',not errors)
 except Exception:
  traceback.print_exc();print('ERRORS',errors,flush=True);raise
 finally:
  pathlib.Path('/tmp/cb45-profile-results.json').write_text(json.dumps({'passed':passed,'errors':errors},indent=2));b.close()
