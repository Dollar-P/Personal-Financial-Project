"""Generate V4.3.1 standalone chapters from the intact V3 reader (pip install beautifulsoup4)."""
from pathlib import Path
from html import escape
import json
import re
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
SOURCE=(DOCS/'textbook.html').read_text(encoding='utf-8')
soup=BeautifulSoup(SOURCE,'html.parser')
chapters=[soup.find('article',id=f'ch{i}') for i in range(1,14)]
titles=[p['data-title'] for p in chapters]
E=lambda x:escape(str(x),quote=True)

def route(key, section=''):
    if re.fullmatch(r'ch(?:[1-9]|1[0-3])',key):
        return f'chapter-{int(key[2:]):02}.html'+('#'+section if section else '')
    return 'textbook.html#'+key+('/'+section if section else '')

def transform_links(text, current=None, prefix=''):
    def replace(m):
        value=m.group(1); key,_,rest=value.partition('/')
        if key==current:return 'href="'+('#'+rest if rest else '#'+key)+'"'
        return 'href="'+prefix+route(key,rest)+'"'
    return re.sub(r'href="#(ch(?:[1-9]|1[0-3])(?:/[^" ]+)?|(?:home|journey|portfolio|features|models|workflow|evidence|math|audit|sources)(?:/[^" ]+)?)"',replace,text)

def href_ch(n):return f'chapter-{n:02}.html'

parts=[(1,4,'I · Market facts & hypotheses'),(5,7,'II · Market microstructure & context'),(8,12,'III · Prediction & trading systems'),(13,13,'IV · Synthesis')]
index=[]; manifest=[]
for n,p in enumerate(chapters,1):
    key=f'ch{n}'; title=titles[n-1]
    # Extract the original bytes of each article, changing only routing and hidden state.
    raw=re.search(r'<article\b[^>]*\bid="'+key+r'"[^>]*>.*?</article>',SOURCE,re.S).group()
    raw=raw.replace(' hidden=""','',1)
    raw=transform_links(raw,key)
    heads=p.select('[data-toc][id]')
    links=''.join(f'<a href="#{E(h["id"])}">{E(h.get("data-toc") or h["id"])}</a>' for h in heads)
    index.append({'chapter':n,'title':title,'label':title,'href':href_ch(n),'text':p.select_one('.tu-lead').get_text(' ',strip=True) if p.select_one('.tu-lead') else ''})
    for h in heads:index.append({'chapter':n,'title':title,'label':h['data-toc'],'href':href_ch(n)+'#'+h['id'],'text':h.get_text(' ',strip=True)})
    manifest.append({'chapter':n,'title':title,'href':href_ch(n),'sections':len(heads),'figures':len(p.select('img'))})
    sidebar=''.join(f'<span class="nav-label">{E(label)}</span>'+''.join(f'<a data-chapter="{j}" href="{href_ch(j)}"'+(' aria-current="page"' if j==n else '')+f'><span class="nav-no">{j:02}</span>{E(titles[j-1])}<span class="read-mark" aria-hidden="true"></span></a>' for j in range(a,b+1)) for a,b,label in parts)
    related=''.join(f'<a href="{route(k)}">{E(soup.find("article",id=k)["data-title"])}</a>' for k in p.get('data-related','').split(',') if k and soup.find('article',id=k))
    prev=f'<a href="{href_ch(n-1)}"><small>← PREVIOUS</small>{E(titles[n-2])}</a>' if n>1 else '<a href="reading.html"><small>← TEXTBOOK</small>Table of contents</a>'
    nxt=f'<a href="{href_ch(n+1)}"><small>NEXT →</small>{E(titles[n])}</a>' if n<13 else '<a href="research.html"><small>NEXT →</small>Explore research</a>'
    lab=f'<script src="assets/reader/script-{n+3:02}.js"></script>' if n>1 else ''
    html=f'''<!doctype html><html lang="th"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="description" content="TradingUni textbook, Chapter {n}: {E(title)}"><title>{n:02} · {E(title)} · TradingUni</title><link rel="stylesheet" href="assets/reader/style-01.css"><link rel="stylesheet" href="assets/reader/style-02.css"><link rel="stylesheet" href="assets/reader/style-{n+2:02}.css"><link rel="stylesheet" href="assets/reader/style-17.css"><link rel="stylesheet" href="assets/chapter.css"><link rel="stylesheet" href="assets/reader-visual.css"><script src="assets/chapter-theme.js"></script></head><body class="book-page reader-redesign" data-chapter="{n}"><a class="skip" href="#main">Skip to chapter</a><header class="book-header notranslate"><button class="control reader-menu" id="menu" aria-controls="left-nav" aria-expanded="false" aria-label="Toggle chapter navigation">☰</button><a class="brand" href="index.html"><span class="book-mark">T↗</span>TradingUni</a><a class="book-label" href="reading.html">TEXTBOOK</a><span class="header-spacer"></span><button id="search-open" class="control" type="button" aria-label="Search textbook">Search <kbd>Ctrl K</kbd></button><button id="outline-open" class="control" type="button" title="Chapter outline">Outline</button><button id="reader-settings-open" class="control" type="button" aria-label="Reading preferences" title="Reading preferences">Aa</button><button id="focus-mode" class="control" type="button" aria-pressed="false" title="Focus mode">Focus</button><button class="control" id="theme" aria-label="Toggle color theme" aria-pressed="false">◐</button><div class="language-switch notranslate" role="group" aria-label="Language"><button class="control language-option" data-lang="th" aria-pressed="true">TH</button><button class="control language-option" data-lang="en" aria-pressed="false">EN</button></div><div class="progress" aria-hidden="true"><span id="progress-bar"></span></div></header><div id="language-message" class="language-message notranslate" hidden role="status"></div><div id="google_translate_element" class="notranslate"></div><div class="shell"><nav class="left notranslate" id="left-nav" aria-label="Chapters"><a class="book-back" href="reading.html">← All chapters</a><div class="book-count" id="book-count">13 chapters</div>{sidebar}<span class="nav-label">Reference</span><a href="archive.html">Research archive</a><a href="textbook.html#sources">Source browser</a><a href="textbook.html#home">Complete legacy reader</a></nav><main id="main" tabindex="-1"><div class="chapter-meta notranslate"><a href="reading.html">Textbook</a><span>/</span><span>Chapter {n:02} of 13</span><span class="chapter-meta-divider">·</span><span>{len(heads)} sections</span><button id="mark-read" class="control" type="button" aria-pressed="false">Mark as read</button></div>{raw}<nav class="chapter-neighbors notranslate" aria-label="Adjacent chapters">{prev}{nxt}</nav><p class="chapter-foot notranslate">TradingUni / Research Textbook · Original research content · <a href="textbook.html#ch{n}">Legacy reader</a></p></main><aside class="right notranslate" aria-label="On this page"><span class="nav-label">On this page</span><nav id="right-nav">{links}</nav>{('<a class="extra-outline" href="#ch2-feature-map">Feature map</a>' if n==2 else '')}<span class="nav-label">Related reading</span><nav>{related}</nav></aside></div><button class="control backtop" id="backtop" hidden aria-label="Back to top">↑</button><dialog id="chapter-search" class="notranslate"><div class="dialog-head"><label for="chapter-query">Search the textbook</label><form method="dialog"><button class="control" aria-label="Close search">×</button></form></div><input id="chapter-query" type="search" placeholder="Keyword, formula, topic…" autocomplete="off"><div id="chapter-results" aria-live="polite"></div><p><a href="textbook.html#sources">Search source code in the full reader ↗</a></p></dialog><dialog id="outline-dialog" class="reader-dialog mobile-toc notranslate"><div class="dialog-head"><h2>Chapter outline</h2><form method="dialog"><button class="control" aria-label="Close outline">×</button></form></div><nav>{links}{('<a href="#ch2-feature-map">Feature map</a>' if n==2 else '')}</nav></dialog><dialog id="reader-settings" class="reader-dialog notranslate"><div class="dialog-head"><h2>Reading preferences</h2><form method="dialog"><button class="control" aria-label="Close preferences">×</button></form></div><fieldset><legend>Text size</legend><div class="reader-options"><button class="control" data-size="small" aria-pressed="false">Small</button><button class="control" data-size="normal" aria-pressed="true">Default</button><button class="control" data-size="large" aria-pressed="false">Large</button></div></fieldset><fieldset><legend>Page width</legend><div class="reader-options"><button class="control" data-width="standard" aria-pressed="true">Standard</button><button class="control" data-width="wide" aria-pressed="false">Wide</button></div></fieldset><p>Preferences are saved in this browser.</p><button class="control" id="reset-reader">Reset preferences</button></dialog><dialog id="reader-figure" class="reader-dialog figure-dialog notranslate"><div class="dialog-head"><h2>Figure viewer</h2><form method="dialog"><button class="control" aria-label="Close figure">×</button></form></div><div class="figure-scroll"><img id="reader-figure-image" alt="" hidden></div><p id="reader-figure-caption"></p><div class="reader-options"><button class="control" id="figure-scale" aria-pressed="false">Actual size</button><a class="control" id="figure-original" target="_blank" rel="noopener">Open original ↗</a></div></dialog><script src="assets/chapter.js"></script>{lab}<script src="assets/chapter-language.js"></script></body></html>'''
    (DOCS/href_ch(n)).write_text(html,encoding='utf-8')
(DOCS/'assets/chapter-index.json').write_text(json.dumps(index,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
(DOCS/'assets/chapter-manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
# Standalone book landing page, retaining the V4 global header/footer.
reading=(DOCS/'reading.html').read_text(encoding='utf-8')
start=reading.index('<main ');end=reading.index('</main>')+7
rows=''.join(f'<section class="section chapter-group"><p class="eyebrow">PART {E(label.split(" · ")[0])}</p><h2>{E(label.split(" · ")[1])}</h2><div class="chapter-list">'+''.join(f'<a data-chapter="{j}" data-title="{E(titles[j-1])}" href="{href_ch(j)}"><span class="index">{j:02}</span><strong>{E(titles[j-1])}<small>{manifest[j-1]["sections"]} sections · {manifest[j-1]["figures"]} figures</small></strong><span class="read-mark">→</span></a>' for j in range(a,b+1))+'</div></section>' for a,b,label in parts)
main=f'''<main id="main" class="wrap"><div class="intro"><p class="eyebrow">02 / TEXTBOOK · V4.3.1</p><h1>A research textbook on market behavior.</h1><p class="lead">Thirteen chapters from trade events to research integrity. Original Thai lessons, mathematical examples, interactive labs and links to the evidence.</p></div><section class="book-overview"><div><p class="eyebrow">YOUR READING JOURNEY</p><h2 id="reading-count">0 of 13 chapters marked as read</h2><progress id="reading-progress" value="0" max="13"></progress></div><a id="resume-reading" class="button primary" href="chapter-01.html">Start reading →</a></section><div class="book-filter"><label for="book-filter">Find a chapter</label><input type="search" id="book-filter" placeholder="Search chapter titles…"><span id="book-filter-count" aria-live="polite">13 chapters</span></div>{rows}<div class="notice"><a class="text-link" href="textbook.html#home">Complete legacy reader ↗</a><span>Source code search, feature encyclopedia and all original V3 routes remain available.</span></div></main>'''
reading=reading[:start]+main+reading[end:]
if 'assets/book-index.css' not in reading:reading=reading.replace('</head>','<link rel="stylesheet" href="assets/book-index.css"><script src="assets/book-index.js" defer></script></head>')
(DOCS/'reading.html').write_text(reading,encoding='utf-8')
# Prefer new chapter routes from the V4 pages; leave the legacy archive untouched.
for path in DOCS.glob('*.html'):
    if path.name=='textbook.html':continue
    text=path.read_text(encoding='utf-8')
    text=re.sub(r'textbook\.html#(ch(?:[1-9]|1[0-3]))(?:/([\w-]+))?(?=["\s<])',lambda m:route(m[1],m[2] or ''),text) if not path.name.startswith('chapter-') else text
    path.write_text(text,encoding='utf-8')
print(f'Generated {len(chapters)} chapters, {len(index)} searchable entries.')

# Keep all navigation and contextual record links consistent after regeneration.
if (DOCS/"assets/knowledge-data.js").exists():
    from sync_knowledge_navigation import sync
    sync()
