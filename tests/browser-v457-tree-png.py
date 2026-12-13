"""PNG-only hotfix QA. Actual downloads in isolated Chromium, disposable graph fixtures."""
import pathlib, os, re, json, io
from PIL import Image, ImageChops
import fitz
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parents[1]
OUT=pathlib.Path(os.environ.get('CB_PNG_QA_DIR','/tmp/cb457-png'));OUT.mkdir(exist_ok=True)
passed=[];errors=[]
def check(name,condition):
 assert condition,name
 passed.append(name);print('PASS',name,flush=True)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1450,'height':1000},accept_downloads=True);p.set_default_timeout(10000);p.on('pageerror',lambda e:errors.append(str(e)))
 try:
  html=(ROOT/'index.html').read_text();html=re.sub(r'<script\b[^>]*>.*?</script>','',html,flags=re.S);html=re.sub(r'<link rel="stylesheet" href="([^"?]+)[^"]*">',lambda m:'<style>'+(ROOT/m[1]).read_text()+'</style>',html);p.set_content(html)
  p.evaluate("if(!crypto.randomUUID)Object.defineProperty(crypto,'randomUUID',{value:()=> 'qa-'+Math.random().toString(36).slice(2)})")
  for f in ['tree-v44.js','pdf-v456.js','app.js','series-v41.js','manuscript-v41.js','features-v412.js']:p.add_script_tag(content=(ROOT/f).read_text())
  ev=p.evaluate
  ev('''()=>{state.novel={id:'qa',name:'QA Tree'};state.writer={id:'qa',name:'QA writer'};state.treeMeta=treeMetaBlank();state.characters=['Ada','Benjamin','Cora','Drew','Eli','Alexandria Catherine Longname'].map((name,i)=>({id:'abcdef'[i],name,basic:i===0?{yearBorn:'1954',yearDied:'2008'}:{},story:{role:i===5?'A very long character role for wrapping or truncation':'Character'},relationships:{links:[],notes:''}}));state.treeMeta.positions={a:{x:300,y:280},b:{x:690,y:280},c:{x:300,y:570},d:{x:690,y:570},e:{x:1100,y:570},f:{x:1100,y:280}};state.characters[0].relationships.links=[{id:'b',type:'partner'},{id:'c',type:'parent'},{id:'d',type:'parent'}];state.characters[1].relationships.links=[{id:'c',type:'parent'},{id:'d',type:'parent'}];state.characters[2].relationships.links=[{id:'d',type:'sibling'},{id:'e',type:'friend'}];state.characters[4].relationships.links=[{id:'f',type:'friend'}];state.treeMeta.groups=[{id:'family',name:'QA Family',members:['a','b','c','d'],color:'#7397ba',collapsed:true}];setStage('workspace');hideMainViews();$('treeView').classList.remove('hidden');renderTree();$('exportTreePngBtn').onclick=()=>void exportTreePNG();$('exportTreePdfBtn').onclick=()=>void exportTreePDF();window.qaState=JSON.stringify({chars:state.characters,meta:state.treeMeta});window.qaOldSVG=exportTreeSVG();}''')
  def download(action,name):
   with p.expect_download(timeout=30000) as dl:action()
   path=OUT/name;dl.value.save_as(path);return path,dl.value.suggested_filename
  old,_=download(lambda:ev("async()=>downloadBlob(await treePNGBlob(),'legacy.png')"),'legacy.png')
  new,filename=download(lambda:p.click('#exportTreePngBtn'),'updated.png')
  a=Image.open(old).convert('RGB');c=Image.open(new).convert('RGB');print('Legacy size',a.size,'new size',c.size,flush=True)
  check('actual PNG button downloads a valid named PNG',filename.endswith('-character-tree.png') and new.read_bytes()[:8]==b'\x89PNG\r\n\x1a\n')
  scene=ev('treeHighQualityPNGScene()');check('rendered intrinsic resolution is 3x for normal tree',scene['scale']==3 and c.size==(scene['width'],scene['height']))
  check('output uses new tightly framed viewBox',ev("()=>{const d=new DOMParser().parseFromString(treeHighQualityPNGScene().svg,'image/svg+xml').documentElement;return +d.getAttribute('viewBox').split(' ')[2]<+new DOMParser().parseFromString(qaOldSVG,'image/svg+xml').documentElement.getAttribute('width')}"))
  check('nonblank opaque exported image',len(c.getcolors(1000000))>20 and c.getpixel((0,0))==(16,26,40))
  check('all characters including collapsed members exported',all(x in scene['svg'] for x in ['Ada','Benjamin','Cora','Drew','Eli','Alexandria','Longname']))
  check('lifespan remains visible','1954 – 2008' in scene['svg'])
  check('long name uses multiple lines and role fits',ev("()=>{let d=new DOMParser().parseFromString(treeHighQualityPNGScene().svg,'image/svg+xml');let g=[...d.querySelectorAll('g[transform^=translate]')].find(g=>g.firstElementChild?.localName==='rect'&&g.textContent.includes('Alexandria'));return g.querySelectorAll('text:first-of-type tspan').length===2&&g.querySelectorAll('text')[1].textContent.endsWith('…')}"))
  check('all relationship entries preserved and compacted',ev("()=>{let d=new DOMParser().parseFromString(treeHighQualityPNGScene().svg,'image/svg+xml');const legend=d.documentElement.lastElementChild;return legend.querySelectorAll('text').length===treeConnections().length+1&&new Set([...legend.querySelectorAll('text')].slice(1).map(x=>x.getAttribute('x'))).size>1}"))
  check('vector content fits within output bounds',ev("()=>{const s=treeHighQualityPNGScene();const d=document.importNode(new DOMParser().parseFromString(s.svg,'image/svg+xml').documentElement,true);d.style.cssText='position:fixed;left:-100000px;top:0;visibility:hidden';document.body.append(d);try{const v=d.viewBox.baseVal;return [...d.children].slice(1).every(el=>{const b=el.getBBox(),m=el.transform.baseVal.consolidate()?.matrix;const x=b.x+(m?.e||0),y=b.y+(m?.f||0);return x>=0&&y>=0&&x+b.width<=v.width+.1&&y+b.height<=v.height+.1})}finally{d.remove()}}"))
  check('saved tree layout and relationships unchanged',ev('JSON.stringify({chars:state.characters,meta:state.treeMeta})===qaState'))
  check('legacy SVG unchanged',ev('exportTreeSVG()===qaOldSVG'))
  pdf,_=download(lambda:p.click('#exportTreePdfBtn'),'tree.pdf');legacy_pdf,_=download(lambda:ev("async()=>downloadBlob(await CBPDF.graphicPdf(await treePNGBlob(),{title:state.novel.name+' — Character Tree'}),'legacy.pdf')"),'legacy.pdf');check('PDF exactly matches legacy raster pathway',pdf.read_bytes()==legacy_pdf.read_bytes());doc=fitz.open(pdf);check('PDF valid with one page and graphic',len(doc)==1 and len(doc[0].get_images())==1);doc.close()
  ev("window.qaChars=state.characters;window.qaMeta=state.treeMeta;state.characters=[{id:'a',name:'Single character',story:{},relationships:{links:[]}}];state.treeMeta=treeMetaBlank();state.treeMeta.positions={a:{x:-4000,y:-2000}}")
  single=ev('treeHighQualityPNGScene()');check('single off-origin node crops correctly',single['width']<=750 and single['height']<=500 and 'Single character' in single['svg'])
  ev('state.characters=[];state.treeMeta=treeMetaBlank()');empty=ev('treeHighQualityPNGScene()');check('empty tree produces valid placeholder','No characters in this tree.' in empty['svg'] and empty['width']>0 and empty['height']>0)
  ev("state.characters=[{id:'a',name:'Near',story:{},relationships:{links:[{id:'b',type:'friend'}]}},{id:'b',name:'Far',story:{},relationships:{links:[]}}];state.treeMeta=treeMetaBlank();state.treeMeta.positions={a:{x:-10000,y:-10000},b:{x:10000,y:10000}}")
  huge=ev('treeHighQualityPNGScene()');check('large tree obeys pixel and side caps',huge['width']*huge['height']<=24000000 and max(huge['width'],huge['height'])<=8192 and huge['scale']<1 and 'Near' in huge['svg'] and 'Far' in huge['svg'])
  h,_=download(lambda:ev("async()=>downloadBlob((await treeHighQualityPNGBlob()).blob,'large.png')"),'large.png');check('large bounded PNG actually encodes',Image.open(h).size==(huge['width'],huge['height']))
  ev('state.characters=qaChars;state.treeMeta=qaMeta');check('repeated exports are stable and no browser errors',ev('treeHighQualityPNGScene().svg')==scene['svg'] and not errors)
 finally:
  (OUT/'results.json').write_text(json.dumps({'passed':passed,'errors':errors},indent=2));b.close()
