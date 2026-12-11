"""Build a typed, source-grounded research index. Requires beautifulsoup4.
No inferred causal or pipeline edges; shared citations are navigational only.
"""
from pathlib import Path
from collections import Counter, defaultdict
import json,re,html
from bs4 import BeautifulSoup
ROOT=Path(__file__).resolve().parents[1]; DOCS=ROOT/'docs'
reader=BeautifulSoup((DOCS/'textbook.html').read_text(),'html.parser')
source=json.loads(reader.select_one('#source-json').text)
studies=json.loads((ROOT/'research_content/studies.json').read_text())
labs=json.loads((ROOT/'laboratory_content/labs.json').read_text())
chapters=json.loads((DOCS/'assets/chapter-manifest.json').read_text())
nodes={}; edges=set(); names=defaultdict(list)
def tx(x):return x.get_text(' ',strip=True) if x else ''
def add(id,kind,title,url,**kw):
    assert id not in nodes,id
    nodes[id]={'id':id,'kind':kind,'title':title,'url':url,**kw};return id
def edge(a,b,relation,basis):
    assert a in nodes and b in nodes,(a,b);edges.add((a,b,relation,basis))
def fields(x):return [[tx(dt),tx(dt.find_next_sibling('dd'))] for dt in x.select('dl.meta-grid dt')]
def cellid(k,n):return f'cell:{k}:{n}'
def chapterid(n):return f'chapter:{int(n):02}'
def cite(a,k,n,basis):edge(a,cellid(k,n),'cites source cell',basis)
def from_links(a,x,basis):
    for v in sorted({t['href'] for t in x.select('a[href]')}):
        m=re.fullmatch(r'#sources/([^/]+)/(\d+)',v)
        if m:cite(a,m[1],int(m[2]),basis)
        m=re.fullmatch(r'#ch(\d+)/(.*)',v)
        if m:edge(a,chapterid(m[1]),'links to chapter',basis)
for k,v in source.items():
    nb=add('notebook:'+k,'Notebook',k,'textbook.html#sources/'+k,description=v['path'],fields=[['Original source',str(v['origin'])],['Reader cells',str(len(v['cells']))]],notebooks=[k])
    for n,c in enumerate(v['cells'],1):
        id=add(cellid(k,n),'Source cell',f'{k} · c{n}','textbook.html#sources/'+k+'/'+str(n),description=c.get('title') or '(Untitled cell)',status='Curated setup' if c['orig'] is None else c['kind'],fields=[['Curated index (1-based)',str(n)],['Original index (0-based)',str(c['orig']) if c['orig'] is not None else 'Curated setup'],['Cell kind',c['kind']],['Saved output blocks',str(len(c.get('o',[])))]],notebooks=[k])
        edge(id,nb,'belongs to notebook','Source Browser catalog')
for c in chapters:add(chapterid(c['chapter']),'Chapter',c['title'],c['href'],description=f"Chapter {c['chapter']} · {c['sections']} sections")
for x in reader.select('#features .entry'):
    name=tx(x.select_one('summary > span')); id=add('feature:'+x['id'],'Feature',name,'textbook.html#features/'+x['id'],category=x['data-category'],description=x.get('data-transform','')+' · '+x.get('data-timeframe',''),fields=fields(x),notebooks=[x['data-source']]);names[name].append(id)
    edge(id,'notebook:'+x['data-source'],'catalogued in notebook','Feature Encyclopedia source field')
    from_links(id,x,'Feature Encyclopedia '+x['id'])
for x in reader.select('#evidence-index .entry'):
    id=add('evidence:'+x['id'],'Ledger evidence',tx(x.select_one('summary > span')),'textbook.html#evidence/'+x['id'],category=x.get('data-phase',''),status=x.get('data-status',''),fields=fields(x));from_links(id,x,'Evidence Ledger '+x['id'])
for x in reader.select('#case-studies .entry'):
    fs=[[tx(t.select_one('.evidence-label')),tx(t.select_one('p'))] for t in x.select('.case-step')]
    id=add('case:'+x['id'],'Case study',tx(x.select_one('summary > span')),'textbook.html#evidence/'+x['id'],category=x.get('data-category',''),fields=fs);from_links(id,x,'Research case study '+x['id'])
for s in studies:
    id=add('research:'+s['id'],'Research question',s['question'],f"research-{s['id']}.html",category=s['area'],description=s['abstract'],status=s['status'],fields=[['Conclusion',s['conclusion']],['Limitations','\n'.join(s['limitations'])],['Proposed next experiment (not run)',s['next']]])
    for k in s['notebooks']:edge(id,'notebook:'+k,'lists notebook','Research note source material')
    for _,route in s['chapters']:edge(id,chapterid(route.split('/')[0][2:]),'links to chapter','Research note textbook reading')
    for i,v in enumerate(s['evidence'],1):
        ev=add(f"finding:{s['id']}:{i}",'Research finding',v['title'],f"research-{s['id']}.html#finding-{i}",description=v['body'],status=v['kind'],fields=([['Recorded metric',v['metric']]] if 'metric' in v else [])+([['Validation record',v['record']]] if 'record' in v else []))
        edge(id,ev,'contains finding','Research note evidence section')
        for k,n in v['refs']:cite(ev,k,n,'Research note evidence references')
for i in range(1,8):
    x=reader.select_one(f'#ch4-h{i}'); condition=tx(x.select_one('.tu-h-line')); outcomes=[tx(t) for t in x.select('.tu-chips code')]; ref=tx(x.select_one('.tu-h-ref'))
    id=add(f'hypothesis:H{i}','Hypothesis',f'H{i} · '+tx(x.select_one('h3')),f'chapter-04.html#ch4-h{i}',description=tx(x.select_one('.tu-h-head p')),status='Historical · outcome alignment audit' if i<7 else 'Historical · descriptive sanity check',fields=[['Condition',condition],['Outcome in code','; '.join(outcomes)],['Hypothesis',tx(x.select_one('.tu-h-idea p'))],['Saved result',tx(x.select_one('.tu-h-result p'))],['Validity', 'H1–H6 require corrected forward windows and re-evaluation.' if i<7 else tx(x.select_one('.tu-warning'))],['Source annotation',ref]])
    edge('research:02',id,'examines hypothesis','Research note 02 explicitly describes H1–H7');edge(id,'chapter:04','documented in chapter','Chapter 4 Hypothesis Map')
    for original in re.findall(r'Phase 3 c(\d+)',ref):
        matches=[n for n,c in enumerate(source['data_facts-04']['cells'],1) if c['orig']==int(original)];assert len(matches)==1
        cite(id,'data_facts-04',matches[0],'Chapter 4 hypothesis source annotation (original index mapped to curated index)')
    # Exact identifier matches only; no guesses for missing features or shorthand.
    for role,value in [('mentions condition feature',condition),*[('mentions outcome feature',v) for v in outcomes]]:
        for token in set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*',value)):
            if len(names[token])==1:edge(id,names[token][0],role,'Exact unique identifier in Chapter 4 condition/outcome')
for x in labs:
    id=add('lab:'+x['id'],'Teaching lab',x['title'],f"lab-{x['id']}.html",description=x['description'],status='Synthetic teaching demonstration',category=x['category'],fields=[['Method',x['method']],['Limitation',x['limitation']]])
    edge(id,chapterid(x['chapter']),'teaches chapter concept','Lab metadata chapter reference')
# Notebook filter: direct source reference, declared notebook, or a contained finding's source.
nbmap=defaultdict(set)
for id,n in nodes.items():nbmap[id].update(n.get('notebooks',[]))
for a,b,r,_ in edges:
    if r=='cites source cell':nbmap[a].update(nbmap[b])
    elif r in ('lists notebook','catalogued in notebook'):nbmap[a].add(b.split(':',1)[1])
for a,b,r,_ in edges:
    if r=='contains finding':nbmap[a].update(nbmap[b])
for id,n in nodes.items():n['notebooks']=sorted(nbmap[id])
counts=Counter(n['kind'] for n in nodes.values()); assert counts['Feature']==399 and counts['Ledger evidence']==37 and counts['Case study']==12 and counts['Hypothesis']==7
payload={'schema':1,'nodes':list(nodes.values()),'edges':[list(x) for x in sorted(edges)],'counts':dict(counts)}
(DOCS/'assets/knowledge-data.js').write_text('window.TRADINGUNI_KNOWLEDGE = '+json.dumps(payload,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
# Reuse existing site shell, keep Reader and Labs untouched.
base=(DOCS/'archive.html').read_text();header=base[base.index('<a class="skip"'):base.index('<main')];footer=base[base.index('<footer'):base.index('</footer>')+9]
header=header.replace('aria-current="page"','').replace('href="archive.html" ','href="archive.html"')
e=html.escape
stats=''.join(f'<div><strong>{counts[k]:,}</strong><span>{e(label)}</span></div>' for k,label in [('Feature','Features'),('Hypothesis','Hypotheses'),('Case study','Case studies'),('Ledger evidence','Ledger evidence'),('Source cell','Source cells')])
body=f'''<main class="wrap knowledge" id="main"><div class="intro"><p class="eyebrow">06 / RESEARCH KNOWLEDGE SYSTEM</p><h1>Follow the evidence.</h1><p class="lead">From a research question to its hypotheses, feature definitions, recorded experiments and original notebook cells. Every connection has a declared basis.</p></div><div class="k-stats">{stats}</div><section class="k-start"><div><h2>Start with a question.</h2><p>Explore a specific record, then follow its documented relationships. Shared source cells indicate a common citation, not confirmation or causal lineage.</p></div><div class="k-shortcuts"><button data-jump="research:02">H1–H7 and forward alignment →</button><button data-jump="research:03">Discrete climate evidence →</button><button data-jump="feature:f-7">trade_count feature →</button></div></section><section aria-labelledby="explore-title" class="k-explore"><div class="k-heading"><div><p class="eyebrow">KNOWLEDGE EXPLORER</p><h2 id="explore-title">Find a record.</h2></div><a class="text-link" href="textbook.html#sources">Original Source Browser ↗</a></div><noscript><p>JavaScript is required for the explorer. Use the <a href="textbook.html#features">original feature catalog</a> or <a href="textbook.html#evidence">evidence ledger</a>.</p></noscript><div id="k-error" role="alert" hidden>Unable to load the knowledge index. The original archive is still available.</div><div class="k-grid" id="k-app" hidden><aside class="k-sidebar" aria-label="Knowledge search"><label for="k-query">Search names, formulas, evidence</label><input id="k-query" type="search" placeholder="e.g. rk_slow, climate, H1"><div class="k-filters"><label>Record type<select id="k-kind"></select></label><label>Notebook<select id="k-notebook"></select></label><label>Category / status<select id="k-category"></select></label><button id="k-clear" type="button">Clear filters</button></div><p id="k-count" role="status" aria-live="polite"></p><div id="k-results" class="k-results" aria-label="Search results"></div><button type="button" id="k-more" hidden>Show more records</button></aside><section class="k-detail" aria-label="Selected knowledge record" id="k-detail"><div id="k-record"></div><section class="k-relations" aria-labelledby="relations-title"><h3 id="relations-title">Documented relationships</h3><p class="k-muted">Select a connected record to continue exploring. Edge labels preserve the source's role.</p><div id="k-relations"></div></section><section class="k-shared" aria-labelledby="shared-title"><h3 id="shared-title">Shared-source discovery</h3><p class="k-muted">Other records citing exactly the same cell. This does not establish agreement, dependence or predictive validity.</p><div id="k-shared"></div></section></section></div></section><section class="k-boundary"><h2>What a connection means.</h2><p>Links represent explicit catalog references, reviewed note structure, exact unique identifiers, or teaching links. Historical outputs remain historical; synthetic labs are educational. A missing edge means no indexed relationship, not evidence of absence.</p><a class="text-link" href="archive.html">Browse the original archive ↗</a></section></main>'''
(DOCS/'knowledge.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="Source-grounded research knowledge explorer"><title>Research Knowledge · TradingUni</title><link rel="stylesheet" href="assets/site.css"><link rel="stylesheet" href="assets/knowledge.css"><script src="assets/site.js" defer></script><script src="assets/knowledge-data.js" defer></script><script src="assets/knowledge.js" defer></script></head><body data-page="knowledge.html">{header}{body}{footer}</body></html>',encoding='utf-8')
print('Nodes:',dict(counts),'total',len(nodes),'edges',len(edges))

# Keep all navigation and contextual record links consistent after regeneration.
if (DOCS/"assets/knowledge-data.js").exists():
    from sync_knowledge_navigation import sync
    sync()
