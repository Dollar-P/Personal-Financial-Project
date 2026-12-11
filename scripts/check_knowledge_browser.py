"""Offline browser tests for the explorer; requires Playwright + Chromium."""
from pathlib import Path
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright
import os,sys
D=Path(__file__).resolve().parents[1]/'docs'
soup=BeautifulSoup((D/'knowledge.html').read_text(),'html.parser')
for t in soup.select('link[rel=stylesheet]'):
    st=soup.new_tag('style');st.string=(D/t['href']).read_text();t.replace_with(st)
for t in soup.select('script[src]'):
    st=soup.new_tag('script');st.string=(D/t['src']).read_text();t.decompose();soup.body.append(st)
# Same flat-color scan as Phase 4 (excludes SVG, gradients and image content).
scan=(D.parent/'scripts/check_laboratory_browser.py').read_text().split("scan=r'''",1)[1].split("'''",1)[0]
with sync_playwright() as pw:
    b=pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage','--disable-gpu']);p=b.new_page(viewport={'width':1440,'height':1000});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content(str(soup),wait_until='domcontentloaded')
    assert p.locator('#k-app').is_visible();assert '2,240' in p.locator('#k-count').inner_text()
    p.locator('#k-kind').select_option('Feature');assert '399 records' in p.locator('#k-count').inner_text()
    p.locator('#k-more').click();assert p.locator('#k-results button').count()==48
    p.locator('#k-query').fill('trade_count');p.locator('#k-results button').first.click();assert p.locator('.k-record-title').inner_text()=='trade_count';assert p.locator('.k-original').get_attribute('href')=='textbook.html#features/f-7'
    assert p.locator('#k-relations').get_by_text('cites source cell',exact=False).count()>0
    p.locator('#k-notebook').select_option('data_facts-01');assert 'trade_count' in p.locator('#k-results button').first.inner_text()
    p.locator('#k-query').fill('nonsense-zz-xyz');assert '0 records' in p.locator('#k-count').inner_text()
    p.locator('#k-clear').click();p.locator('[data-jump="research:02"]').click();assert 'Can interpretable' in p.locator('.k-record-title').inner_text()
    p.locator('#k-relations button').filter(has_text='H1 · Activity').first.click();assert 'H1 · Activity' in p.locator('.k-record-title').inner_text();assert 'alignment audit' in p.locator('#k-record').inner_text();assert 'Exact shared citations' in p.locator('#k-shared').inner_text()
    p.locator('#k-kind').select_option('Ledger evidence');assert '37 records' in p.locator('#k-count').inner_text()
    p.locator('#k-clear').click();p.locator('[data-jump="research:03"]').click();assert 'Can market context' in p.locator('.k-record-title').inner_text()
    for theme in ['light','dark']:
        p.evaluate('(t)=>document.documentElement.dataset.theme=t',theme)
        for w in [1440,390]:
            p.set_viewport_size({'width':w,'height':1000});r=p.evaluate(scan);assert r['overflow']<=0,r;assert not r['bad'],r
            if len(sys.argv)>1:
                out=Path(sys.argv[1]);out.mkdir(parents=True,exist_ok=True);p.evaluate('window.scrollTo(0,0)');p.screenshot(path=str(out/f'knowledge-{theme}-{w}.png'),full_page=True)
            print('PASS',theme,w,flush=True)
    assert not errors,errors;b.close();print('PASS search, combined filters, pagination, empty state, reset, related records, shared citations, source links, 4 theme/viewport configurations; no uncaught JS errors')
