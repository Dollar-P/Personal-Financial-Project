'use strict';
// Keep pre-V4 bookmarks working: reader routes used to live at the site root.
if(document.body.dataset.page==='index.html' && /^#(?:home|ch(?:[1-9]|1[0-3])|journey|portfolio|features|models|workflow|evidence|math|audit|sources)(?:[/?]|$)/.test(location.hash)) location.replace('textbook.html'+location.hash);
const root=document.documentElement, theme=document.querySelector('#theme');
try{root.dataset.theme=localStorage.getItem('tradinguni-theme')||'light'}catch{root.dataset.theme='light'}
function syncTheme(){theme.setAttribute('aria-pressed',String(root.dataset.theme==='dark'))}
syncTheme();theme.addEventListener('click',()=>{root.dataset.theme=root.dataset.theme==='dark'?'light':'dark';try{localStorage.setItem('tradinguni-theme',root.dataset.theme)}catch{}syncTheme()});
const menu=document.querySelector('.menu'),nav=document.querySelector('#nav');menu.addEventListener('click',()=>menu.setAttribute('aria-expanded',String(nav.classList.toggle('open'))));
function closeMenu(){nav.classList.remove('open');menu.setAttribute('aria-expanded','false')}
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&nav.classList.contains('open')){closeMenu();menu.focus()}});
nav.addEventListener('click',e=>{if(e.target.closest('a'))closeMenu()});
const plot=document.querySelector('#plot');
if(plot){const path=[0,.3,-.2,.5,.2,.8,1.1,.6,.9,1.5,1.3,.8,.3,-.4,-.1,-.8,-1.2,-.7,-1.5,-1.1,-.4,.1,.6,1.2,.8,1.9,2.3,2.1,2.8,3.2,2.9,3.4,2.8,2.3,1.8,2.5,3.1,3.6,3.3,3.8,3.2], get=id=>document.getElementById(id), x=i=>48+i*13, y=v=>140-v*28;
function render(){const u=+get('upper').value,l=+get('lower').value,h=+get('horizon').value,hit=path.findIndex((v,i)=>i<=h&&(v>=u||v<=-l)),end=hit<0?h:hit;
get('upper-value').textContent=`+${u.toFixed(1)}%`;get('lower-value').textContent=`−${l.toFixed(1)}%`;get('horizon-value').textContent=`${h} steps`;get('result').textContent=hit<0?'Timeout':path[hit]>=u?'Upper barrier hit':'Lower barrier hit';get('label').textContent=`Label ${hit<0?'0':path[hit]>=u?'+1':'−1'} · step ${end}`;
const line=(x1,y1,x2,y2,stroke,dash='')=>`<line x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke="${stroke}" ${dash?'stroke-dasharray="'+dash+'"':''}/>`;
const text=(x,y,t)=>`<text x="${x}" y="${y}" fill="var(--muted)" font-size="11" text-anchor="middle">${t}</text>`;
const pts=p=>p.map((v,i)=>`${x(i)},${y(v)}`).join(' ');
plot.innerHTML=`<rect x="${x(0)}" y="${y(u)}" width="${x(h)-x(0)}" height="${y(-l)-y(u)}" fill="var(--soft)"/>`+[-4,-2,0,2,4].map(v=>line(x(0),y(v),x(40),y(v),'var(--line)')+text(25,y(v)+4,`${v}%`)).join('')+[0,10,20,30,40].map(i=>text(x(i),277,i)).join('')+line(x(0),y(u),x(40),y(u),'#35956a','5 4')+line(x(0),y(-l),x(40),y(-l),'#c05d55','5 4')+line(x(h),18,x(h),255,'#b49354','5 4')+`<polyline points="${pts(path)}" fill="none" stroke="var(--muted)" opacity=".35" stroke-width="2"/><polyline points="${pts(path.slice(0,end+1))}" fill="none" stroke="var(--accent)" stroke-width="3" stroke-linejoin="round"/><circle cx="${x(end)}" cy="${y(path[end])}" r="5" fill="var(--accent)"/>`+text(310,296,'Time step');}
['upper','lower','horizon'].forEach(id=>get(id).addEventListener('input',render));get('reset').addEventListener('click',()=>{get('upper').value=2.5;get('lower').value=2;get('horizon').value=30;render()});render();}
