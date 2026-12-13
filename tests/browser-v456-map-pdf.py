import fitz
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
  b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);ctx=b.new_context(viewport={'width':1500,'height':950},accept_downloads=True);page=ctx.new_page();page.set_default_timeout(5000);page.on('pageerror',lambda e: errors.append(str(e)));page.set_content(re.sub(r'<link[^>]+world-maps.css[^>]+>', '<style>'+pathlib.Path(ROOT+'/world-maps.css').read_text()+'</style>',re.sub(r'<script type="module"[^>]+></script>','',pathlib.Path(ROOT+'/world-maps.html').read_text())));page.add_script_tag(content=pathlib.Path(ROOT+'/pdf-v456.js').read_text());page.evaluate(init);page.evaluate("if(!crypto.subtle){Object.defineProperty(crypto,'subtle',{value:{digest:async(_,data)=>{const a=new Uint8Array(data);let x=2166136261;for(const b of a)x=Math.imul(x^b,16777619);const o=new Uint32Array(8);for(let i=0;i<8;i++)o[i]=Math.imul(x+i,2654435761);return o.buffer}}})}");bundle='\n'.join(re.sub(r'^import .*?;\s*$', '',pathlib.Path(ROOT+'/'+f).read_text(),flags=re.M).replace('export const ','const ').replace('export function ','function ').replace('export async function ','async function ') for f in ['world-maps-geometry-v43.mjs','world-maps-core.mjs','world-maps-interactions-v423.mjs','world-maps-import-v427.mjs','world-maps.js']);page.add_script_tag(content=bundle);page.wait_for_function('window.CBWorldMapsSession');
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
  page.click('#map-design');tool('landmass');click(350,240);count(1)
  page.evaluate("window.qaPopups=0;window.open=()=>{qaPopups++;throw Error('Unexpected popup')};window.print=()=>{throw Error('Unexpected print')};void 0")
  page.evaluate("document.querySelector('#dlg-export').showModal()")
  page.select_option('#export-format','pdf')
  with page.expect_download(timeout=30000) as dl:page.evaluate('()=>{void doExport()}')
  dest=pathlib.Path('/tmp/cb456-pdf/map.pdf');dest.parent.mkdir(exist_ok=True);dl.value.save_as(dest)
  with fitz.open(dest) as pdf:check('actual map PDF has one graphic',pdf.page_count==1 and len(pdf[0].get_images())==1 and dl.value.suggested_filename.endswith('.pdf'))
  check('map export uses no popup',page.evaluate('qaPopups===0'));check('map remains unchanged',len(maps()[0]['objects'])==1);check('no page errors',not errors);b.close()
except Exception:
 traceback.print_exc();raise
finally:
 pathlib.Path('/tmp/cb456-map-results.json').write_text(json.dumps({'passed':passed,'errors':errors},indent=2))
