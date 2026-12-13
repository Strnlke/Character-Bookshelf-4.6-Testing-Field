import json, pathlib, traceback, re, os
from playwright.sync_api import sync_playwright
ROOT=str(pathlib.Path(__file__).resolve().parents[1])
init='''(()=>{const nf=()=>new DOMException('Not found','NotFoundError');class F{constructor(name){this.name=name;this.kind='file';this.data=new Blob([])}async getFile(){return new File([this.data],this.name)}async createWritable(){let v;return {write:async x=>{v=x},close:async()=>{this.data=new Blob([v])}}}}class D{constructor(name){this.name=name;this.kind='directory';this.files=new Map()}async getDirectoryHandle(n,o={}){if(!this.files.has(n)){if(!o.create)throw nf();this.files.set(n,new D(n))}return this.files.get(n)}async getFileHandle(n,o={}){if(!this.files.has(n)){if(!o.create)throw nf();this.files.set(n,new F(n))}return this.files.get(n)}async *entries(){yield* this.files.entries()}async *values(){yield* this.files.values()}async removeEntry(n){this.files.delete(n)}}window.qaRoot=new D('QA folder');window.showDirectoryPicker=async()=>qaRoot;window.qaMaps=async()=>{let d=await qaRoot.getDirectoryHandle('Character Bookshelf World Maps');let m=await d.getDirectoryHandle('maps');let arr=[];for await(let [n,f] of m.entries()){arr.push(JSON.parse(await (await f.getFile()).text()))}return arr};})();'''
passed=[];errors=[]
def check(name,cond):
 assert cond,name
 passed.append(name);print('PASS',name,flush=True)
try:
 with sync_playwright() as pw:
  b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(viewport={'width':1500,'height':950},accept_downloads=True);page=ctx.new_page();page.set_default_timeout(5000);page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(re.sub(r'<link[^>]+world-maps.css[^>]+>', '<style>'+pathlib.Path(ROOT+'/world-maps.css').read_text()+'</style>',re.sub(r'<script type="module"[^>]+></script>','',pathlib.Path(ROOT+'/world-maps.html').read_text())));page.evaluate(init);page.evaluate("if(!crypto.subtle){Object.defineProperty(crypto,'subtle',{value:{digest:async(_,data)=>{const a=new Uint8Array(data);let x=2166136261;for(const b of a)x=Math.imul(x^b,16777619);const o=new Uint32Array(8);for(let i=0;i<8;i++)o[i]=Math.imul(x+i,2654435761);return o.buffer}}})}");bundle='\n'.join(re.sub(r'^import .*?;\s*$', '',pathlib.Path(ROOT+'/'+f).read_text(),flags=re.M).replace('export const ','const ').replace('export function ','function ').replace('export async function ','async function ') for f in ['world-maps-geometry-v43.mjs','world-maps-core.mjs','world-maps-interactions-v423.mjs','world-maps-import-v427.mjs','world-maps.js']);page.add_script_tag(content=bundle);page.wait_for_function('window.CBWorldMapsSession');
  page.click('#choose-folder');page.click('#new-map');page.fill('#new-title','QA town');page.fill('#new-owner','Test book');page.click('#create-submit');page.wait_for_selector('#stage:not(.hidden)')
  def save():page.wait_for_function("document.querySelector('#save-status').textContent.startsWith('Saved')",timeout=7000)
  def maps():return page.evaluate('qaMaps()')
  def world(x,y):return page.evaluate('([x,y])=>{const p=new DOMPoint(x,y).matrixTransform(document.querySelector("#stage").getScreenCTM());return [p.x,p.y]}',[x,y])
  def click(x,y):page.mouse.click(*world(x,y))
  def tool(v):
   if page.locator('#design-panel').is_hidden():page.click('#map-design')
   page.select_option('#design-tool',v)
  def nav():return page.locator('#stage').get_attribute('data-tool')=='navigate' and page.locator('#design-panel').is_hidden()
  def count(n):save();assert len(maps()[0]['objects'])==n, f'expected {n}; got {len(maps()[0]["objects"])}; {page.locator("#message").inner_text()}'
  save();check('startup / blank map',maps()[0]['schema']==1)
  page.click('#map-design');tool('landmass');click(350,240);count(1);check('default returns to navigation',nav());click(800,240);count(1);check('navigation does not place another object',nav());tool('landmass');click(800,240);count(2);check('unique landmasses / schema 2',maps()[0]['objects'][0]['rings']!=maps()[0]['objects'][1]['rings'] and maps()[0]['schema']==2)
  tool('custom-land');click(150,400);click(400,380);click(420,560);click(160,560);page.click('#design-finish');count(3);check('point-drawn boundary',len(maps()[0]['objects'][2]['rings'][0])==4 and nav())
  tool('custom-water');page.select_option('#draw-method','freehand');pts=[(650,410),(800,400),(850,500),(760,570),(630,510),(650,410)];page.mouse.move(*world(*pts[0]));page.mouse.down()
  for p in pts[1:]:page.mouse.move(*world(*p),steps=5)
  page.mouse.up();count(4);check('freehand closed water boundary',maps()[0]['objects'][3]['fill']=='#507f97' and nav())
  tool('road');page.select_option('#draw-method','points');click(100,650);click(700,750);click(1450,650);check('unfinished road has three points',page.locator('#stage [data-design-overlay] circle').count()==3);page.click('#undo');check('draft Undo removes only last point',page.locator('#stage [data-design-overlay] circle').count()==2 and len(maps()[0]['objects'])==4);page.click('#redo');check('draft Redo restores last point',page.locator('#stage [data-design-overlay] circle').count()==3);page.click('#undo');page.click('#undo');page.click('#undo');page.click('#undo');check('empty draft Undo leaves saved objects intact',len(maps()[0]['objects'])==4 and page.locator('#stage [data-design-overlay] circle').count()==0);page.click('#redo');check('redo after undo to zero restores first point',page.locator('#stage [data-design-overlay] circle').count()==1);click(1450,650);page.click('#redo');check('new draft point clears draft redo',page.locator('#stage [data-design-overlay] circle').count()==2);page.click('#design-finish');count(5);check('road returns to navigation',nav())
  tool('building');page.select_option('#building-asset','school');page.fill('#building-width','100');page.fill('#building-height','80');click(950,500);count(6);check('building returns to navigation',nav())
  tool('road');click(1050,370);click(1050,900);page.click('#design-finish');count(7);check('roads intersect across intervening building',page.locator('#stage mask').count()==2)
  tool('building');page.check('#design-repeat');page.select_option('#building-asset','parking');click(1120,500);count(8);check('repeat stays in placement mode',not nav() and page.locator('#design-repeat').is_checked());click(1400,700);count(9);check('repeat places next object',not nav());page.click('#design-cancel');check('repeat exits and resets',nav() and not page.locator('#design-repeat').is_checked());page.click('#undo');count(8)
  tool('custom-building');click(1200,400);click(1300,400);click(1300,480);click(1200,480);page.click('#design-finish');count(9);check('buildings / infrastructure / custom building',[o.get('asset') for o in maps()[0]['objects'] if o['kind']=='building']==['school','parking','custom'])
  tool('calibrate');click(100,800);click(300,800);page.wait_for_selector('#dlg-map-scale[open]');page.fill('#scale-distance','100');page.click('#form-map-scale button[type=submit]');save();check('scale saved',abs(maps()[0]['canvas']['calibration']['unitsPerPixel']-.5)<.02 and nav())
  tool('measure');click(100,800);click(500,800);page.click('#design-finish');check('measurement label',float(page.locator('#stage [data-design-overlay] text').text_content().split()[0])>195)
  page.click('#design-cancel');page.mouse.dblclick(*world(950,480),delay=70);page.wait_for_selector('#expanded-context:not(.hidden)');page.click('#expanded-properties');page.fill('#prop-name','QA school');page.fill('#prop-width','120');page.fill('#prop-height','90');page.click('#form-map-properties button[type=submit]');save();check('building properties',maps()[0]['objects'][5]['name']=='QA school' and maps()[0]['objects'][5]['w']==120)
  page.click('#expanded-context [data-adjust=duplicate]');count(10);page.click('#undo');count(9);page.click('#redo');count(10);check('duplicate / Undo / Redo',maps()[0]['objects'][-1]['name']=='QA school')
  page.mouse.dblclick(*world(1250,440),delay=70);page.wait_for_selector('#expanded-points:not(.hidden)');page.click('#expanded-points');page.wait_for_selector('#stage .point-handle');h=page.locator('#stage .point-handle').first.bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2;page.mouse.move(x,y);page.mouse.down();page.mouse.move(x-15,y-12,steps=4);page.mouse.up();save();check('boundary node edit',maps()[0]['objects'][8]['rings'][0][0]!=[-.5,-.5]);page.click('#expanded-points')
  page.click('#export-map');page.select_option('#export-format','svg');
  with page.expect_download() as dl:page.click('#form-export button[value=export]')
  svg=pathlib.Path(dl.value.path()).read_text();check('SVG export / no editor handles','QA school' in svg and '<mask' in svg and 'point-handle' not in svg)
  page.click('#export-map');page.select_option('#export-format','png');
  with page.expect_download() as dl:page.click('#form-export button[value=export]')
  check('PNG export',pathlib.Path(dl.value.path()).read_bytes()[:8]==b'\x89PNG\r\n\x1a\n')
  page.evaluate("document.querySelector('#message').classList.add('hidden')");page.screenshot(path='/tmp/cb432-regression.png');page.click('#map-design');tool('building');page.screenshot(path='/tmp/cb432-regression-tools.png');page.click('#design-cancel')
  page.click('#new-map');page.fill('#new-title','Second map');page.click('#create-submit');save();page.evaluate('allMaps.clear()');page.locator('.map-card').filter(has_text='QA town').click();page.wait_for_function("document.querySelector('#save-status').textContent.includes('Loaded')");check('map switching retains expanded content',page.locator('#stage text').filter(has_text='QA school').count()==2)
  page.locator('#project-menu summary').click();
  with page.expect_download() as dl:page.click('#emergency-save')
  rec=json.loads(pathlib.Path(dl.value.path()).read_text());check('emergency file retains geometry and scale',rec['map']['schema']==2 and len(rec['map']['objects'])==10 and rec['map']['canvas']['calibration']['unit']=='m')
  # Focused v4.3.2 drag checks on an independent disposable map.
  page.click('#new-map');page.fill('#new-title','QA drag');page.click('#create-submit');save()
  def objects():return next(m for m in maps() if m['title']=='QA drag')['objects']
  def dc(n):save();assert len(objects())==n,(n,len(objects()))
  def start(a,b):page.mouse.move(*world(*a));page.mouse.down();page.mouse.move(*world(*b),steps=7)
  def drag(a,b):start(a,b);page.mouse.up()
  def dim(o,w,h):return abs(o['w']-w)<=3 and abs(o['h']-h)<=3
  tool('rectangle');start((200,200),(500,350));check('drag preview and live dimension fields; no saved object yet',page.locator('[data-placement-preview]').count()==1 and abs(int(page.input_value('#terrain-width'))-300)<=3 and abs(int(page.input_value('#terrain-height'))-150)<=3 and not objects());page.screenshot(path=ROOT+'/tutorial-assets/world-maps-v432-drag-qa.png');page.mouse.up();dc(1);check('rectangle drag commits once at expected center and returns to pan',dim(objects()[0],300,150) and abs(objects()[0]['x']-350)<3 and abs(objects()[0]['y']-275)<3 and nav())
  tool('circle');page.keyboard.down('Shift');drag((800,350),(900,550));page.keyboard.up('Shift');dc(2);check('Shift constrains ellipse to equal dimensions',dim(objects()[-1],200,200) and objects()[-1]['w']==objects()[-1]['h'])
  tool('triangle');drag((700,700),(550,600));dc(3);check('reverse direction drag',dim(objects()[-1],150,100) and abs(objects()[-1]['x']-625)<3 and abs(objects()[-1]['y']-650)<3)
  tool('rectangle');page.fill('#terrain-width','90');page.fill('#terrain-height','60');click(1000,200);dc(4);check('preset click places centered with exact dimensions',objects()[-1]['w']==90 and objects()[-1]['h']==60 and abs(objects()[-1]['x']-1000)<3)
  tool('landmass');before=page.evaluate('JSON.stringify(designRings)');drag((100,400),(280,600));dc(5);check('landmass drag preserves preview rings',json.dumps(objects()[-1]['rings'],separators=(',',':'))==before or page.evaluate('r=>JSON.stringify(r)===JSON.stringify(current.objects.at(-1).rings)',json.loads(before)))
  tool('islands');drag((350,400),(500,600));dc(6);check('island cluster supports drag dimensions',dim(objects()[-1],150,200) and len(objects()[-1]['rings'])>=2)
  tool('building');page.select_option('#building-asset','school');page.check('#design-repeat');drag((1000,450),(1250,520));dc(7);check('building drag keeps repeat active and dimensions independent',dim(objects()[-1],250,70) and not nav());click(1200,700);dc(8);check('repeat click uses last dragged dimensions without duplicate',dim(objects()[-1],250,70));page.click('#design-cancel')
  tool('rectangle');old=[page.input_value('#terrain-width'),page.input_value('#terrain-height')];start((300,750),(450,900));page.keyboard.press('Escape');page.mouse.up();dc(8);check('Escape restores dimensions, cancels preview and adds nothing',nav() and page.locator('[data-placement-preview]').count()==0 and old==[page.input_value('#terrain-width'),page.input_value('#terrain-height')])
  tool('rectangle');start((300,750),(450,900));page.evaluate("document.querySelector('#stage').dispatchEvent(new PointerEvent('pointercancel',{pointerId:1,bubbles:true}))");page.mouse.up();dc(8);check('pointer cancellation leaves no object or preview',page.locator('[data-placement-preview]').count()==0);page.click('#design-cancel')
  page.click('#undo');dc(7);page.click('#redo');dc(8);check('drag and click are single undoable actions',dim(objects()[-1],250,70))
  page.click('#export-map');page.select_option('#export-format','svg');
  with page.expect_download() as dl:page.click('#form-export button[value=export]')
  check('dragged geometry exports without temporary preview','data-placement-preview' not in pathlib.Path(dl.value.path()).read_text())
  # Disposable render-only fixture: no disk writes, not a hardware benchmark.
  stress=page.evaluate('''()=>{const original=current;try{current=newMap({title:'Stress fixture'});for(let i=0;i<1000;i++)current.objects.push({id:'b'+i,kind:'building',asset:'house',x:(i%40)*37+20,y:Math.floor(i/40)*37+20,w:18,h:14,fill:'#b7a18a',rotation:0});for(let i=0;i<80;i++)current.objects.push({id:'r'+i,kind:'road',style:'main',points:[[0,i*12],[1600,i*12]],width:7,color:'#91999e',markings:true});markExpanded(current);validate(current);const start=performance.now();const tree=makeCanvas({editorGrid:true});return {count:tree.querySelectorAll('[data-id]').length,ms:Math.round(performance.now()-start),masks:tree.querySelectorAll('mask').length};}finally{current=original;}}''');check('render-only 1,080-object stress fixture',stress['count']==1080 and stress['masks']==0);print('Stress DOM construction ms (harness only):',stress['ms']);
  check('no browser page errors',not errors);b.close()
except Exception:
 traceback.print_exc();print('ERRORS',errors,flush=True)
 try:page.screenshot(path='/tmp/cb43-fail.png')
 except:pass
 raise
finally:
 pathlib.Path('/tmp/cb44-map-browser-results.json').write_text(json.dumps({'passed':passed,'errors':errors},indent=2))
