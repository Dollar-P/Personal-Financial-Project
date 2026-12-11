
/* Standalone and embed-safe: scoped to the Chapter 2 calculator only. */
(function(){
  function init(){
    var root = document.getElementById('ch2-micro-lab');
    if(!root || root.dataset.initialized === 'true') return;
    root.dataset.initialized='true';
    var rows=[].slice.call(root.querySelectorAll('tbody tr'));
    var initial=[{p:100,q:2,s:1},{p:102,q:1,s:-1},{p:101,q:1,s:1}];
    function fmt(x,dec){return Number.isFinite(x)?Number(x.toFixed(dec)).toLocaleString('en-US',{maximumFractionDigits:dec}):'—'}
    function display(k,value){var el=root.querySelector('[data-result="'+k+'"]');if(el)el.textContent=value;}
    function update(){
      var trades=rows.map(function(row){return {
        p:Number(row.querySelector('[data-field="p"]').value),
        q:Number(row.querySelector('[data-field="q"]').value),
        s:Number(row.querySelector('[data-field="s"]').value)
      };});
      if(trades.some(function(r){return !Number.isFinite(r.p)|| !Number.isFinite(r.q)|| r.p<=0 || r.q<0}) || trades.every(function(r){return r.q===0})){display('ohlc','—');display('vwap','—');display('flow','—');display('imbalance','—');display('description','กรุณาใช้ราคามากกว่า 0 และปริมาณรวมมากกว่า 0');return;}
      var prices=trades.map(function(t){return t.p});
      var totalQ=trades.reduce(function(s,t){return s+t.q},0), buy=trades.reduce(function(s,t){return s+(t.s===1?t.p*t.q:0)},0),sell=trades.reduce(function(s,t){return s+(t.s===-1?t.p*t.q:0)},0);
      var total=buy+sell, net=buy-sell;
      display('ohlc',[prices[0],Math.max.apply(null,prices),Math.min.apply(null,prices),prices[prices.length-1]].map(function(x){return fmt(x,2)}).join(' / '));
      display('vwap',fmt(total/totalQ,4));
      display('flow',(net>=0?'+':'')+fmt(net,2));
      display('imbalance',total>0?(net>=0?'+':'')+fmt(net/total,4):'—');
      display('description','Buy notional = '+fmt(buy,2)+', Sell notional = '+fmt(sell,2)+', Total notional = '+fmt(total,2)+'.');
    }
    rows.forEach(function(row){row.querySelectorAll('input,select').forEach(function(el){el.addEventListener('input',update);el.addEventListener('change',update);});});
    var reset=root.querySelector('[data-reset="micro"]');if(reset)reset.addEventListener('click',function(){rows.forEach(function(row,i){['p','q','s'].forEach(function(field){row.querySelector('[data-field="'+field+'"]').value=initial[i][field]});});update();});
    update();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init);else init();
})();
