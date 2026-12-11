"""Regression checks for all navigation entry points and deep links."""
from pathlib import Path
from bs4 import BeautifulSoup as B
from urllib.parse import unquote
from sync_knowledge_navigation import NAV,group,sync
import json,hashlib
D=Path(__file__).resolve().parents[1]/'docs'
files=sorted(D.glob('*.html'));assert len(files)==35
nodes={x['id']:x for x in json.loads((D/'assets/knowledge-data.js').read_text().split(' = ',1)[1].strip().removesuffix(';'))['nodes']}
counts={'site navigation':0,'chapter navigation':0,'legacy navigation':0,'record links':0}
for path in files:
    s=B(path.read_text(),'html.parser');name=path.name
    if name.startswith('chapter-'):
        assert s.select_one('#left-nav a[href="knowledge.html"]'),name
        a=s.select_one('.chapter-meta a.knowledge-chapter-link');assert a and nodes[unquote(a['href'].split('#')[1])]['url']==name,name
        counts['chapter navigation']+=1
    elif name=='textbook.html':
        assert s.select_one('#left-nav #legacy-knowledge-link[href="knowledge.html"]') and s.select_one('script[src="assets/legacy-knowledge.js"]');counts['legacy navigation']+=1
    else:
        nav=s.select('#nav > a');assert [(a['href'],a.get_text(strip=True)) for a in nav]==NAV,name
        assert [a['href'] for a in nav if a.get('aria-current')=='page']==[group(name)],name
        counts['site navigation']+=1
        if name.startswith(('research-','lab-')):
            assert any(nodes[unquote(a['href'].split('#')[1])]['url']==name for a in s.select('a[href^="knowledge.html#"]')),name
        if name.startswith('research-'):
            for a in s.select('article.finding'):
                l=a.select_one('a[href^="knowledge.html#"]');assert l and nodes[unquote(l['href'].split('#')[1])]['url']==name+'#'+a['id'],name
    for a in s.select('a[href^="knowledge.html#"]'):
        assert unquote(a['href'].split('#')[1]) in nodes,(name,a['href']);counts['record links']+=1
    assert s.select_one('a[href^="knowledge.html"]'),name
assert counts=={'site navigation':21,'chapter navigation':13,'legacy navigation':1,'record links':47},counts
before={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files};sync();assert before=={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in files},'sync not idempotent'
print('PASS',counts,'all 35 pages connected; idempotent sync')
