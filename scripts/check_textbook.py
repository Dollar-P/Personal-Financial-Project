"""V4.3 integrity checks; no browser or new market experiment required."""
from pathlib import Path
from bs4 import BeautifulSoup
import json
import re
ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
legacy=BeautifulSoup((DOCS/'textbook.html').read_text(encoding='utf-8'),'html.parser')
manifest=json.loads((DOCS/'assets/chapter-manifest.json').read_text())
search=json.loads((DOCS/'assets/chapter-index.json').read_text())
assert len(manifest)==13
assert len(search)==13+sum(x['sections'] for x in manifest)
sections=figures=controls=0
for n,item in enumerate(manifest,1):
    path=DOCS/item['href']; new=BeautifulSoup(path.read_text(encoding='utf-8'),'html.parser')
    p=legacy.find('article',id=f'ch{n}');q=new.find('article',id=f'ch{n}')
    assert item['chapter']==n and len(new.select('article.page'))==1 and not q.has_attr('hidden')
    # Preserve all original text, formulas, input defaults, charts and IDs.
    assert p.get_text()==q.get_text(), n
    assert len(p.find_all())==len(q.find_all()), n
    for old,cur in zip(p.find_all(),q.find_all()):
        assert old.name==cur.name
        a,b=dict(old.attrs),dict(cur.attrs)
        if old.name=='a' and 'href' in a:
            href=a.pop('href'); actual=b.pop('href')
            if href.startswith('#'):
                key,_,section=href[1:].partition('/')
                if re.fullmatch(r'ch(?:[1-9]|1[0-3])',key):
                    expected=('#'+(section or key)) if key==f'ch{n}' else f'chapter-{int(key[2:]):02}.html'+('#'+section if section else '')
                else:expected='textbook.html'+href
                assert actual==expected,(n,href,actual,expected)
            else:assert href==actual
        assert a==b,(n,old.name,a,b)
    assert not new.find('script',id='source-json') and not new.find('script',id='charts-json')
    assert len(new.select('#right-nav a'))==item['sections']
    assert len(p.select('img'))==item['figures']
    scripts=[x.get('src') for x in new.find_all('script')]
    labs=[x for x in scripts if x and x.startswith('assets/reader/script-')]
    assert labs==([f'assets/reader/script-{n+3:02}.js'] if n>1 else [])
    sections+=item['sections'];figures+=item['figures'];controls+=len(p.select('input,select,button'))
    ids={x['id'] for x in new.select('[id]')}
    for entry in [x for x in search if x['chapter']==n]:
        file,_,anchor=entry['href'].partition('#'); assert file==path.name and (not anchor or anchor in ids)
    assert path.stat().st_size<200_000
print(f'PASS 13 standalone chapters: {sections} section entries, {figures} figure elements, {controls} original input/select/button elements, {len(search)} search entries; original article text and attributes preserved except routing and visibility.')
