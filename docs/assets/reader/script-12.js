
(function(){
 function init(){
  const root=document.getElementById('ch9');if(!root||root.dataset.ch9Init)return;root.dataset.ch9Init='true';
  const $=(sel,el=root)=>el.querySelector(sel);
  function lab(id,fn){const p=$('#'+id);if(!p)return;const inputs=p.querySelectorAll('input,select');inputs.forEach(x=>x.addEventListener('input',()=>fn(p)));fn(p)}
  function get(p,name){return $('[data-input="'+name+'"]',p).value}
  function set(p,name,value){const el=$('[data-out="'+name+'"]',p)||$('[data-k="'+name+'"]',p);if(el)el.textContent=value}
  lab('ch9-hysteresis-lab',p=>{const atr=Number(get(p,'atr')),prev=get(p,'previous');let now=prev,reason='อยู่ใน hysteresis band จึงคงสถานะเดิม';if(prev==='low_vol'&&atr>3.5){now='high_vol';reason='ข้าม Q70 = 3.5% จึงเปลี่ยนเป็น high_vol'}else if(prev==='high_vol'&&atr<2.5){now='low_vol';reason='ต่ำกว่า Q55 = 2.5% จึงเปลี่ยนเป็น low_vol'}set(p,'atr',atr.toFixed(1)+'%');set(p,'state',now);set(p,'reason',reason)});
  lab('ch9-timing-lab',p=>{const h=Number(get(p,'hour')),tf=Number(get(p,'tf'));set(p,'hour',String(h).padStart(2,'0')+':00');const known=h>=tf;set(p,'availability',known?'ทราบแล้ว · Source bar [00:00,'+String(tf).padStart(2,'0')+':00) ปิดแล้ว':'ยังใช้ไม่ได้ · ต้องรอจนถึง '+String(tf).padStart(2,'0')+':00 เมื่อ source bar ปิด')});
  lab('ch9-keltner-lab',p=>{const close=Number(get(p,'close')),policy=get(p,'exit');set(p,'close',close);const le=close<90,se=close>110,el=policy==='mid'?close>=100:close>=90,es=policy==='mid'?close<=100:close<=110;let name=le?'Long entry condition':se?'Short entry condition':'No new entry';set(p,'signals',name);set(p,'explanation','Long exit condition: '+(el?'true':'false')+' · Short exit condition: '+(es?'true':'false')+' · Actual action also depends on current position')});
  lab('ch9-gate-lab',p=>{const allowed=get(p,'momentum')==='minus'&&get(p,'vol')==='high_vol'&&get(p,'color')==='green',desire=Number(get(p,'desire'));set(p,'allowed',allowed?'GATE ACTIVE':'GATE INACTIVE');set(p,'position','Effective target = '+(allowed?desire:0)+'; original strategy desire = '+desire+' (illustrative, prior to bar timing)')});
  lab('ch9-cost-lab',p=>{const v=Number(get(p,'turnover')),g=Number(get(p,'gross')),f=Number(get(p,'fee')),s=Number(get(p,'slip'));set(p,'turnover',v.toFixed(1));set(p,'gross',g);set(p,'fee',f.toFixed(1));set(p,'slip',s.toFixed(1));set(p,'net',(g-v*(f+s)).toFixed(1)+' bps');set(p,'details','Cost = '+v.toFixed(1)+' × ('+f.toFixed(1)+' + '+s.toFixed(1)+') = '+(v*(f+s)).toFixed(1)+' bps');});
 }
 if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded',init)}else{init()}
})();
