"""Chromium QA with local HTML/CSS/JS embedded, so no server is required.
Requires playwright, bs4 and Chromium. Set CHROMIUM_PATH if needed.
"""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import json, os, sys
ROOT=Path(__file__).resolve().parents[1]; DOCS=ROOT/'docs'
labs=json.loads((ROOT/'laboratory_content/labs.json').read_text())
files=['playground.html']+[f"lab-{x['id']}.html" for x in labs]
def inline(name):
    soup=BeautifulSoup((DOCS/name).read_text(),'html.parser')
    for t in soup.select('link[rel=stylesheet]'):
        st=soup.new_tag('style');st.string=(DOCS/t['href']).read_text();t.replace_with(st)
    for t in soup.select('script[src]'):
        st=soup.new_tag('script');st.string=(DOCS/t['src']).read_text();t.decompose();soup.body.append(st)
    return str(soup)
# Flat-color contrast scan on rendered visible text, excluding SVG and transparent gradients.
scan=r'''()=>{const parse=s=>{const a=(s.match(/[\d.]+/g)||[]).map(Number);return a},mix=(a,b)=>[0,1,2].map(i=>a[i]*(a[3]??1)+b[i]*(1-(a[3]??1))),lum=a=>a.slice(0,3).map(v=>{v/=255;return v<=.04045?v/12.92:((v+.055)/1.055)**2.4}).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0),bad=[];for(const el of document.querySelectorAll('main *')){if(!el.getClientRects().length||!Array.from(el.childNodes).some(n=>n.nodeType===3&&n.textContent.trim())||el.closest('svg,script,style'))continue;const st=getComputedStyle(el);if(st.visibility!=='visible')continue;const stack=[];for(let p=el;p;p=p.parentElement){let a=parse(getComputedStyle(p).backgroundColor);stack.push(a);if((a[3]??1)===1)break}let bg=stack.reverse().reduce((b,a)=>mix(a,b),[255,255,255]),fg=mix(parse(st.color),bg),a=lum(fg),b=lum(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05),large=parseFloat(st.fontSize)>=24||(parseFloat(st.fontSize)>=18.66&&parseInt(st.fontWeight)>=700);if(ratio<(large?3:4.5))bad.push([el.textContent.trim().slice(0,50),ratio]);}return {overflow:document.documentElement.scrollWidth-innerWidth,bad}}'''
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu'])
    errors=[]
    configs=0;changes=0
    for name in files:
        page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_content(inline(name),wait_until='domcontentloaded');page.wait_for_timeout(50)
        if name=='playground.html':
            assert page.locator('.lab-card:visible').count()==8
            page.locator('[data-filter="Methodology"]').click();assert page.locator('.lab-card:visible').count()==2
            page.locator('[data-filter="All"]').click();assert page.locator('.lab-card:visible').count()==8
        else:
            assert page.locator('#lab-metrics strong').count()>=3
            assert page.locator('#lab-plot polyline,#lab-plot circle,#lab-plot rect').count()>0
            default=page.locator('#lab-metrics').inner_text();initial=page.locator('#lab-controls input,#lab-controls select').evaluate_all('(els)=>els.map(e=>e.value)')
            for el in page.locator('#lab-controls input,#lab-controls select').all():
                el.evaluate('e=>{e.value=e.tagName==="SELECT"?e.options[e.options.length-1].value:e.min;e.dispatchEvent(new Event("input",{bubbles:true}))}')
                assert 'NaN' not in page.locator('#lab-metrics').inner_text();assert page.locator('#lab-table tbody tr').count()>0
                el.evaluate('e=>{e.value=e.tagName==="SELECT"?e.options[0].value:e.max;e.dispatchEvent(new Event("input",{bubbles:true}))}')
                assert 'NaN' not in page.locator('#lab-metrics').inner_text();changes+=2
            page.locator('#lab-reset').click();assert page.locator('#lab-metrics').inner_text()==default
            assert page.locator('#lab-controls input,#lab-controls select').evaluate_all('(els)=>els.map(e=>e.value)')==initial
            page.locator('.lab-detail summary').click();assert page.locator('#lab-table').is_visible()
            page.locator('.lab-detail summary').click()
        for theme in ['light','dark']:
            page.evaluate('(t)=>document.documentElement.dataset.theme=t',theme)
            for width in [1440,390]:
                page.set_viewport_size({'width':width,'height':1000});result=page.evaluate(scan);assert result['overflow']<=0,(name,theme,width,result);assert not result['bad'],(name,theme,width,result);configs+=1
                if len(sys.argv)>1 and name in ['playground.html','lab-market-geometry.html','lab-walk-forward.html','lab-trade-events.html']:
                    out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);page.screenshot(path=str(out/f'{name[:-5]}-{theme}-{width}.png'),full_page=True)
        page.close();print('PASS',name,flush=True)
    assert not errors,errors
    browser.close();print(f'PASS {configs} viewport/theme configurations; {changes} control changes; all resets and collection filters; no uncaught JavaScript errors.')
