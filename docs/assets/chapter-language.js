(()=>{'use strict';
const root=document.documentElement;
const status=document.getElementById('language-message');
const buttons=[...document.querySelectorAll('.language-option')];
const translated=[...document.querySelectorAll('.v22n-translatable[data-en]')];
const originals=new Map(translated.map(el=>[el,el.textContent]));
const linkOriginals=new Map([...document.querySelectorAll('#right-nav a,.mobile-toc nav a')].map(el=>[el,el.textContent]));
const tocOriginals=new Map([...document.querySelectorAll('section[data-toc]')].map(el=>[el,el.dataset.toc]));
const localizeSectionNames={
'คำถามวิจัย':'Research Question','เหตุผลที่ศึกษา':'Motivation','ตัวอย่างและ intuition':'Intuition and Example',
'คณิตศาสตร์':'Mathematical Foundations','อ่าน implementation':'Implementation','การไหลของข้อมูล':'Data Flow',
'วิธีทดลอง':'Experimental Design','ผลที่บันทึกไว้':'Historical Results','ข้อจำกัด':'Limitations',
'การตัดสินใจและงานต่อ':'Research Decisions and Next Steps', 'ประเด็นสำคัญ':'Key Takeaways',
'ลองทดสอบความเข้าใจ':'Check Your Understanding','Notebook และ provenance':'Notebooks and Provenance',
'คำถามหลักและขอบเขตคำตอบ':'The Central Question and Evidence Boundaries',
'Research Question → Evidence Matrix':'Research Question → Evidence Matrix',
'สิ่งที่สร้างจริงและสถานะของมัน':'What Was Actually Built?',
'ผลลบ ความขัดแย้ง และการทดลองที่ยังสรุปไม่ได้':'Negative and Inconclusive Findings',
'ข้อเรียนรู้ด้าน Quant Research':'Lessons in Quantitative Research',
'หลักฐานและ Reproducibility ที่มีอยู่':'Research Integrity and Reproducibility',
'แผนการวิจัยถัดไปพร้อมเกณฑ์ตรวจสอบ':'Future Research Roadmap',
'บทสรุป: จาก Trade Events ถึง Evidence':'Final Synthesis'};
let translateReady=false, pending=false;
let statusTimer=null;const notify=(message)=>{status.hidden=false;status.textContent=message;if(statusTimer)clearTimeout(statusTimer);statusTimer=setTimeout(()=>status.hidden=true,12000);};
const pressed=(lang)=>{buttons.forEach(el=>el.setAttribute('aria-pressed',el.dataset.lang===lang?'true':'false'));};
function localizeEnglish(){
 for(const el of translated){el.textContent=el.dataset.en;}
 for(const [el,original] of tocOriginals){el.dataset.toc=el.dataset.tocEn||localizeSectionNames[original]||original;}
 for(const link of document.querySelectorAll('#right-nav a,.mobile-toc nav a')){const p=link.hash.slice(1);if(!p)continue;const section=document.getElementById(p);if(section?.dataset?.toc)link.textContent=section.dataset.toc;}
 const search=document.getElementById('search-open');if(search&&search.firstChild?.nodeType===3)search.firstChild.nodeValue='Search ';
 const menu=document.getElementById('menu');if(menu)menu.setAttribute('aria-label','Chapter menu');
 const theme=document.getElementById('theme');if(theme)theme.setAttribute('aria-label','Toggle color theme');
 root.lang='en';root.dataset.language='en';pressed('en');
}
function translationSelect(){return document.querySelector('#google_translate_element select.goog-te-combo,select.goog-te-combo')}
function startTranslate(){
 const select=translationSelect();
 if(!select)return false;
 // Google Translate's control uses a change event. It is not part of core offline functionality.
 select.value='en';select.dispatchEvent(new Event('change',{bubbles:true}));
 translateReady=true;notify('English selected · Automatic translation is active. Source code and archived outputs remain in their original language.');return true;
}
function loadTranslate(){
 if(translateReady||pending){if(!translateReady)notify('Loading the English translation service…');return}
 pending=true;notify('English reader is enabled. Loading automatic translation of the remaining technical explanations (internet required)…');
 window.googleTranslateElementInit=function(){
  try{new window.google.translate.TranslateElement({pageLanguage:'th',includedLanguages:'en',autoDisplay:false,multilanguagePage:false},'google_translate_element');
   let tries=0;const t=setInterval(()=>{tries++;if(startTranslate()||tries>30){clearInterval(t);if(tries>30)notify('English reader is available for key sections; the full machine translation did not start. You can use your browser’s Translate to English feature for the remaining Thai technical notes.');}},300);
  }catch(e){notify('English reader is available for key sections; automatic translation is unavailable. Use your browser’s Translate to English feature for the remaining Thai text.');}
 };
 const script=document.createElement('script');script.src='https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';script.async=true;script.onerror=()=>notify('English reader is available for key sections; full automatic translation requires an internet connection. Use browser translation for the remaining Thai text.');document.head.append(script);
}
function setLanguage(lang){
 if(lang==='en'){
  localizeEnglish();
  try{localStorage.setItem('tradinguni-reader-language','en')}catch{}
  loadTranslate();
 }else{
  try{localStorage.setItem('tradinguni-reader-language','th')}catch{}
  // Machine translation mutates many DOM nodes. Reload the original file in place,
  // retaining the hash route and existing theme setting, to guarantee exact fidelity.
  for(const el of translated){el.textContent=originals.get(el)}
  for(const [el,t] of tocOriginals){el.dataset.toc=t}
  for(const [el,t] of linkOriginals){el.textContent=t}
  root.lang='th';root.dataset.language='th';pressed('th');status.hidden=true;
  try{document.cookie='googtrans=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/';}catch{}
  if(translateReady||pending){window.location.reload()}
 }
}
buttons.forEach(button=>button.addEventListener('click',()=>setLanguage(button.dataset.lang)));
root.dataset.language='th';
let preference='th';try{preference=localStorage.getItem('tradinguni-reader-language')||'th'}catch{}
if(preference==='en')setLanguage('en');
})();