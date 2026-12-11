'use strict';
const $=(q,root=document)=>root.querySelector(q), $$=(q,root=document)=>Array.from(root.querySelectorAll(q));
const pages=$$('.page'), source=JSON.parse($('#source-json').textContent);
const charts=JSON.parse($('#charts-json').textContent);
const state={page:'home',source:'',query:[]};
const readChapters=new Set();
try{for(const k of JSON.parse(localStorage.getItem('tradinguni-v3-read')||'[]'))readChapters.add(k)}catch{}
const known=new Set(pages.map(p=>p.id));
const searchDialog=$('#search-dialog'), imageDialog=$('#image-dialog');
const safe=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const norm=s=>s.toLocaleLowerCase('th').normalize('NFC');
const codeHTML=s=>safe(s).replace(/(#[^\n]*|&quot;[^\n]*?&quot;|'[^\n']*'|\b(?:def|class|return|import|from|for|in|if|else|elif|with|as|None|True|False|raise|try|except|lambda|while|break|continue)\b|\b\d+(?:\.\d+)?\b)/g,x=>'<span class="'+(x[0]==='#'?'cm':(/^[&']/.test(x)?'str':(/^\d/.test(x)?'num':'kw')))+'">'+x+'</span>');
const codeBlock=(s,python=true)=>'<div class="code-wrap"><button class="copy" type="button">คัดลอก</button><pre class="'+(python?'':'output-text')+'"><code>'+ (python?codeHTML(s):safe(s))+'</code></pre></div>';
const figMarkup=id=>{
  const c=charts[id];
  return c?'<figure><button type="button" data-image="'+id+'" aria-label="ขยายภาพ '+safe(c.label)+'"><img loading="lazy" decoding="async" alt="'+safe(c.label)+'" src="'+c.url+'"></button><figcaption>'+safe(c.label)+'</figcaption></figure>':'';
};
function renderSource(key){
  if(state.source===key)return;
  const n=source[key];
  if(!n)return;
  state.source=key;
  const host=$('#source-content');
  host.innerHTML='<div class="source-header"><h2 id="source-notebook">'+safe(n.path)+'</h2><span class="badge">'+n.cells.length+' cells</span><span class="badge">'+n.outputs+' saved outputs</span></div><p class="small muted">ต้นฉบับใน ZIP · '+safe(n.origin)+' · หมายเลข c ในหนังสือนับแบบ 1-based หลังคัดแยก</p><div class="filters"><label for="cell-filter">ค้นใน notebook</label><input id="cell-filter" type="search" placeholder="ชื่อฟังก์ชัน, cell หรือ output"><span id="cell-count" aria-live="polite"></span></div><div class="catalog">'+n.cells.map((c,i)=>'<details class="source-cell entry" id="src-'+key+'-'+(i+1)+'" data-cell="'+i+'"><summary><span>c'+(i+1)+' · '+safe(c.title)+'</span><span class="badge">'+(c.o.length?c.o.length+' output':' '+c.kind)+'</span></summary><div class="inner"></div></details>').join('')+'</div>';
  $('#cell-filter').addEventListener('input',e=>{
    const q=norm(e.target.value.trim());let seen=0;
    $$('.source-cell',host).forEach((d,i)=>{
      const c=n.cells[i];
      d.hidden=q&&!norm('c'+(i+1)+' '+c.s+' '+c.o.map(o=>o.t||'').join(' ')).includes(q);
      seen+=!d.hidden;
    });
    $('#cell-count').textContent=seen+' cells';
  });
}
const loadCharts=new IntersectionObserver(entries=>{
  for(const e of entries){
    if(!e.isIntersecting)continue;
    const c=charts[e.target.dataset.chart];
    if(c)e.target.src=c.url;
    loadCharts.unobserve(e.target);
  }
},{rootMargin:'300px'});
for(const img of $$('img[data-chart]'))loadCharts.observe(img);
function renderDetails(d){
  if(d.dataset.loaded)return;
  const inner=$('.inner',d);
  if(d.matches('.source-cell')){
    const c=source[state.source].cells[Number(d.dataset.cell)];
    const exec=c.exec===null?'∅':c.exec;
    const origin=c.orig===null?'curation metadata / setup':'original cell '+c.orig+' (0-based)';
    inner.innerHTML='<p class="muted">execution count '+exec+' · '+origin+'</p>'+codeBlock(c.s,c.kind==='code')+
      c.o.map((o,i)=>'<div><span class="badge'+(o.kind==='error'?' warn':'')+'">B · saved '+safe(o.kind)+' '+(i+1)+'</span>'+(o.t?codeBlock(o.t,false):'')+(o.chart?'<div class="gallery">'+figMarkup(o.chart)+'</div>':o.image?'<p class="small muted">ภาพเดิมอยู่ใน ZIP · ภาพที่เลือกฝังไว้ในบทและ gallery</p>':'')+'</div>').join('');
  }else if(d.dataset.snippet){
    const [key,num]=d.dataset.snippet.split(':');
    inner.innerHTML=codeBlock(source[key].cells[Number(num)-1].s);
  }else{return}
  d.dataset.loaded='yes';
}
document.addEventListener('toggle',e=>{if(e.target.matches('details[open]'))renderDetails(e.target)},true);
function updateRight(p){
  const nav=$('#right-nav');
  const heads=$$('[data-toc]',p);
  const toLink=s=>'<a href="#'+p.id+'/'+s.id+'">'+safe(s.dataset.toc)+'</a>';
  const lessonHeads=heads.filter(h=>h.id.includes('-lesson-'));
  if(['ch9','ch10','ch11','ch12','ch13'].includes(p.id)){
    nav.innerHTML=heads.map(toLink).join('');
  }else if(lessonHeads.length){
    const prep=heads.filter(h=>/-(question|motivation|intuition)$/.test(h.id));
    const review=heads.filter(h=>!prep.includes(h)&&!lessonHeads.includes(h));
    nav.innerHTML=prep.map(toLink).join('')+'<details class="toc-lessons" open><summary>บทเรียนย่อย ('+lessonHeads.length+')</summary><div class="inner">'+lessonHeads.map(toLink).join('')+'</div></details>'+review.map(toLink).join('');
  }else nav.innerHTML=heads.map(toLink).join('');
  $('#right-links').innerHTML=(p.dataset.related||'').split(',').filter(Boolean).map(k=>{
    const link=$('.left a[href="#'+k+'"]');return link?'<a href="#'+k+'">'+safe(link.textContent.trim())+'</a>':'';
  }).join('');
}
function route(){
  const raw=location.hash.slice(1)||'home';
  if(raw==='main'){$('#main').focus();return}
  let hash;try{hash=decodeURIComponent(raw)}catch{hash='home'}
  const parts=hash.split('/');
  const key=known.has(parts[0])?parts[0]:'home';
  const p=document.getElementById(key);
  const same=state.page===key;
  state.page=key;
  pages.forEach(x=>x.hidden=x!==p);
  $$('.left a').forEach(a=>a.getAttribute('href')==='#'+key?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  if(key==='sources'&&parts[1]&&source[parts[1]])renderSource(parts[1]);
  const target=key==='sources'&&parts[2]?document.getElementById('src-'+parts[1]+'-'+parts[2]):parts[1]?document.getElementById(parts[1]):null;
  if(target?.matches('details')){
    target.hidden=false;
    target.open=true;
    renderDetails(target);
  }
  const savedScroll=history.state?.bookScroll;
  if(Number.isFinite(savedScroll)){
    requestAnimationFrame(()=>window.scrollTo({top:savedScroll,behavior:'instant'}));
  }else if(target){
    requestAnimationFrame(()=>target.scrollIntoView({block:'start'}));
  }else if(!same||parts.length===1){
    window.scrollTo({top:0,behavior:'instant'});
  }
  updateRight(p);
  document.title=p.dataset.title+' · TradingUni';
  $('#left-nav').classList.remove('open');$('#menu').setAttribute('aria-expanded','false');
  requestAnimationFrame(progress);
}
function progress(){
  const max=document.documentElement.scrollHeight-innerHeight;
  $('#progress-bar').style.width=(max>0?Math.min(100,100*scrollY/max):0)+'%';
  $('#backtop').hidden=scrollY<500;
  if(/^ch\d+$/.test(state.page)&&max>0&&scrollY/max>=.87&&!readChapters.has(state.page)){
    readChapters.add(state.page);markRead();
    try{localStorage.setItem('tradinguni-v3-read',JSON.stringify([...readChapters]))}catch{}
  }
}
function markRead(){
  for(const a of $$('.left a'))if(readChapters.has(a.hash.slice(1)))a.dataset.read='true';
}
markRead();
for(const code of $$('code[data-highlight]'))code.innerHTML=codeHTML(code.textContent);
window.addEventListener('scroll',progress,{passive:true});
window.addEventListener('resize',progress);
window.addEventListener('hashchange',route);
document.addEventListener('click',async e=>{
  const img=e.target.closest('[data-image]');
  if(img){const c=charts[img.dataset.image];$('#image-full').src=c.url;$('#image-full').alt=c.label;$('#image-title').textContent=c.label;imageDialog.showModal()}
  const b=e.target.closest('.copy');
  if(b){const t=$('code',b.parentElement).textContent;try{await navigator.clipboard.writeText(t)}catch{const a=document.createElement('textarea');a.value=t;b.parentElement.append(a);a.select();document.execCommand('copy');a.remove()}b.textContent='คัดลอกแล้ว';setTimeout(()=>b.textContent='คัดลอก',1100)}
  const family=e.target.closest('[data-family-filter]');
  if(family){
    const group=$('#feature-columns [data-filter-group]');
    $('input',group).value='';const select=$('select',group);
    select.value=family.dataset.familyFilter;select.dispatchEvent(new Event('change'));
    $('#feature-columns').scrollIntoView({block:'start'});
  }
  const a=e.target.closest('a[href^="#"]');
  if(a&&a.hash===location.hash){e.preventDefault();route()}
  else if(a&&!e.metaKey&&!e.ctrlKey&&!e.shiftKey&&!e.altKey){
    try{history.replaceState({...history.state,bookScroll:scrollY},'')}catch{}
  }
});
const searchIndex=[];
function index(title,href,body){
  searchIndex.push({title,href,body,hay:norm(title+' '+body)});
}
for(const p of pages){
  const parts=$$('[data-toc]',p);
  if(p.id==='sources')continue;
  if(!p.matches('.has-catalog'))index(p.dataset.title,'#'+p.id,$('.subtitle',p)?.textContent||'');
  for(const s of parts)if(!p.matches('.has-catalog')||!s.querySelector('.catalog'))index(p.dataset.title+' · '+s.dataset.toc,'#'+p.id+'/'+s.id,s.textContent.trim());
  for(const d of $$('.entry[data-search]',p))index(d.dataset.search,'#'+p.id+'/'+d.id,d.textContent.trim());
}
for(const [key,n] of Object.entries(source)){
  index(n.path,'#sources/'+key,n.origin);
  n.cells.forEach((c,i)=>index(n.path.split('/').pop()+' · c'+(i+1)+' · '+c.title,'#sources/'+key+'/'+(i+1),c.s+' '+c.o.map(o=>o.t||'').join(' ')));
}
function search(){
  const q=norm($('#search-box').value.trim()),out=$('#search-results');
  if(!q){out.innerHTML='<p class="muted small">ลองค้น signed_quote, Keltner, FDR หรือข้อมูลอนาคต</p>';return}
  const terms=q.split(/\s+/);
  const results=searchIndex.filter(x=>terms.every(y=>x.hay.includes(y))).map(x=>({x,score:(norm(x.title)===q?32:norm(x.title).includes(q)?12:0)+(x.href.startsWith('#sources/')?0:4)+(x.hay.includes(q)?2:0)})).sort((a,b)=>b.score-a.score);
  out.innerHTML='<p class="muted small" aria-live="polite">พบ '+results.length+' รายการ'+(results.length>22?' · แสดง 22 แรก':'')+'</p>'+results.slice(0,22).map(({x})=>{
    const i=norm(x.body).indexOf(terms[0]);const start=Math.max(0,i-45);const preview=x.body.slice(start,start+132).replace(/\s+/g,' ');
    return '<a class="search-result" href="'+x.href+'"><b>'+safe(x.title)+'</b><span>'+safe(preview)+'</span></a>';
  }).join('');
}
function openSearch(){if(!searchDialog.open)searchDialog.showModal();$('#search-box').focus();search()}
$('#search-open').onclick=openSearch;
$('#search-box').oninput=search;
$('#search-results').onclick=e=>{if(e.target.closest('a'))searchDialog.close()};
for(const d of $$('dialog')){d.addEventListener('click',e=>{if(e.target===d)d.close()})}
document.addEventListener('keydown',e=>{if((e.key==='k'&&(e.metaKey||e.ctrlKey))||(e.key==='/'&&!['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName))){e.preventDefault();openSearch()}});
$('#theme').onclick=()=>{
  const root=document.documentElement;
  const dark=root.dataset.theme==='dark';root.dataset.theme=dark?'light':'dark';
  $('#theme').setAttribute('aria-pressed',String(!dark));
  try{localStorage.setItem('tradinguni-theme',root.dataset.theme)}catch{}
};
try{document.documentElement.dataset.theme=localStorage.getItem('tradinguni-theme')||'light'}catch{}
$('#theme').setAttribute('aria-pressed',String(document.documentElement.dataset.theme==='dark'));
$('#menu').onclick=()=>$('#menu').setAttribute('aria-expanded',String($('#left-nav').classList.toggle('open')));
$('#backtop').onclick=()=>window.scrollTo({top:0,behavior:'smooth'});
for(const group of $$('[data-filter-group]')){
  const input=$('input',group), select=$('select',group), entries=$$('.entry',group);
  const facets=$$('select[data-extra-filter]',group);
  const filter=()=>{
    const q=norm(input.value.trim()),category=select.value;
    let shown=0;for(const e of entries){
      const extraBlocked=facets.some(f=>f.value&&e.dataset[f.dataset.extraFilter]!==f.value);
      e.hidden=Boolean((q&&!norm(e.textContent).includes(q))||(category&&e.dataset.category!==category)||extraBlocked);
      shown+=!e.hidden
    }
    $('[data-filter-count]',group).textContent=shown+' / '+entries.length+' รายการ';
  };
  input.oninput=filter;select.onchange=filter;for(const facet of facets)facet.onchange=filter;filter();
}
function imbalance(){
  const a=Number($('#buy-q').value),b=Number($('#sell-q').value);
  $('#imb-out').textContent=a>=0&&b>=0&&a+b>0?'Signed quote '+(a-b).toFixed(2)+' · imbalance '+((a-b)/(a+b)).toFixed(4):'Imbalance = null เมื่อ gross quote เป็นศูนย์';
}
function sequence(){
  const s=$('#signs').value.replace(/\s+/g,'');
  if(!/^[+-]{2,100}$/.test(s)){$('#sign-out').textContent='ป้อน + หรือ − (ใช้เครื่องหมาย -) ตั้งแต่ 2 ถึง 100 events';return}
  const m={},runs=[];let run=1,flips=0;
  for(let i=1;i<s.length;i++){const p=s.slice(i-1,i+1);m[p]=(m[p]||0)+1;if(s[i]===s[i-1])run++;else{runs.push(run);run=1;flips++}}
  runs.push(run);const n=s.length-1;
  const ent=-Object.values(m).reduce((a,b)=>a+(b/n)*Math.log(b/n),0);
  $('#sign-out').textContent='Persistence '+((n-flips)/n).toFixed(3)+' · flips '+flips+' · entropy '+ent.toFixed(3)+' nats · runs ['+runs.join(', ')+']'+(n<20?' · ต่ำกว่า 20 transitions ใน quality gate':'');
}
function timing(){
  const i=Number($('#anchor').value),w=Number($('#window').value);
  $('#anchor-val').textContent=i;$('#window-val').textContent=w;
  const r=$('#timing-out');r.innerHTML='';
  for(const [label,a,b] of [['shift(-1).rolling',i-w+2,i+1],['forward ที่ตั้งใจ',i+1,i+w]]){
    const div=document.createElement('div');div.textContent=label+' · ['+a+', '+b+']';
    const track=document.createElement('div');track.className='calc-timeline';track.style.gridTemplateColumns='repeat(14,minmax(0,1fr))';
    for(let x=0;x<14;x++){const s=document.createElement('span');s.textContent=x;s.className=x>=a&&x<=b?'lit':'';track.append(s)}
    r.append(div,track);
  }
}
for(const id of ['buy-q','sell-q']){const el=document.getElementById(id);if(el)el.oninput=imbalance;}
if($('#signs'))$('#signs').oninput=sequence;
for(const id of ['anchor','window']){const el=document.getElementById(id);if(el)el.oninput=timing;}
if($('#buy-q')&&$('#sell-q'))imbalance();
if($('#signs'))sequence();
if($('#anchor')&&$('#window'))timing();
route();

const fixed=(n,d=4)=>n.toFixed(d);
function explainDemo(kind, values){
  if(values.some(x=>!Number.isFinite(x)))return 'กรอกตัวเลขให้ครบ';
  const [a,b,c,d,e,f]=values;
  const integer=n=>Number.isInteger(n)&&n>=1;
  const positive=(...xs)=>xs.every(x=>x>0);
  const nonneg=(...xs)=>xs.every(x=>x>=0);
  if(kind==='vwap'){
    if(!positive(a,c,e)||!nonneg(b,d,f)||!(b+d+f>0))return 'ราคาต้องเป็นบวกและปริมาณรวมต้องมากกว่าศูนย์';
    return 'Σq = '+fixed(b+d+f,2)+' · Σpq = '+fixed(a*b+c*d+e*f,2)+' · VWAP = '+fixed((a*b+c*d+e*f)/(b+d+f))+' · ค่าเฉลี่ยไม่ถ่วง = '+fixed((a+c+e)/3);
  }
  if(kind==='rank'){
    if(!positive(c,e))return 'standard deviations ต้องเป็นบวก';
    const cdf=z=>{
      const x=Math.abs(z),t=1/(1+0.2316419*x);
      const p=1-Math.exp(-x*x/2)/Math.sqrt(2*Math.PI)*t*(0.319381530+t*(-0.356563782+t*(1.781477937+t*(-1.821255978+t*1.330274429))));
      return z<0?1-p:p;
    };
    const z1=(a-b)/c,z2=(a-d)/e;
    return 'Fast z='+fixed(z1,3)+' → Φ='+fixed(cdf(z1))+' · Slow z='+fixed(z2,3)+' → Φ='+fixed(cdf(z2));
  }
  if(kind==='ema'){
    if(!integer(c)||!integer(e))return 'span และ k ต้องเป็นจำนวนเต็มบวก';
    const alpha=2/(c+1),m=alpha*b+(1-alpha)*a;
    return 'α='+fixed(alpha)+' · EMA='+fixed(m)+' · slope_k='+fixed((m-d)/e)+' หน่วย input/bar';
  }
  if(kind==='confirm'){
    if(![a,b,c].every(integer)||c>a)return 'ใช้จำนวนเต็มบวกและแถวปัจจุบันต้องไม่เกินความยาว run';
    return 'Offline whole-run: '+(a>=b?'B':'A')+' · Prefix-only ณ แถว '+c+': '+(c>=b?'B':'A')+' · B รู้ว่ายืนยันได้เมื่อเห็นครบ '+b+' แถว';
  }
  if(kind==='pca'){
    const t=c*Math.PI/180;
    return 'PC1='+fixed(a*Math.cos(t)+b*Math.sin(t))+' · PC2='+fixed(-a*Math.sin(t)+b*Math.cos(t))+' · squared distance='+fixed(a*a+b*b);
  }
  if(kind==='barrier'){
    if(!positive(a,b,c,d,e,f)||b>=a||c<d||e<f)return 'ตรวจราคาบวก, half-width < close และ high ≥ low ของทั้งสองแท่ง';
    const lo=a-b,hi=a+b;
    for(const [i,h,l] of [[1,c,d],[2,e,f]]){
      if(h>=hi&&l<=lo)return 'กรอบ ['+lo+', '+hi+'] · แท่ง '+i+' แตะสองด้าน → tie (NaN เมื่อเปิด tie_to_nan)';
      if(h>=hi||l<=lo)return 'กรอบ ['+lo+', '+hi+'] · แท่ง '+i+' แตะ'+(h>=hi?'ด้านบน → +1':'ด้านล่าง → −1');
    }
    return 'กรอบ ['+lo+', '+hi+'] · ไม่แตะภายใน 2 แท่ง → 0';
  }
  if(kind==='keltner'){
    if(!positive(a,d,e)||!nonneg(b,c))return 'ราคาและ basis ต้องเป็นบวก ส่วน ATR/multiplier ต้องไม่ติดลบ';
    const lo=a-b*c,hi=a+b*c;
    const top=d<=hi&&e>hi, bottom=d>=lo&&e<lo;
    return 'Lower '+fixed(lo,2)+' · Upper '+fixed(hi,2)+' · '+(top?'Upper cross ↑: breakout long / MR short':bottom?'Lower cross ↓: breakout short / MR long':'ไม่มี entry cross ตามสองเงื่อนไข');
  }
  if(kind==='pnl'){
    if(!positive(a,b,c)||!nonneg(d,e)||e>=10000||![1,-1].includes(f))return 'กรอกราคากับ quantity บวก, ต้นทุนไม่ติดลบ, slip < 10,000 bps และ side ±1';
    const entry=a*(1+f*e/1e4),exit=b*(1-f*e/1e4);
    const gross=f*c*(exit-entry),fees=d*c*(entry+exit)/1e4;
    return 'Fill '+fixed(entry)+' → '+fixed(exit)+' · Gross '+fixed(gross)+' · Fees '+fixed(fees)+' · Net '+fixed(gross-fees);
  }
  if(kind==='walk'){
    const useA=a>=b;
    return 'Train เลือก '+(useA?'A':'B')+' · Selected OOS '+fixed(useA?c:d,2)+' · Test hindsight จะเลือก '+(c>=d?'A':'B');
  }
  return '';
}
for(const lab of document.querySelectorAll('[data-demo]')){
  const inputs=[...lab.querySelectorAll('input')],out=lab.querySelector('output');
  const render=()=>out.textContent=explainDemo(lab.dataset.demo,inputs.map(el=>el.valueAsNumber));
  lab.addEventListener('input',render);render();
}
