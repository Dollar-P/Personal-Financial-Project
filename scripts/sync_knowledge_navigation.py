"""Idempotently connect all generated pages to Knowledge; no HTML parser dependency."""
from pathlib import Path
import re, json
from urllib.parse import quote
from html import escape
DOCS=Path(__file__).resolve().parents[1]/'docs'
NAV=[('index.html','Home'),('research.html','Research'),('reading.html','Textbook'),('experiments.html','Experiments'),('playground.html','Playground'),('knowledge.html','Knowledge'),('archive.html','Archive')]
def target(record=None):
    return 'knowledge.html'+('#'+quote(record,safe='') if record else '')
def link(label,record=None,cls='text-link',**attrs):
    return '<a class="'+cls+'" href="'+target(record)+'"'+''.join(' '+k.replace('_','-')+'="'+escape(v,quote=True)+'"' for k,v in attrs.items())+'>'+escape(label)+'</a>'
def context(label,record=None):
    return '<p class="knowledge-context">'+link(label,record)+'</p>'
def group(name):
    if name.startswith('research-'):return 'research.html'
    if name.startswith('lab-'):return 'playground.html'
    return name

def sync():
    payload=json.loads((DOCS/'assets/knowledge-data.js').read_text().split(' = ',1)[1].strip().removesuffix(';'))
    byurl={n['url']:n['id'] for n in payload['nodes']}
    for path in sorted(DOCS.glob('*.html')):
        name=path.name; s=path.read_text(encoding='utf-8'); old=s
        if name.startswith('chapter-'):
            # Only touch the reader shell; original article markup must remain unchanged.
            record=byurl[name]
            s=re.sub(r'<a\b[^>]*\bdata-knowledge-nav="chapter"[^>]*>.*?</a>','',s)
            s=re.sub(r'<a\b[^>]*\bdata-knowledge-context="chapter"[^>]*>.*?</a>','',s)
            a=link('Knowledge ↗',None,'knowledge-reader-nav',data_knowledge_nav='chapter')
            s=re.sub(r'(<nav\b[^>]*\bid="left-nav"[^>]*>)(.*?<a\b[^>]*href="reading.html"[^>]*>.*?</a>)',lambda m:m[1]+m[2]+a,s,count=1,flags=re.S)
            a=link('Related knowledge ↗',record,'knowledge-chapter-link',data_knowledge_context='chapter')
            s=re.sub(r'(<div class="chapter-meta[^>]*>.*?)(<button\b[^>]*\bid="mark-read")',lambda m:m[1]+a+m[2],s,count=1,flags=re.S)
        elif name=='textbook.html':
            s=re.sub(r'<a\b[^>]*\bdata-knowledge-nav="legacy"[^>]*>.*?</a>','',s)
            a=link('Knowledge Explorer ↗',None,'knowledge-reader-nav',data_knowledge_nav='legacy',id='legacy-knowledge-link')
            s=re.sub(r'(<nav\b[^>]*\bid="left-nav"[^>]*>)',lambda m:m[1]+a,s,count=1)
            if 'assets/legacy-knowledge.js' not in s:s=s.replace('</body>','<script src="assets/legacy-knowledge.js" defer></script></body>')
        else:
            nav=''.join(f'<a href="{url}"'+(' aria-current="page"' if url==group(name) else '')+f'>{label}</a>' for url,label in NAV)
            s,n=re.subn(r'(<nav\b[^>]*\bid="nav"[^>]*>).*?(</nav>)',lambda m:m[1]+nav+m[2],s,count=1,flags=re.S);assert n==1,name
            s=re.sub(r'<p class="knowledge-context">.*?</p>','',s,flags=re.S)
            if name=='index.html':
                s=s.replace('<a class="secondary" data-knowledge-hero="true" href="knowledge.html">Explore knowledge</a>','')
                s=s.replace('<a class="secondary" href="reading.html">Read the textbook</a>','<a class="secondary" href="reading.html">Read the textbook</a><a class="secondary" data-knowledge-hero="true" href="knowledge.html">Explore knowledge</a>',1)
            elif name in ('research.html','reading.html','experiments.html','playground.html'):
                label={'research.html':'Explore research relationships ↗','reading.html':'Explore chapters and related knowledge ↗','experiments.html':'Explore evidence and source relationships ↗','playground.html':'Explore the knowledge behind the laboratories ↗'}[name]
                s=re.sub(r'(<div class="intro\b[^>]*>.*?</p>\s*</div>)',lambda m:m[1][:-6]+context(label)+'</div>',s,count=1,flags=re.S)
            elif name in byurl:
                label='Explore this research question in Knowledge ↗' if name.startswith('research-') else 'Explore this lab in Knowledge ↗'
                cls='paper-head' if name.startswith('research-') else 'lab-heading'
                s=re.sub(r'(<header class="'+cls+r'"[^>]*>.*?)(</header>)',lambda m:m[1]+context(label,byurl[name])+m[2],s,count=1,flags=re.S)
            if name.startswith('research-'):
                s=re.sub(r'(<article class="finding" id="(finding-\d+)"[^>]*>.*?)(</article>)',lambda m:m[1]+context('Explore this finding in Knowledge ↗',byurl[name+'#'+m[2]])+m[3],s,flags=re.S)
            if name=='experiments.html':
                s=re.sub(r'(<article class="evidence"[^>]*>.*?href="(research-\d+\.html#finding-\d+)".*?)(</article>)',lambda m:m[1]+context('Explore this finding in Knowledge ↗',byurl[m[2]])+m[3],s,flags=re.S)
        if s!=old:path.write_text(s,encoding='utf-8')
    from sync_production import sync as sync_production
    sync_production()
    print('Knowledge navigation synchronized across',len(list(DOCS.glob('*.html'))),'pages')
if __name__=='__main__':sync()
