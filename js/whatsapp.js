/* When someone arrives from one of our paid ads, the WhatsApp button opens with a message saying so, which they can edit.
   Nothing is stored on their device: the note is carried from page to page in the web address (?from=). */
(function(){
  var q=new URLSearchParams(location.search),from=q.get('from');
  if(from!=='fb-ad'&&from!=='ig-ad'){
    if(!/^(paid|paid_social|cpc)$/i.test(q.get('utm_medium')||''))return;
    from=/^(ig|instagram)$/i.test(q.get('utm_source')||'')?'ig-ad':'fb-ad';
  }
  var text='Hi, I saw your '+(from==='ig-ad'?'Instagram':'Facebook')+' ad and I\'d like to ask about care.';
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
