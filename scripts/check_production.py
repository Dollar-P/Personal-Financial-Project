"""Production metadata and byte-exact local HTTP checks."""
from pathlib import Path
from bs4 import BeautifulSoup as B
from urllib.parse import urlsplit, unquote, quote
from urllib.request import urlopen
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from threading import Thread
from xml.etree import ElementTree as ET
from functools import partial
import json, hashlib
from sync_production import BASE
D=Path(__file__).resolve().parents[1]/'docs'
files=sorted(D.glob('*.html')); assert len(files)==35
sitemap={x.text for x in ET.parse(D/'sitemap.xml').findall('.//{*}loc')}
assert sitemap=={BASE+('' if f.name=='index.html' else f.name) for f in files if f.name!='textbook.html'}
assets=set(); inventory=[]
for f in files:
    s=B(f.read_text(encoding='utf-8'),'html.parser')
    canonical=s.select('link[rel=canonical]'); assert len(canonical)==1 and canonical[0]['href']==BASE+('' if f.name=='index.html' else f.name),f
    assert s.title and s.html.get('lang') in ('th','en') and s.select_one('meta[name=description]') and s.select_one('meta[property="og:title"]'),f
    assert s.select_one('a.skip[href="#main"]') and s.select_one('main#main[tabindex="-1"]'),f
    assert s.select_one('link[rel=icon]'),f
    if f.name=='textbook.html':assert s.select_one('meta[name=robots]')['content']=='noindex,follow'
    else:assert not s.select_one('meta[name=robots]'),f
    local=set()
    for el in s.select('script[src],img[src],link[href]'):
        u=urlsplit(el.get('src') or el.get('href'))
        if u.scheme or u.netloc or not u.path:continue
        path=unquote(u.path);assert (D/path).is_file(),(f.name,path);local.add(path)
    assets.update(local)
    for el in s.select('img'):assert el.has_attr('alt'),(f.name,el)
    for el in s.select('input:not([type=hidden]),select,textarea'):
        assert el.get('aria-label') or el.get('aria-labelledby') or el.find_parent('label') or (el.get('id') and s.find('label',attrs={'for':el['id']})),(f.name,el)
    if f.name!='knowledge.html':assert 'knowledge-data.js' not in str(s.head)
    inventory.append({'page':f.name,'html_bytes':f.stat().st_size,'direct_local_asset_bytes':sum((D/a).stat().st_size for a in local),'direct_assets':len(local)})
assert 'source-json' not in (D/'index.html').read_text()
# Guard against accidental reintroduction of the V3 monolith or global knowledge payload.
byname={x['page']:x for x in inventory}
assert byname['index.html']['html_bytes']<=12_000 and byname['index.html']['direct_local_asset_bytes']<=40_000
assert all(x['html_bytes']<=200_000 for x in inventory if x['page'].startswith('chapter-'))
class Handler(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass
    def translate_path(self,path):
        prefix="/Personal-Financial-Project/"
        if not urlsplit(path).path.startswith(prefix):return str(D/"__missing__")
        return super().translate_path(path.replace(prefix,"/",1))
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Handler,directory=str(D)));t=Thread(target=server.serve_forever,daemon=True);t.start()
try:
    targets={f.name for f in files}|assets|{'sitemap.xml','assets/chapter-index.json','assets/chapter-manifest.json','source_map.json','path_map.json'}
    for path in sorted(targets):
        with urlopen(f'http://127.0.0.1:{server.server_port}/Personal-Financial-Project/'+quote(path),timeout=15) as res:
            assert res.status==200 and hashlib.sha256(res.read()).digest()==hashlib.sha256((D/path).read_bytes()).digest(),path
    with urlopen(f'http://127.0.0.1:{server.server_port}/Personal-Financial-Project/',timeout=10) as r:assert r.read()==(D/'index.html').read_bytes()
finally:server.shutdown();server.server_close();t.join()
print(f'PASS {len(files)} pages, {len(sitemap)} sitemap URLs, accessible form names/skip links and {len(targets)+1} real local HTTP responses (byte matched).')
print(json.dumps(inventory,indent=2))
