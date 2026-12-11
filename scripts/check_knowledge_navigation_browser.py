"""Offline Chromium regression: shared headers and real record selection.
HTTP navigation is intentionally not claimed by these tests.
"""
from pathlib import Path
from bs4 import BeautifulSoup as B
from playwright.sync_api import sync_playwright
import os,json
D=Path(__file__).resolve().parents[1]/'docs'
sitecss=(D/'assets/site.css').read_text(); sitejs=(D/'assets/site.js').read_text()
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']); p=b.new_page(); errs=[];p.on('pageerror',lambda e:errs.append(str(e)))
 count=0
 for f in sorted(D.glob('*.html')):
  s=B(f.read_text(),'html.parser');h=s.select_one('header.header')
  if not h:continue
  p.set_content(f'<style>{sitecss}</style>{h}<script>(()=>{{{sitejs}}})();</script>')
  for w in [390,768,950,951,1001,1440]:
   p.set_viewport_size({'width':w,'height':800});menu=p.locator('.menu');a=p.locator('#nav a[href="knowledge.html"]');
   if menu.is_visible():menu.click();assert a.is_visible(),(f.name,w);assert menu.get_attribute('aria-expanded')=='true';menu.click()
   else:assert a.is_visible(),(f.name,w)
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth'),(f.name,w);count+=1
 print('PASS',count,'shared header viewport checks',flush=True)
 # Render the complete Home page and capture its revised desktop/mobile navigation.
 def inline(f):
  s=B((D/f).read_text(),'html.parser')
  for t in s.select('link[rel=stylesheet]'):
   st=s.new_tag('style');st.string=(D/t['href']).read_text();t.replace_with(st)
  for t in s.select('script[src]'):
   st=s.new_tag('script');st.string=(D/t['src']).read_text();t.decompose();s.body.append(st)
  return str(s)
 p.set_viewport_size({'width':1440,'height':900});p.set_content(inline('index.html'));assert p.locator('[data-knowledge-hero]').is_visible()
 if os.environ.get('NAV_SCREENSHOT'):p.mouse.move(20,890);p.screenshot(path=os.environ['NAV_SCREENSHOT'])
 p.close();p=b.new_page();p.on('pageerror',lambda e:errs.append(str(e)));p.set_content(inline('knowledge.html'));nodes={n['id']:n['title'] for n in json.loads((D/'assets/knowledge-data.js').read_text().split(' = ',1)[1].strip().removesuffix(';'))['nodes']}
 for id in ['research:02','chapter:06','lab:market-geometry','finding:03:1','feature:f-7','cell:all_for_one-01:1']:
  p.evaluate('(id)=>{location.hash=encodeURIComponent(id);window.dispatchEvent(new HashChangeEvent("hashchange"))}',id)
  assert p.locator('.k-record-title').inner_text()==nodes[id],id
 print('PASS 6 representative deep-link selections',flush=True)
 p.close();p=b.new_page();p.on('pageerror',lambda e:errs.append(str(e)))
 legacy=(D/'assets/legacy-knowledge.js').read_text()
 p.set_content('<a id="legacy-knowledge-link" href="knowledge.html">Knowledge Explorer</a><script>'+legacy+'</script>')
 for route,record in [('features/f-7','feature:f-7'),('evidence/e-1','evidence:e-1'),('evidence/case-1','case:case-1'),('sources/all_for_one-01/1','cell:all_for_one-01:1'),('sources/all_for_one-01','notebook:all_for_one-01'),('ch6','chapter:06')]:
  p.evaluate('(h)=>{location.hash=h;window.dispatchEvent(new HashChangeEvent("hashchange"))}',route)
  from urllib.parse import unquote
  assert unquote(p.locator('#legacy-knowledge-link').get_attribute('href'))=='knowledge.html#'+record
 print('PASS 6 legacy route mappings',flush=True)
 assert not errs,errs;b.close()
