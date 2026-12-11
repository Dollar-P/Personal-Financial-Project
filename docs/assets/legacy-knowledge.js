'use strict';
// Exact legacy routes only. Unrecognized routes open the general explorer.
(()=>{
 const a=document.getElementById('legacy-knowledge-link');if(!a)return;
 function update(){
  let h;try{h=decodeURIComponent(location.hash.slice(1))}catch{h=''}
  let id='';let m;
  if((m=h.match(/^features\/(f-\d+)$/)))id='feature:'+m[1];
  else if((m=h.match(/^evidence\/(e-\d+|case-\d+)$/)))id=(m[1].startsWith('e-')?'evidence:':'case:')+m[1];
  else if((m=h.match(/^sources\/([\w-]+)(?:\/(\d+))?$/)))id=m[2]?'cell:'+m[1]+':'+m[2]:'notebook:'+m[1];
  else if((m=h.match(/^ch(1[0-3]|[1-9])(?:\/.*)?$/)))id='chapter:'+m[1].padStart(2,'0');
  a.href='knowledge.html'+(id?'#'+encodeURIComponent(id):'');a.textContent=id?'Related knowledge ↗':'Knowledge Explorer ↗';
 }
 update();window.addEventListener('hashchange',update);window.addEventListener('popstate',update);
})();
