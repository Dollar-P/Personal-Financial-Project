"""Render the V4 research collection from reviewed editorial data. No dependencies."""
from pathlib import Path
import json, re, html
ROOT=Path(__file__).resolve().parents[1]; DOCS=ROOT/'docs'
studies=json.loads((ROOT/'research_content/studies.json').read_text())
def chapter_route(route):
    key, _, section = route.partition('/')
    if key.startswith('ch') and key[2:].isdigit() and 1 <= int(key[2:]) <= 13:
        return f'chapter-{int(key[2:]):02}.html' + ('#'+section if section else '')
    return 'textbook.html#'+route

reader=(DOCS/'textbook.html').read_text()
def embedded(key):
    return json.loads(re.search(r'<script\b[^>]*\bid="'+key+r'"[^>]*>(.*?)</script>',reader,re.S).group(1))
source=embedded('source-json'); charts=embedded('charts-json')
E=lambda x:html.escape(str(x),quote=True)
base=(DOCS/'index.html').read_text()
header=re.search(r'<header class="header">.*?</header>',base,re.S).group().replace(' aria-current="page"','').replace('href="research.html"','href="research.html" aria-current="page"')
footer=re.search(r'<footer\b.*?</footer>',base,re.S).group()
def page(title,desc,content,index=False):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="description" content="{E(desc)}"><title>{E(title)} · TradingUni</title><link rel="stylesheet" href="assets/site.css"><link rel="stylesheet" href="assets/research.css"><script src="assets/site.js" defer></script>{'<script src="assets/research.js" defer></script>' if index else ''}</head><body data-page="research.html"><a class="skip" href="#main">Skip to content</a>{header}<main id="main" class="wrap">{content}</main>{footer}</body></html>'''
def link(href,label,cls='text-link'):
    return f'<a class="{cls}" href="{E(href)}">{E(label)}</a>'
def ref(key,num):
    n=source[key]; c=n['cells'][num-1]; assert num>0
    original=f'original {c["orig"]}' if c['orig'] is not None else 'curation setup'
    return link(f'textbook.html#sources/{key}/{num}',f'{key} · c{num} ({original})','source-link')
def topic(s):return f'research-{s["id"]}.html'
def evidence(s):
    cards=[]
    for i,v in enumerate(s['evidence'],1):
        bars=''
        if 'bars' in v:
            bars='<div class="failure-bars" aria-label="Overlapping failure counts">'+''.join(f'<div><span>{E(name)}</span><strong>{n}/{total}</strong><div class="bar-track"><span style="width:{100*n/total:.2f}%"></span></div></div>' for name,n,total in v['bars'])+'</div>'
        record=link('https://github.com/Dollar-P/Personal-Financial-Project/blob/main/docs/'+v['record'],'Validation record ↗') if 'record' in v else ''
        cards.append(f'<article class="finding" id="finding-{i}"><p class="eyebrow">EVIDENCE {i:02} / {E(v["kind"])}</p><h3>{E(v["title"])}</h3>'+ (f'<p class="finding-metric">{E(v["metric"])}</p>' if 'metric' in v else '')+f'<p>{E(v["body"])}</p>{bars}<div class="source-links">'+''.join(ref(*r) for r in v['refs'])+record+'</div></article>')
    return ''.join(cards)
sections=[('question','Research question'),('method','Methodology'),('findings','Evidence'),('limitations','Limitations'),('next','Conclusion & next experiment'),('sources','Sources')]
for j,s in enumerate(studies):
    fig=''
    if 'figure' in s:
        f=s['figure']; c=charts[f['id']]; assert (DOCS/c['url']).is_file()
        fig=f'<figure class="research-figure"><a href="{E(c["url"])}"><img src="{E(c["url"])}" alt="{E(f["caption"])}" loading="lazy" decoding="async"></a><figcaption>ARCHIVED NOTEBOOK FIGURE · {E(f["caption"])}</figcaption></figure>'
    sources=''.join(f'<li>{link("textbook.html#sources/"+k,source[k]["path"])} {link("https://github.com/Dollar-P/Personal-Financial-Project/blob/main/"+source[k]["path"],"GitHub ↗")}</li>' for k in s['notebooks'])
    toc=''.join(link('#'+k,v,'toc-link') for k,v in sections)
    adjacent=''.join(link(topic(studies[n]),('← Previous: ' if n<j else 'Next: ')+studies[n]['area'],'neighbor') for n in (j-1,j+1) if 0<=n<len(studies))
    content=f'''<div class="article-top"><a class="text-link" href="research.html">← All research</a><span class="fine">RESEARCH NOTE {s['id']} / 06</span></div><header class="paper-head"><p class="eyebrow">{E(s['theme'])} / {E(s['area'])}</p><h1>{E(s['question'])}</h1><p class="lead">{E(s['abstract'])}</p><div class="paper-meta"><span class="tag">{E(s['status'])}</span><span>Curated from original notebooks</span><span>Not independently reproduced</span></div></header><div class="paper-layout"><aside class="paper-aside"><p class="fine">ON THIS PAGE</p><nav aria-label="Article contents">{toc}</nav><div class="aside-boundary">Evidence labels distinguish saved outputs, implemented code, audits and scoped tests.</div></aside><div class="paper-body"><section id="question"><p class="eyebrow">01 / RESEARCH QUESTION</p><h2>{E(s['question'])}</h2><p>{E(s['abstract'])}</p></section><section id="method"><p class="eyebrow">02 / METHODOLOGY</p><h2>How the question was investigated.</h2><ol class="method-steps">{''.join(f'<li><strong>{E(a)}</strong><p>{E(b)}</p></li>' for a,b in s['method'])}</ol></section><section id="findings"><p class="eyebrow">03 / EVIDENCE</p><h2>What the record supports.</h2><p>Saved outputs and implementation observations are not new experiments. Each item links to curated source cells; original indices are zero-based.</p>{evidence(s)}{fig}</section><section id="limitations"><p class="eyebrow">04 / LIMITATIONS</p><h2>What remains unresolved.</h2><ul class="limitations">{''.join(f'<li>{E(v)}</li>' for v in s['limitations'])}</ul></section><section id="next"><p class="eyebrow">05 / CONCLUSION & NEXT EXPERIMENT</p><h2>What this changes.</h2><p>{E(s['conclusion'])}</p><div class="next-experiment"><strong>Proposed next experiment · not yet run</strong><p>{E(s['next'])}</p></div></section><section id="sources"><p class="eyebrow">06 / SOURCE MATERIAL</p><h2>Read the original work.</h2><h3>Notebook sources</h3><ul class="source-list">{sources}</ul><h3>Textbook reading</h3><div class="source-links">{''.join(link(chapter_route(route),label) for label,route in s['chapters'])}</div></section><nav class="paper-neighbors" aria-label="Adjacent research notes">{adjacent}</nav></div></div>'''
    (DOCS/topic(s)).write_text(page(s['question'],s['abstract'],content),encoding='utf-8')
cards=''.join(f'''<article id="study-{s['id']}" class="research-card" data-theme-group="{E(s['theme'])}" data-status="{E(s['status'])}"><div class="card-top"><span class="fine">NOTE {s['id']} / {E(s['theme'])}</span><span class="tag">{E(s['status'])}</span></div><p class="research-area">{E(s['area'])}</p><h2><a href="{topic(s)}">{E(s['question'])}</a></h2><p>{E(s['abstract'])}</p><div class="card-bottom"><span class="fine">{len(s['notebooks'])} notebooks · {len(s['evidence'])} evidence items</span>{link(topic(s),'Read research note →')}</div></article>''' for s in studies)
filters=''.join(f'<option>{E(v)}</option>' for v in sorted({s['theme'] for s in studies}))
statuses=''.join(f'<option>{E(v)}</option>' for v in sorted({s['status'] for s in studies}))
content=f'''<div class="intro research-intro"><p class="eyebrow">01 / RESEARCH COLLECTION</p><h1>Questions, evidence,<br>and better questions.</h1><p class="lead">Six research notes trace the path from measuring markets to evaluating decision systems. Read what was investigated, what the evidence supports, and what remains unresolved.</p></div><div class="collection-summary"><div><strong>{len(studies):02}</strong><span>Research notes</span></div><div><strong>{sum(len(s['notebooks']) for s in studies)}</strong><span>Source notebooks</span></div><div><strong>{sum(len(s['evidence']) for s in studies)}</strong><span>Evidence items</span></div><p>Historical evidence · No fresh market-data runs</p></div><section class="collection-feature"><p class="eyebrow">START WITH THE EVIDENCE</p><div><h2>What if the result is zero?</h2><p>None of the 125 discrete climates passed the strict historical selection criteria. A negative result can motivate a new representation without proving that the new approach works.</p>{link('research-03.html#findings','Read the climate investigation →')}</div></section><section aria-label="Research notes" class="collection"><div class="collection-heading"><h2>Research notes</h2><p id="result-count" role="status" aria-live="polite">6 notes</p></div><div id="research-filters" class="research-filters" hidden><label>Search notes<input id="research-query" type="search" placeholder="Search questions, evidence, topics…"></label><label>Research area<select id="research-theme"><option value="">All areas</option>{filters}</select></label><label>Evidence status<select id="research-status"><option value="">All statuses</option>{statuses}</select></label><button type="button" id="research-clear">Clear</button></div><div class="research-grid">{cards}</div><p id="no-notes" hidden>No matching research notes. Clear filters to see all six.</p></section><div class="endcap"><div><h2>Want the complete record?</h2><p>The textbook explains the methods; the archive preserves the underlying material.</p></div><div class="actions">{link('reading.html','Textbook →')}{link('experiments.html','Evidence ledger →')}{link('archive.html','Archive →')}{link('knowledge.html','Knowledge system →')}</div></div>'''
(DOCS/'research.html').write_text(page('Research','Research notes, evidence, methodology and limitations.',content,True),encoding='utf-8')
print(f'Rendered {len(studies)} research notes and collection.')

# Keep all navigation and contextual record links consistent after regeneration.
if (DOCS/"assets/knowledge-data.js").exists():
    from sync_knowledge_navigation import sync
    sync()
