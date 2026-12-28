(function(){
function __prcInit(){
  var root = document.getElementById('prc-home');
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

  /* Video card click-to-play, only one video plays at a time */
  var vidCards = root.querySelectorAll('.prc-vidcard');
  var allVids = [];
  vidCards.forEach(function(card){
    var vid = card.querySelector('video');
    if(vid) allVids.push(vid);
  });
  vidCards.forEach(function(card){
    var vid = card.querySelector('video');
    var btn = card.querySelector('.prc-playbtn');
    if(!vid || !btn) return;
    card.addEventListener('click', function(){
      if(vid.paused){
        allVids.forEach(function(otherVid){
          if(otherVid !== vid && !otherVid.paused){ otherVid.pause(); }
        });
        vid.setAttribute('controls','');
        vid.muted=false;
        vid.play();
        btn.style.opacity='0';
      } else {
        vid.pause();
        btn.style.opacity='1';
      }
    });
    vid.addEventListener('pause', function(){ btn.style.opacity='1'; });
    /* If the video file itself fails to load or decode (a common iOS-only
       issue with mismatched codecs), hide the play button instead of
       leaving a dead control sitting over a black box. The poster image
       set on this video still shows underneath either way. */
    vid.addEventListener('error', function(){ btn.style.display='none'; });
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
