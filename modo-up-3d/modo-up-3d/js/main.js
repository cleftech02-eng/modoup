(function(){
  ModoUp.refreshUserStatus(); // HUD: defaults (Lv 1 / 0 XP) unless a provider is registered

  var code=document.getElementById('realm-code');
  code.addEventListener('click',function(e){
    document.dispatchEvent(new CustomEvent('realm:select',{detail:{realm:'code'}}));
    if(e.metaKey||e.ctrlKey||e.shiftKey||e.button!==0)return;
    var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches;
    if(reduce)return; // navigate immediately via the link
    e.preventDefault();code.classList.add('is-selected');
    setTimeout(function(){location.href=code.href},220);
  });
  // Inactive realms are plain <div>s: no handlers, no tabindex, no links.
})();

