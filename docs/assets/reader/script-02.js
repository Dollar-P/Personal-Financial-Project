
;(()=>{'use strict';
const get=(id)=>document.getElementById(id);
const num=(id)=>Number(get(id)?.value);
const fmt=(x,n=2)=>Number.isFinite(x)?x.toLocaleString('en-US',{minimumFractionDigits:n,maximumFractionDigits:n}):'n/a';
function renderAlignment(){const hour=num('al-hour'), minute=num('al-minute'),lower=num('al-exec'),htf=num('al-htf'),missing=get('al-missing').checked;
 const time=hour*60+minute,interval=htf*60,close=Math.floor(time/interval)*interval,last=missing?close-interval:close,age=time-last,present=last>=0&&age<interval,lowerReady=(minute%lower)===0;
 const pad=(v)=>String(v).padStart(2,'0'); const label=(t)=>pad(Math.floor(t/60))+':'+pad(t%60);
 get('al-hour-label').textContent=pad(hour)+':'+pad(minute);
 get('al-result').textContent='Execution '+lower+'m | Regime '+htf+'h | Decision '+label(time)+' UTC | Last received HTF close: '+(last<0?'none':label(last))+' | '+(!lowerReady?'Decision time not on selected execution bar-close grid':(present?'Eligible confirmed state from '+label(last):'No valid state: missing or expired'))+'. This is illustrative: all reported completed HTF updates are assumed confirmed.';
}
function renderPnL(){const ep=num('pnl-entry'),xp=num('pnl-exit'),N=num('pnl-notional'),fee=num('pnl-fee')/10000,slip=num('pnl-slip')/10000;
 const out=get('pnl-result');if(!(ep>0&&xp>0&&N>=0&&fee>=0&&slip>=0)){out.textContent='ต้องใส่ราคาบวกและค่า cost ไม่ติดลบ';return}
 const buy=ep*(1+slip),sell=xp*(1-slip),q=N/buy,entryFee=q*buy*fee,exitFee=q*sell*fee,gross=q*(sell-buy),net=gross-entryFee-exitFee;
 out.textContent='Entry fill '+fmt(buy,4)+' | Exit fill '+fmt(sell,4)+' | Quantity '+fmt(q,5)+'\nGross PnL after slippage '+fmt(gross)+' | Fees '+fmt(entryFee+exitFee)+' | Net PnL '+fmt(net)+'\nSlippage is inside fill prices and is not subtracted again.';
}
function renderWf(){const a=num('wf-a'),b=num('wf-b'),who=a>=b?'A':'B';get('wf-result').textContent='Train: A='+fmt(a,1)+', B='+fmt(b,1)+' → Select '+who+' (C excluded: insufficient trades).\nHeld-out toy test Sharpe: A=−0.6, B=1.4. '+(who==='A'?'Train winner underperforms out of sample.':'Train ranking now also favors the test winner by coincidence.')}
function renderClimate(){const v=num('cl-v'),a=num('cl-a'),dv=v>=.5?'high':'low',da=a>=.5?'high':'low',dist=Math.hypot(v-.5,a-.5);get('cl-result').textContent='(V,A)=('+fmt(v)+','+fmt(a)+') | Discrete label: '+dv+'_vol / '+da+'_activity | Continuous distance from (0.5,0.5): '+fmt(dist,3)+'\nDiscrete changes abruptly at 0.5; distance changes smoothly.';}
function renderImacd(){const high=num('im-high'),low=num('im-low'),close=num('im-close'),hi=num('im-hi'),lo=num('im-lo'),mi=num('im-mi'),sb=num('im-sb'),eps=num('im-eps');
 const out=get('im-result');if(!(high>=low&&hi>=lo&&eps>=0)){out.textContent='Check: high ≥ low, smoothed HI ≥ LO and eps ≥ 0.';return}
 const hlc3=(high+low+close)/3,md=mi>hi?mi-hi:(mi<lo?mi-lo:0),sh=md-sb,color=hlc3>mi?(hlc3>hi?'lime':'green'):(hlc3<lo?'red':'orange'),imom=sb>eps?'plus':(sb< -eps?'minus':'flat');
 out.textContent='1 HLC3='+fmt(hlc3,3)+' | 2 MD='+fmt(md,3)+' | 3 SB='+fmt(sb,3)+' | 4 SH (MD−SB)='+fmt(sh,3)+'\n5 Color='+color+' | IMOM='+imom+' | raw_state='+imom+'_'+color+'. Toy final-stage calculation only.';
}
const jobs=[['alignment',renderAlignment],['pnl',renderPnL],['wf',renderWf],['climate',renderClimate],['imacd',renderImacd]];
for(const [key,fn] of jobs){const el=document.querySelector('[data-v21="'+key+'"]');if(!el)continue;el.addEventListener('input',fn);el.addEventListener('change',fn);fn()}
})();
