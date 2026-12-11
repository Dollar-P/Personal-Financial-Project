"""Offline visual smoke test. Run from repository root after installing playwright and beautifulsoup4.
Usage: python scripts/check_reader_visual.py reader-qa.json
CHROMIUM_PATH can override the default Linux Chromium path.
This is a computed-color check for visible direct text on flat backgrounds, not a full WCAG audit.
"""
from playwright.sync_api import sync_playwright
from pathlib import Path
from bs4 import BeautifulSoup
import json,sys,os
root=Path('docs')
def inline(name):
 s=BeautifulSoup((root/name).read_text(),'html.parser')
 for t in s.select('link[rel=stylesheet]'):
  st=s.new_tag('style');st.string=(root/t['href']).read_text();t.replace_with(st)
 for t in s.select('script[src]'):
  st=s.new_tag('script');st.string=(root/t['src']).read_text();t.replace_with(st)
 return str(s)
js=r'''()=>{const parse=s=>{let m=s.match(/[\d.]+/g);let a=m?m.map(Number):[0,0,0,0];if(s.startsWith("color(srgb"))a=a.map((x,i)=>i<3?x*255:x);return a},blend=(a,b)=>{let t=a[3]??1;return [0,1,2].map(i=>a[i]*t+b[i]*(1-t))}, lum=a=>a.slice(0,3).map(x=>{x/=255;return x<=.04045?x/12.92:((x+.055)/1.055)**2.4}).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0), out=[];let a=document.querySelector('article.page');for(let e of a.querySelectorAll('*')){if(!Array.from(e.childNodes).some(n=>n.nodeType===3&&n.textContent.trim())||!e.getClientRects().length||e.closest('svg,canvas,script,style'))continue;let st=getComputedStyle(e);if(st.visibility!=='visible'||st.display==='none')continue;let stack=[],gradient=false;for(let p=e;p;p=p.parentElement){let c=getComputedStyle(p);if(c.backgroundImage!=='none'){gradient=true;break}let v=parse(c.backgroundColor);stack.push(v);if((v[3]??1)===1)break}if(gradient)continue;let bg=stack.reverse().reduce((b,a)=>blend(a,b),[255,255,255]),fg=blend(parse(st.color),bg),l=[lum(bg),lum(fg)].sort((a,b)=>b-a),ratio=(l[0]+.05)/(l[1]+.05),large=parseFloat(st.fontSize)>=24||(parseFloat(st.fontSize)>=18.66&&parseInt(st.fontWeight)>=700);if(ratio<(large?3:4.5))out.push({ratio:+ratio.toFixed(2),tag:e.tagName,cls:e.className,parents:[e.parentElement?.className,e.parentElement?.parentElement?.className],fg:st.color,bg:bg.map(Math.round),text:e.textContent.trim().slice(0,80)});}let flows=[...a.querySelectorAll('.tu-diagram,.tu-flow')].map(e=>({cls:e.className,children:[...e.children].map(c=>({tag:c.tagName,text:c.textContent.trim().slice(0,20),x:Math.round(c.offsetLeft),y:Math.round(c.offsetTop)}))}));return {out,flows,overflow:document.documentElement.scrollWidth-innerWidth,sections:a.querySelectorAll('.tu-section').length}}'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'],timeout=8000)
 results=[];errors=[]
 for n in range(1,14):
  page=b.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:errors.append((n,str(e))))
  page.set_content(inline(f'chapter-{n:02}.html'),wait_until='domcontentloaded',timeout=12000)
  for theme in ['light','dark']:
   page.evaluate('(t)=>document.documentElement.dataset.theme=t',theme)
   for width in [1440,390]:
    page.set_viewport_size({'width':width,'height':1000});r=page.evaluate(js);r.update(n=n,theme=theme,width=width);results.append(r)
  page.close();print(n,[(r['theme'],r['width'],len(r['out']),r['overflow']) for r in results[-4:]],flush=True)
 b.close();Path(sys.argv[1]).write_text(json.dumps({'results':results,'errors':errors},ensure_ascii=False,indent=2))
