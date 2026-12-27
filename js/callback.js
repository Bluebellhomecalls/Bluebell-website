/* Sends the "Request a call back" form to the Bluebell app, and shows the result without leaving the page.
   If this script can't run, the browser posts the form itself and lands on /thank-you/. */
(function(){
  document.querySelectorAll('form.cbform').forEach(function(f){
    f.noValidate=true;
    var err=f.querySelector('.err'),btn=f.querySelector('button');
    function fail(html,field){err.innerHTML=html;err.hidden=false;if(field){field.setAttribute('aria-invalid','true');field.focus()}else err.scrollIntoView({block:'center'})}
    f.addEventListener('submit',function(e){
      e.preventDefault(); err.hidden=true;
      var name=f.elements.name,phone=f.elements.phone;
      name.removeAttribute('aria-invalid');phone.removeAttribute('aria-invalid');
      if(!name.value.trim())return fail('Please tell us your name.',name);
      var n=phone.value.replace(/\D/g,'').length;
      if(n<10||n>15||!/^\+?[\d\s().-]+$/.test(phone.value.trim()))return fail('Please check your phone number.',phone);
      f.elements.page.value=(location.pathname+location.hash).slice(0,80);
      btn.disabled=true; btn.textContent='Sending…';
      fetch(f.action,{method:'POST',headers:{Accept:'application/json'},body:new URLSearchParams(new FormData(f))})
        .then(function(r){return r.json()}).then(function(d){
          if(!d.ok)throw d;
          var p=f.parentNode,box=document.createElement('div');box.className='ok';
          box.innerHTML='<h2 tabindex="-1">Thank you. We’ll ring you back.</h2><p>If you’d rather not wait, call us on <a href="tel:+441625267227"><b>01625 267 227</b></a>.</p>';
          p.replaceChildren(box);box.firstChild.focus();
          if(window.gtag&&!window['ga-disable-G-5EV5V7QSPE'])gtag('event','callback_request',{page_section:location.pathname});
        }).catch(function(d){
          btn.disabled=false; btn.textContent='Request a call back';
          fail((d&&d.error?d.error+' ':'Sorry, that didn’t send. ')+'You can also ring us on <a href="tel:+441625267227">01625 267 227</a>.');
        });
    });
  });
})();
