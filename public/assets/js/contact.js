(function(){
function __prcInit(){
  var root = document.getElementById('prc-contact');
  if(!root) return;

  /* Scroll reveal */
  var reveals = root.querySelectorAll('.prc-reveal');
  if('IntersectionObserver' in window){
    var io = new IntersectionObserver(function(entries){
      entries.forEach(function(en){
        if(en.isIntersecting){ en.target.classList.add('is-in'); io.unobserve(en.target); }
      });
    }, {threshold:0.15});
    reveals.forEach(function(el){ io.observe(el); });
  } else {
    reveals.forEach(function(el){ el.classList.add('is-in'); });
  }

  /* Count up stats */
  function countUp(el){
    if(el.getAttribute('data-counted')) return;
    el.setAttribute('data-counted','1');
    var target = parseFloat(el.getAttribute('data-count')) || 0;
    var suffix = el.getAttribute('data-suffix') || '';
    var dur = 1400, start = null;
    function step(ts){
      if(!start) start = ts;
      var p = Math.min((ts-start)/dur, 1);
      var val = Math.floor(p * target);
      el.textContent = val + suffix;
      if(p < 1) requestAnimationFrame(step);
      else el.textContent = target + suffix;
    }
    requestAnimationFrame(step);
  }
  var statEls = root.querySelectorAll('[data-count]');
  if('IntersectionObserver' in window && statEls.length){
    var io2 = new IntersectionObserver(function(entries){
      entries.forEach(function(en){ if(en.isIntersecting){ countUp(en.target); } });
    }, {threshold:0.4});
    statEls.forEach(function(el){ io2.observe(el); });
  }
  window.addEventListener('load', function(){
    statEls.forEach(function(el){
      var r = el.getBoundingClientRect();
      if(r.top < window.innerHeight) countUp(el);
    });
  });

  /* Ambient rotating background */
  var ambientGroups = root.querySelectorAll('.prc-ambient');
  ambientGroups.forEach(function(group){
    var slides = group.querySelectorAll('.prc-ambient-slide');
    if(slides.length < 2) return;
    var i = 0;
    setInterval(function(){
      slides[i].classList.remove('is-on');
      i = (i+1) % slides.length;
      slides[i].classList.add('is-on');
    }, 4800);
  });

  /* Mobile nav toggle */
  var burger = root.querySelector('.prc-burger');
  var mobileNav = root.querySelector('.prc-navmobile');
  if(burger && mobileNav){
    burger.addEventListener('click', function(){
      mobileNav.style.display = (mobileNav.style.display === 'flex') ? 'none' : 'flex';
    });
  }

  /* Submit form via fetch so we control the redirect ourselves,
     since Formspree's own hosted redirect isn't reliable on all plans */
  var prcForm = root.querySelector('#prc-contact-form');
  if(prcForm){
    var prcRedirectUrl = 'https://chat.whatsapp.com/F78N946oo3W1ROTF4ZEDw5?s=cl&p=a&ilr=4';
    prcForm.addEventListener('submit', function(e){
      e.preventDefault();
      var btn = prcForm.querySelector('button[type="submit"]');
      var originalLabel = btn ? btn.textContent : '';
      if(btn){ btn.textContent = 'Submitting...'; btn.disabled = true; }
      fetch(prcForm.action, {
        method: 'POST',
        body: new FormData(prcForm),
        headers: { 'Accept': 'application/json' }
      }).then(function(response){
        if(response.ok){
          window.location.href = prcRedirectUrl;
        } else {
          if(btn){ btn.textContent = originalLabel; btn.disabled = false; }
          alert('Something went wrong submitting the form. Please try again.');
        }
      }).catch(function(){
        if(btn){ btn.textContent = originalLabel; btn.disabled = false; }
        alert('Something went wrong submitting the form. Please check your connection and try again.');
      });
    });
  }

  /* Video card click-to-play */
  var vidCards = root.querySelectorAll('.prc-vidcard');
  vidCards.forEach(function(card){
    var vid = card.querySelector('video');
    var btn = card.querySelector('.prc-playbtn');
    if(!vid || !btn) return;
    card.addEventListener('click', function(){
      if(vid.paused){ vid.setAttribute('controls',''); vid.muted=false; vid.play(); btn.style.opacity='0'; }
      else { vid.pause(); btn.style.opacity='1'; }
    });
    vid.addEventListener('pause', function(){ btn.style.opacity='1'; });
    vid.addEventListener('play', function(){ btn.style.opacity='0'; });
  });

  /* Sticky nav background on scroll */
  var nav = root.querySelector('.prc-nav');
  if(nav){
    window.addEventListener('scroll', function(){
      if(window.scrollY > 60){ nav.style.background = 'rgba(11,11,12,.86)'; nav.style.backdropFilter='blur(10px)'; nav.style.position='fixed'; }
      else { nav.style.background = 'transparent'; nav.style.position='absolute'; }
    });
  }
}
if(document.readyState==='loading'){document.addEventListener('DOMContentLoaded', __prcInit);} else { __prcInit(); }
})();
