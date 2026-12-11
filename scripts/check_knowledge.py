"""Validate graph integrity, source routes and preservation of evidence semantics."""
from pathlib import Path
from collections import Counter
import json,re
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]; D=ROOT/'docs'
p=json.loads((D/'assets/knowledge-data.js').read_text().split(' = ',1)[1].strip().removesuffix(';'))
n={x['id']:x for x in p['nodes']};assert len(n)==len(p['nodes']); assert len(set(map(tuple,p['edges'])))==len(p['edges'])
reader=BeautifulSoup((D/'textbook.html').read_text(),'html.parser');src=json.loads(reader.select_one('#source-json').text)
counts=Counter(x['kind'] for x in n.values()); assert counts==p['counts']; assert counts['Feature']==len(reader.select('#features .entry'))==399;assert counts['Ledger evidence']==37;assert counts['Source cell']==sum(len(x['cells']) for x in src.values());assert counts['Hypothesis']==7
pages={}
for x in n.values():
    f,_,h=x['url'].partition('#');assert (D/f).is_file()
    if h.startswith('sources/'):
        parts=h.split('/');assert parts[1] in src
        if len(parts)==3:
            i=int(parts[2]);assert 1<=i<=len(src[parts[1]]['cells']);c=src[parts[1]]['cells'][i-1];assert x['fields'][1][1]==(str(c['orig']) if c['orig'] is not None else 'Curated setup')
    elif h:
        if f not in pages:pages[f]=set(t['id'] for t in BeautifulSoup((D/f).read_text(),'html.parser').select('[id]'))
        assert all(t in pages[f] for t in h.split('/')),(x['id'],h)
allowed={'belongs to notebook','catalogued in notebook','cites source cell','links to chapter','lists notebook','contains finding','examines hypothesis','documented in chapter','mentions condition feature','mentions outcome feature','teaches chapter concept'}
for a,b,r,basis in p['edges']:
    assert a in n and b in n and a!=b and r in allowed and basis
    if r=='cites source cell':assert n[b]['kind']=='Source cell'
    if r.startswith('mentions '):assert n[a]['kind']=='Hypothesis' and n[b]['kind']=='Feature' and re.search(r'\b'+re.escape(n[b]['title'])+r'\b',n[a]['fields'][0 if r=='mentions condition feature' else 1][1])
    if r=='teaches chapter concept':assert n[a]['kind']=='Teaching lab' and n[b]['kind']=='Chapter'
assert all('alignment audit' in n[f'hypothesis:H{i}']['status'] for i in range(1,7));assert 'sanity check' in n['hypothesis:H7']['status']
assert len([x for x in n.values() if x['kind']=='Source cell' and x['status']=='Curated setup'])==24
print(f'PASS {len(n)} unique records, {len(p["edges"])} typed relationships, source routes and original indices; 1703 original cells + 24 curated setup cells')
