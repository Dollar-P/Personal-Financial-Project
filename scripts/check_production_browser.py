"""Whole-site browser audit. Default uses real HTTP at a project-style subpath.
--offline inlines CSS/JS in execution order; does not verify navigation or assets.
"""
from pathlib import Path
from bs4 import BeautifulSoup as B
from playwright.sync_api import sync_playwright
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from urllib.parse import urlsplit
import argparse, json, os
D=Path(__file__).resolve().parents[1]/'docs'; ROOT=D.parent
ap=argparse.ArgumentParser();ap.add_argument('--offline',action='store_true');ap.add_argument('--report',default='production-browser-report.json');args=ap.parse_args()
scan=(ROOT/'scripts/check_reader_visual.py').read_text().split("js=r'''",1)[1].split("'''",1)[0].replace("let a=document.querySelector('article.page');for(let e of a.querySelectorAll('*'))", "let a=document.body;for(let e of a.querySelectorAll('main *,header *,footer *'))")
scan=scan.replace("if(st.visibility!=='visible'||st.display==='none')continue;","if(st.visibility!=='visible'||st.display==='none'||e.closest('[hidden]'))continue;")
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def translate_path(self,path):
        if not urlsplit(path).path.startswith('/Personal-Financial-Project/'):return str(D/'__missing__')
        return super().translate_path(path.replace('/Personal-Financial-Project/','/',1))
server=None
if not args.offline:
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(D)));Thread(target=server.serve_forever,daemon=True).start();base=f'http://127.0.0.1:{server.server_port}/Personal-Financial-Project/'
def inline(f):
    s=B(f.read_text(encoding='utf-8'),'html.parser');deferred=[]
    for t in s.select('link[rel=stylesheet]'):
        st=s.new_tag('style');st.string=(D/t['href']).read_text();t.replace_with(st)
    for t in s.select('script[src]'):
        st=s.new_tag('script');st.string=(D/t['src']).read_text()
        if t.has_attr('defer'):deferred.append(st);t.decompose()
        else:t.replace_with(st)
    for st in deferred:s.body.append(st)
    return str(s)
results=[];errors=[];failed=[];journeys=[]
try:
 with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.getenv('CHROMIUM_PATH') or None,headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);ctx=b.new_context(viewport={'width':1440,'height':900})
    for f in sorted(D.glob('*.html')):
        p=ctx.new_page();p.on('pageerror',lambda e:errors.append((f.name,str(e))))
        if not args.offline:p.on('response',lambda r:failed.append((f.name,r.url,r.status)) if r.url.startswith(base) and r.status>=400 else None)
        if args.offline:p.set_content(inline(f),wait_until='domcontentloaded',timeout=30000)
        else:assert p.goto(base+f.name,wait_until='domcontentloaded').ok
        for theme in ['light','dark']:
            p.evaluate('(t)=>document.documentElement.dataset.theme=t',theme)
            for width in [1440,390]:
                p.set_viewport_size({'width':width,'height':900});r=p.evaluate(scan)
                # Diagnose overflowing elements without weakening the zero-overflow gate.
                suspects=p.evaluate('''()=>Array.from(document.querySelectorAll('body *')).filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right>innerWidth+0.5&&!e.closest('svg,canvas')&&!e.parentElement?.closest('.tu-scroll,.tu-table-wrap,pre')}).slice(0,30).map(e=>({tag:e.tagName,id:e.id,cls:typeof e.className==='string'?e.className:'',right:Math.round(e.getBoundingClientRect().right),text:e.textContent.trim().slice(0,140)}))''') if r['overflow']>0 else []
                results.append({'page':f.name,'theme':theme,'width':width,'overflow':r['overflow'],'bad':r['out'],'overflow_candidates':suspects})
                if suspects:print('Overflow candidates:',f.name,theme,width,suspects,flush=True)
        if f.name=='index.html':
            p.locator('.menu').click();assert p.locator('#nav a[href="knowledge.html"]').is_visible();p.keyboard.press('Escape');assert p.locator('.menu').get_attribute('aria-expanded')=='false';assert p.locator('.menu').evaluate('e=>document.activeElement===e')
        p.close();print(f.name,[(r['theme'],r['width'],len(r['bad']),r['overflow']) for r in results[-4:]],flush=True)
    if not args.offline:
        p=ctx.new_page();p.on('pageerror',lambda e:errors.append(('journey',str(e))))
        p.goto(base);p.locator('#nav a[href="research.html"]').click();p.locator('a[href="research-03.html"]').first.click();p.locator('.paper-head a[href^="knowledge.html#"]').click();assert 'Can market context' in p.locator('.k-record-title').inner_text();journeys.append('Home → Research → Note 03 → exact Knowledge record')
        p.goto(base+'reading.html');p.locator('a[data-chapter="6"]').click();p.locator('#mark-read').click();p.locator('a[data-knowledge-context="chapter"]').click();assert 'Climate' in p.locator('.k-record-title').inner_text();journeys.append('Textbook → Chapter 06 → Knowledge')
        p.goto(base+'playground.html');p.locator('a[href="lab-market-geometry.html"]').first.click();p.locator('#lab-reset').click();p.locator('.lab-heading a[href^="knowledge.html#"]').click();assert 'Geometry' in p.locator('.k-record-title').inner_text();journeys.append('Playground → Lab → Knowledge')
        p.goto(base+'#ch6/ch6-lesson-strict');p.wait_for_url('**/textbook.html#ch6/ch6-lesson-strict');journeys.append('Legacy bookmark redirect')
        p.goto(base+'textbook.html#features/f-7');p.locator('#legacy-knowledge-link').click();assert p.locator('.k-record-title').inner_text()=='trade_count';journeys.append('Legacy Feature → exact Knowledge record')
    b.close()
finally:
 if server:server.shutdown();server.server_close()
report={'mode':'offline inline' if args.offline else 'real HTTP project subpath','configurations':results,'errors':errors,'failed_responses':failed,'journeys':journeys};Path(args.report).write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('Configurations',len(results),'contrast flags',sum(len(r['bad']) for r in results),'overflow',sum(r['overflow']>0 for r in results),'errors',errors,'failed responses',failed,'journeys',journeys,flush=True)
assert not errors and not failed and not any(r['overflow']>0 or r['bad'] for r in results),'See report for audit findings'
