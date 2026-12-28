/* Shared behaviour: keeps the mobile menu button label in sync and closes the menu after a tap. */
(function(){
  var burger = document.querySelector('.prc-burger');
  var menu = document.querySelector('.prc-navmobile');
  if(!burger || !menu) return;
  burger.addEventListener('click', function(){
    window.setTimeout(function(){
      burger.setAttribute('aria-expanded', menu.style.display === 'flex' ? 'true' : 'false');
    }, 0);
  });
  menu.addEventListener('click', function(e){
    if(e.target.tagName === 'A'){
      menu.style.display = 'none';
      burger.setAttribute('aria-expanded', 'false');
    }
  });
})();
