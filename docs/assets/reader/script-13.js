
(function(){
  function init(){
    const root=document.getElementById('ch10');if(!root||root.dataset.ch10Init)return;
    root.dataset.ch10Init='true';
    const $=(q,el=root)=>el.querySelector(q);
    const get=(p,name)=>{const el=$('[data-input="'+name+'"]',p);return el?el.value:''};
    const set=(p,name,value)=>{const el=$('[data-out="'+name+'"]',p)||$('[data-k="'+name+'"]',p);if(el)el.textContent=String(value)};
    function lab(id,update){const p=$('#'+id);if(!p)return; p.querySelectorAll('input,select').forEach(x=>{x.addEventListener('input',()=>update(p));x.addEventListener('change',()=>update(p));});update(p)}
    lab('ch10-quality-lab',p=>{const expected=Number(get(p,'expected')),obsInput=$('[data-input=\"observed\"]',p);obsInput.max=expected; if(Number(obsInput.value)>expected)obsInput.value=expected;const observed=Number(obsInput.value),missing=expected-observed;set(p,'expected',expected);set(p,'observed',observed);set(p,'missing',(100*missing/expected).toFixed(1)+'%');set(p,'quality-detail',missing+' missing of '+expected+' expected; '+observed+' observed minute slots. (Concept demo; no reindex/fill.)');});
    lab('ch10-coverage-lab',p=>{const tf=Number(get(p,'tf')),countInput=$('[data-input=\"count\"]',p);countInput.max=tf;if(Number(countInput.value)>tf)countInput.value=tf;const mins=Number(countInput.value),mincov=Number(get(p,'min')),r=mins/tf;set(p,'count',mins);set(p,'min',mincov.toFixed(2));set(p,'coverage',(100*r).toFixed(1)+'%');const present=mins>0,pass=present&&r>=mincov;set(p,'coverage-detail','is_complete = '+(mins===tf)+' · bar present = '+present+' · passes min_coverage_ratio = '+pass+' · missing minutes = '+(tf-mins));});
    lab('ch10-color-lab',p=>{const v=Number(get(p,'hlc'));let color,rule;if(v>100&&v>103){color='lime';rule='HLC3 > MI and HLC3 > HI'}else if(v>100){color='green';rule='HLC3 > MI and HLC3 ≤ HI'}else if(v<97){color='red';rule='HLC3 ≤ MI and HLC3 < LO'}else{color='orange';rule='HLC3 ≤ MI and HLC3 ≥ LO'}set(p,'hlc',v.toFixed(1));set(p,'color',color);set(p,'color-rule',rule);});
    lab('ch10-imom-lab',p=>{const sb=Number(get(p,'sb')),scale=get(p,'scale'),eps=Number(get(p,'eps'));const score=scale==='absolute'?sb:scale==='atr'?sb/4:sb/100;const label=score>eps?'plus':score<(-eps)?'minus':'flat';set(p,'sb',sb.toFixed(1));set(p,'eps',eps.toFixed(1));set(p,'imom-label',label);set(p,'imom-detail','score = '+score.toFixed(4)+' · ε=±'+eps.toFixed(1)+' · scale='+scale+' (ATR=4; Close=100 in this demo)');});
    lab('ch10-persistence-lab',p=>{
      const seq=get(p,'sequence').split(','),minLen=Number(get(p,'minlen')),confirm=get(p,'initial')==='yes';set(p,'minlen',minLen);
      let current=null,candidate=null,count=0,age=0,changes=0;const body=$('[data-out="persist-body"]',p);body.replaceChildren();
      seq.forEach((v,i)=>{let changed=false;if(current===null){if(!confirm){current=v;age=1;changed=true;candidate=null;count=0}else{if(candidate===v)count++;else{candidate=v;count=1}if(count>=minLen){current=v;age=1;changed=true;candidate=null;count=0}}}
        else if(current===v){candidate=null;count=0;age++}else{if(candidate===v)count++;else{candidate=v;count=1}if(count>=minLen){current=v;age=1;changed=true;candidate=null;count=0}else age++}
        if(changed)changes++;
        const tr=document.createElement('tr');[i+1,v,candidate===null?'—':candidate+' ('+count+'/'+minLen+')',current===null?'—':current,current===null?'—':age,changed?'YES':'—'].forEach(v=>{const td=document.createElement('td');td.textContent=String(v);tr.appendChild(td)});body.appendChild(tr);
      });set(p,'persist-summary','Final state: '+(current||'not confirmed')+' · transitions/first confirmations: '+changes+' · min_len='+minLen);
    });
    lab('ch10-alignment-lab',p=>{const hour=Number(get(p,'hour')),next=get(p,'next')==='yes',exact=get(p,'exact')==='yes',valid4=exact?hour>=4:hour>4,valid8=next&&(exact?hour>=8:hour>8);let source=null,state=null;if(valid8){source=8;state='B'}else if(valid4){source=4;state='A'}const stale=source!==null&&(hour>=source+4);const ready=source!==null&&!stale;set(p,'hour',String(hour).padStart(2,'0')+':00');set(p,'aligned',ready?state:'NA / unavailable');set(p,'align-detail','source available = '+(source===null?'none':String(source).padStart(2,'0')+':00')+' · aligned_valid='+ready+' · stale='+stale+' · exact='+exact+(source===null?' (no as-of source)':''));});
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
