
;(() => {'use strict';
const el=document.getElementById('arch-contract-json');if(!el)return;
const contracts=JSON.parse(el.textContent);
const labels={kind:'Dependency classification',role:'Purpose',input:'Inputs / schema',output:'Outputs',logic:'Computational behavior',time:'Point-in-time availability',limits:'Known limitations'};
const items=['kind','role','input','output','logic','time'];
for(const button of document.querySelectorAll('.v22-node-trigger')){
 button.addEventListener('click',()=>{
  const obj=contracts[button.dataset.contractKey],panel=document.getElementById(button.getAttribute('aria-controls'));
  if(!obj||!panel)return;
  for(const sibling of button.closest('.v21-architecture').querySelectorAll('.v22-node-trigger'))sibling.setAttribute('aria-expanded','false');
  button.setAttribute('aria-expanded','true');
  panel.replaceChildren();
  const h=document.createElement('h3');h.textContent='Technical Contract · '+obj.name;panel.append(h);
  const dl=document.createElement('dl');dl.className='meta-grid';
  for(const key of items){const dt=document.createElement('dt'),dd=document.createElement('dd');dt.textContent=labels[key];dd.textContent=obj[key]||'Not established from source';dl.append(dt,dd)}
  panel.append(dl);
  const limit=document.createElement('p');limit.className='contract-limit';limit.textContent='Validity note · '+obj.limits;panel.append(limit);
  const links=document.createElement('p');links.className='small';
  const source=document.createElement('a');source.href='#sources/'+obj.source;source.textContent='Original notebook · '+obj.source;
  const chapter=document.createElement('a');chapter.href='#'+obj.chapter;chapter.textContent='เรียนใน '+obj.chapter.toUpperCase();
  links.append(source,chapter);panel.append(links);
 });
}
})();
