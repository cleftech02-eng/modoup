/* HUD integration layer. No backend code here: your backend plugs in via registerUserProvider().
   Provider must return (or resolve to): { avatarUrl, level, xp, xpToNext }  — all optional. */
(function(){
  var DEFAULTS={avatarUrl:null,level:1,xp:0,xpToNext:100};
  var DEFAULT_AVATAR='data:image/svg+xml,'+encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48"><rect width="48" height="48" fill="#0b1b3d"/><circle cx="24" cy="18" r="8" fill="#4ab8ff"/><path d="M8 44c2-12 30-12 32 0z" fill="#4ab8ff"/></svg>');
  var provider=null;
  function num(v,d){v=Number(v);return isFinite(v)&&v>=0?v:d}
  function normalise(d){d=d||{};var x=num(d.xp,0),n=num(d.xpToNext,DEFAULTS.xpToNext)||DEFAULTS.xpToNext;
    return{avatarUrl:d.avatarUrl||null,level:Math.max(1,Math.floor(num(d.level,1))),xp:x,xpToNext:n}}
  function load(){
    if(!provider)return Promise.resolve(normalise());
    return Promise.resolve().then(provider).then(normalise).catch(function(){return normalise()});
  }
  function render(s){
    var pct=Math.min(100,Math.round(s.xp/s.xpToNext*100)),$=function(i){return document.getElementById(i)};
    var img=$('hud-avatar');img.src=s.avatarUrl||DEFAULT_AVATAR;img.onerror=function(){img.onerror=null;img.src=DEFAULT_AVATAR};
    $('hud-level').textContent=s.level;$('hud-xp').textContent=s.xp.toLocaleString();
    $('hud-fill').style.width=pct+'%';$('hud-bar').setAttribute('aria-valuenow',pct);
  }
  window.ModoUp={registerUserProvider:function(fn){provider=fn},refreshUserStatus:function(){return load().then(render)}};
})();
