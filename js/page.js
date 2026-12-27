/* Town and service pages: the phone menu, and Google Analytics only after the visitor accepts (same choice as the home page). */
(function(){
  var nav=document.getElementById('nav');
  document.getElementById('burger').addEventListener('click',function(){this.setAttribute('aria-expanded',nav.classList.toggle('open'))});
  var ID='G-5EV5V7QSPE',KEY='bhc_analytics',box=document.getElementById('cookie'),on=false;
  function get(){try{return localStorage.getItem(KEY)}catch(e){return null}}
  function set(v){try{localStorage.setItem(KEY,v)}catch(e){}}
  function start(){
    if(on)return; on=true; window['ga-disable-'+ID]=false;
    if(window.gtag)return;
    window.dataLayer=window.dataLayer||[]; window.gtag=function(){dataLayer.push(arguments)};
    gtag('consent','default',{analytics_storage:'granted',ad_storage:'denied',ad_user_data:'denied',ad_personalization:'denied'});
    gtag('js',new Date());
    gtag('config',ID,{allow_google_signals:false,allow_ad_personalization_signals:false,cookie_expires:31536000});
    var t=document.createElement('script');t.async=true;t.src='https://www.googletagmanager.com/gtag/js?id='+ID;document.head.appendChild(t);
  }
  function stop(){
    on=false; window['ga-disable-'+ID]=true;
    document.cookie.split(';').forEach(function(c){
      var n=c.split('=')[0].trim(); if(n.indexOf('_ga')!==0)return;
      ['',';domain='+location.hostname,';domain=.'+location.hostname.replace(/^www\./,'')].forEach(function(d){document.cookie=n+'=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/'+d});
    });
  }
  document.getElementById('ckok').addEventListener('click',function(){set('yes');box.hidden=true;start()});
  document.getElementById('ckno').addEventListener('click',function(){set('no');box.hidden=true;stop()});
  document.querySelector('.ckopen').addEventListener('click',function(){box.hidden=false;document.getElementById('ckno').focus()});
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href]'); if(!on||!a)return;
    var h=a.getAttribute('href'),n=h.indexOf('tel:')===0?'phone_click':h.indexOf('mailto:')===0?'email_click':h.indexOf('https://wa.me/')===0?'whatsapp_click':null;
    if(n)gtag('event',n,{page_section:location.pathname});
  });
  var v=get(); if(v==='yes')start(); else if(v!=='no')box.hidden=false;
})();
