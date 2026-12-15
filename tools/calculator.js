(function(){
  var cfg=window.TEK||{}; var locale=cfg.locale||'en-US'; var currency=cfg.currency||'USD';
  function fmt(n){ if(!isFinite(n))return '\u2014';
    try{return new Intl.NumberFormat(locale,{style:'currency',currency:currency,maximumFractionDigits:0}).format(n);}
    catch(e){return (cfg.symbol||'')+Math.round(n).toLocaleString();}}
  function num(id){var el=document.getElementById(id);return el?(parseFloat(el.value)||0):0;}
  function set(id,v){var el=document.getElementById(id);if(el)el.textContent=v;}
  function run(){
    var t=cfg.tool;
    if(t==='rate'){
      var inc=num('income'),exp=num('expenses'),hrs=num('hours'),wks=num('weeks');
      var billable=hrs*wks, rate=billable>0?(inc+exp)/billable:0;
      set('out-rate',fmt(rate)); set('out-day',fmt(rate*8));
      set('out-week',fmt(wks>0?rate*billable/wks:0)); set('out-billable',billable.toFixed(0));
    } else if(t==='tax'){
      var p=num('profit'),tr=num('taxrate'),tax=p*tr/100;
      set('out-tax',fmt(tax)); set('out-net',fmt(p-tax)); set('out-annual',fmt((p-tax)*4));
    } else if(t==='runway'){
      var sav=num('savings'),spend=num('expenses'),rev=num('revenue'),g=num('growth')/100;
      var bal=sav,runway=0,be='Not within 60 months';
      for(var m=1;m<=60;m++){ rev=rev*(1+g); var net=rev-spend;
        if(be.indexOf('Not')===0&&net>=0)be='Month '+m;
        bal+=net; runway=m; if(bal<0)break; }
      set('out-runway',(bal<0?runway+' months':'60+ months'));
      set('out-breakeven',be); set('out-net',fmt(spend-num('revenue')));
    } else if(t==='profit'){
      var r=num('revenue'),c=num('costs'),h=num('hours'),pr=r-c,mh=h*4.33;
      set('out-profit',fmt(pr)); set('out-margin',(r>0?Math.round(pr/r*100):0)+'%');
      set('out-hourly',fmt(mh>0?pr/mh:0)); set('out-annual',fmt(pr*12));
    }
  }
  document.addEventListener('DOMContentLoaded',function(){
    var f=document.getElementById('calc-form'); if(!f)return;
    f.addEventListener('submit',function(e){e.preventDefault();run();});
    Array.prototype.forEach.call(f.querySelectorAll('input'),function(i){i.addEventListener('input',run);});
    run();
  });
})();
