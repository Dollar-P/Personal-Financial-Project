"""Check V4 static routes, assets and JS syntax without browser dependencies."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import shutil
import subprocess

DOCS = Path(__file__).resolve().parents[1] / 'docs'

class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(); self.ids=set(); self.links=[]; self.assets=[]; self.data={}; self.current=None
        self.feed(path.read_text(encoding='utf-8'))
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.add(a['id'])
        if tag=='a' and 'href' in a:self.links.append(a['href'])
        if tag in ('script','img') and a.get('src'):self.assets.append(a['src'])
        if tag=='link' and a.get('rel')=='stylesheet':self.assets.append(a['href'])
        if tag=='script' and a.get('type')=='application/json':self.current=a['id'];self.data[self.current]=''
    def handle_data(self, data):
        if self.current:self.data[self.current]+=data
    def handle_endtag(self, tag):
        if tag=='script':self.current=None

pages={p.name:Page(p) for p in DOCS.glob('*.html')}
reader=pages['textbook.html']
knowledge_ids={n['id'] for n in json.loads((DOCS/'assets/knowledge-data.js').read_text().split(' = ',1)[1].strip().removesuffix(';'))['nodes']}
labs=json.loads((DOCS.parent/'laboratory_content/labs.json').read_text())
assert len(pages)==27+len(labs)
assert all(f"lab-{x['id']}.html" in pages for x in labs)
assert all(f'ch{i}' in reader.ids for i in range(1,14))
assert set('home journey portfolio features models workflow evidence math audit sources'.split()) <= reader.ids
for name,page in pages.items():
    for asset in page.assets:
        if not urlsplit(asset).scheme:assert (DOCS/asset).is_file(), (name,asset)
    if name=='textbook.html':continue # reader implements its own hash router and dynamic source cells
    for href in page.links:
        u=urlsplit(href)
        if u.scheme:continue
        if u.path and u.path not in pages:
            assert (DOCS/u.path).is_file(), (name,href)
            continue
        target=pages[u.path or name]
        if u.fragment:
            parts=u.fragment.split('/')
            if u.path=='knowledge.html':
                assert unquote(u.fragment) in knowledge_ids, (name,href)
            elif u.path=='textbook.html' and parts[0]=='sources' and len(parts)>1:
                catalog=json.loads(reader.data['source-json'])
                assert parts[1] in catalog, (name,href)
                if len(parts)==3:assert 1<=int(parts[2])<=len(catalog[parts[1]]['cells']), (name,href)
            else:assert all(part in target.ids for part in parts), (name,href)
charts=json.loads(reader.data['charts-json'])
assert all((DOCS/c['url']).is_file() for c in charts.values())
assert len(json.loads(reader.data['source-json']))==15
for k in reader.data:json.loads(reader.data[k])
if shutil.which('node'):
    for p in (DOCS/'assets').rglob('*.js'):subprocess.run(['node','--check',str(p)],check=True)
    print('PASS JavaScript syntax')
else:print('SKIP JavaScript syntax: Node.js unavailable')
print(f'PASS {len(pages)} HTML pages, 13 chapters, original catalog routes, local links and {len(charts)} chart references')
