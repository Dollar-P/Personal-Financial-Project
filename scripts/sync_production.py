"""Idempotent release metadata for all generated pages; no article rewriting."""
from pathlib import Path
import re, html
from xml.etree.ElementTree import Element, SubElement, tostring, register_namespace
D=Path(__file__).resolve().parents[1]/'docs'
BASE='https://dollar-p.github.io/Personal-Financial-Project/'
START='<!-- production:v4.6 -->'; END='<!-- /production:v4.6 -->'
def sync():
    urls=[]
    for p in sorted(D.glob('*.html')):
        s=p.read_text(encoding='utf-8'); s=re.sub(re.escape(START)+r'.*?'+re.escape(END),'',s,flags=re.S)
        url=BASE+('' if p.name=='index.html' else p.name)
        title=html.unescape(re.search(r'<title>(.*?)</title>',s,re.S)[1]); title=title.replace('Research Textbook V3 Bilingual','Research reference archive')
        m=re.search(r'<meta\b[^>]*\bname=["\']description["\'][^>]*>',s,re.I)
        desc='Historical quantitative research, methods and evidence from TradingUni.'
        if m:
            c=re.search(r'\bcontent=(["\'])(.*?)\1',m[0]); desc=html.unescape(c[2]) if c else desc
        if p.name=='textbook.html':
            s=re.sub(r'<title>.*?</title>','<title>TradingUni · Research reference archive</title>',s,count=1,flags=re.S)
            desc='Original Thai research reference archive, source cells and historical evidence. English machine translation is optional.'
            if m:s=s.replace(m[0],f'<meta name="description" content="{html.escape(desc,quote=True)}">',1)
        lang='th' if p.name.startswith('chapter-') or p.name=='textbook.html' else 'en'
        esc=lambda x:html.escape(x,quote=True)
        tags=[f'<link rel="canonical" href="{url}">','<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">','<meta name="theme-color" content="#f8f9f6" media="(prefers-color-scheme: light)">','<meta name="theme-color" content="#151c18" media="(prefers-color-scheme: dark)">','<meta property="og:type" content="website">','<meta property="og:site_name" content="TradingUni">',f'<meta property="og:title" content="{esc(title)}">',f'<meta property="og:description" content="{esc(desc)}">',f'<meta property="og:url" content="{url}">',f'<meta property="og:locale" content="{"th_TH" if lang=="th" else "en_US"}">','<meta name="twitter:card" content="summary">','<link rel="stylesheet" href="assets/production.css">']
        if p.name=='textbook.html':tags.append('<meta name="robots" content="noindex,follow">')
        else: urls.append(url)
        # Shared shell theme before render; existing chapter bootstrapping is preserved.
        if 'assets/site.js' in s:
            if 'assets/chapter-theme.js' not in s:s=s.replace('</title>','</title><script src="assets/chapter-theme.js"></script>',1)
        s=s.replace('</head>',START+''.join(tags)+END+'</head>',1)
        # No change inside original chapter articles. Give language controls explicit names.
        if lang=='th':
            s=re.sub(r'(<button\b[^>]*\bdata-lang="en"[^>]*)(>)',lambda m:m[1]+('' if 'aria-label=' in m[1] else ' aria-label="English (automatic translation)" title="English: automatic translation, internet required"')+m[2],s)
            s=re.sub(r'(<button\b[^>]*\bdata-lang="th"[^>]*)(>)',lambda m:m[1]+('' if 'aria-label=' in m[1] else ' aria-label="Thai (original text)" title="Thai: original text"')+m[2],s)
        # Make skip-link destinations focusable without modifying article markup.
        s=re.sub(r'(<main\b[^>]*\bid="main"[^>]*)(>)',lambda m:m[1]+('' if 'tabindex=' in m[1] else ' tabindex="-1"')+m[2],s,count=1)
        if p.name=='reading.html':
            s=s.replace(' English reading uses partial localized text and optional machine translation; it is not an independently reviewed edition.','').replace('Original Thai lessons, mathematical examples, interactive labs and links to the evidence.', 'Original Thai lessons, mathematical examples, interactive labs and links to the evidence. English reading uses partial localized text and optional machine translation; it is not an independently reviewed edition.')
        p.write_text(s,encoding='utf-8')
    ns='http://www.sitemaps.org/schemas/sitemap/0.9';register_namespace('',ns);root=Element('{'+ns+'}urlset')
    for url in urls:SubElement(SubElement(root,'{'+ns+'}url'),'{'+ns+'}loc').text=url
    (D/'sitemap.xml').write_bytes(b'<?xml version="1.0" encoding="UTF-8"?>\n'+tostring(root,encoding='utf-8')+b'\n')
    # A project Pages site cannot control the origin-root robots.txt. Sitemap is directly submit-able.
    print('Production metadata synchronized:',len(urls),'indexable pages + reference archive')
if __name__=='__main__':sync()
