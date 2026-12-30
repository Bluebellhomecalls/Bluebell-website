/* When someone arrives from our Facebook or Instagram ads, posts or profile links, the WhatsApp button opens with a message
   saying where they saw us, which they can edit. Nothing is stored on their device: the note is carried from page to page
   in the web address (?from=). */
(function(){
  var NAMES={fb:'Facebook',ig:'Instagram'},q=new URLSearchParams(location.search);
  var from=q.get('from')||{fb:'fb',facebook:'fb',ig:'ig',instagram:'ig'}[(q.get('utm_source')||'').toLowerCase()];
  if(from!=='fb'&&from!=='ig')return;
  var text='Hey, I saw you on '+NAMES[from]+' and I\'d like to ask about care.';
  document.querySelectorAll('a[href^="https://wa.me/"]').forEach(function(a){
    a.setAttribute('href',a.getAttribute('href').split('?')[0]+'?text='+encodeURIComponent(text));
  });
  document.querySelectorAll('a[href^="/"]').forEach(function(a){
    var u=new URL(a.getAttribute('href'),location.origin);
    if(u.origin!==location.origin)return;
    u.searchParams.set('from',from);
    a.setAttribute('href',u.pathname+u.search+u.hash);
  });
})();
