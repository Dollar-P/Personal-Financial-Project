'use strict';
const filters=document.querySelector('#research-filters');
if(filters){
  const q=document.querySelector('#research-query'), group=document.querySelector('#research-theme'), status=document.querySelector('#research-status');
  const notes=[...document.querySelectorAll('.research-card')];
  function update(){const term=q.value.trim().toLowerCase();let count=0;
    for(const note of notes){const show=(!term||note.textContent.toLowerCase().includes(term))&&(!group.value||note.dataset.themeGroup===group.value)&&(!status.value||note.dataset.status===status.value);note.hidden=!show;if(show)count++;}
    document.querySelector('#result-count').textContent=`${count} ${count===1?'note':'notes'}`;
    document.querySelector('#no-notes').hidden=count!==0;
  }
  q.addEventListener('input',update);group.addEventListener('change',update);status.addEventListener('change',update);
  document.querySelector('#research-clear').addEventListener('click',()=>{q.value=group.value=status.value='';update();q.focus();});
  filters.hidden=false;update();
}
