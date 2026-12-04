/* Realm Map 3D layer. Needs THREE (r149 UMD, loaded in index.html). Silently does nothing if THREE/WebGL is unavailable. */
(function(){
'use strict';
/* Phones use the stacked SVG islands from map3d.css; the 3D layer is
   desktop-only so small screens stay light and readable. */
if(window.innerWidth<=900)return;
var T=window.THREE,stage=document.querySelector('.stage'),canvas=document.querySelector('.gl3d');
if(!T||!stage||!canvas)return;
try{var tc=document.createElement('canvas');if(!(tc.getContext('webgl2')||tc.getContext('webgl')))return}catch(e){return}
var reduce=matchMedia('(prefers-reduced-motion: reduce)').matches,mob=function(){return innerWidth<=820};
var renderer=new T.WebGLRenderer({canvas:canvas,alpha:true,antialias:true});renderer.setClearColor(0,0);
var scene=new T.Scene(),cam=new T.OrthographicCamera(0,1,0,-1,-3000,3000),W=1,H=1;
scene.add(new T.AmbientLight(0xffffff,.65));var sun=new T.DirectionalLight(0xffffff,.9);sun.position.set(-1,2,2);scene.add(sun);
var TILT=.52,add={blending:T.AdditiveBlending,transparent:true,depthWrite:false};
function hash(a,b,c){var s=Math.sin(a*127.1+b*311.7+c*74.7)*43758.5453;return s-Math.floor(s)}
function mat(c,o,extra){return new T.MeshBasicMaterial(Object.assign({color:c,opacity:o,side:T.DoubleSide},add,extra||{}))}
function lines(g,c,o){return new T.LineSegments(new T.EdgesGeometry(g,20),new T.LineBasicMaterial({color:c,opacity:o,blending:T.AdditiveBlending,transparent:true,depthWrite:false}))}
function holo(g,c,o){var r=new T.Group();r.add(new T.Mesh(g,mat(c,o||.2)));r.add(lines(g,c,.95));return r}
function ext(pts,d){var s=new T.Shape();pts.forEach(function(p,i){i?s.lineTo(p[0],p[1]):s.moveTo(p[0],p[1])});var g=new T.ExtrudeGeometry(s,{depth:d,bevelEnabled:false});g.translate(0,0,-d/2);return g}
function mir(p){return p.map(function(q){return[-q[0],q[1]]}).reverse()}

/* ---- five unique holographic objects (unit size ~1) ---- */
var OBJ={
code:function(c){var g=new T.Group(),a=[[-.15,.32],[-.47,0],[-.15,-.32],[-.05,-.22],[-.27,0],[-.05,.22]];
 [ext(a,.14),ext(mir(a),.14),ext([[.07,.38],[.17,.38],[-.07,-.38],[-.17,-.38]],.14)].forEach(function(x){g.add(holo(x,c,.22))});
 var core=new T.Mesh(new T.SphereGeometry(.07,12,12),mat(0xbff3ff,.9));g.add(core);g.userData.pulse=core;return g},
security:function(c){var g=new T.Group(),sh=function(k){return[[0,.5*k],[.38*k,.36*k],[.38*k,.02*k],[.3*k,-.25*k],[0,-.5*k],[-.3*k,-.25*k],[-.38*k,.02*k],[-.38*k,.36*k]]};
 g.add(holo(ext(sh(1),.1),c,.18));var i=holo(ext(sh(.72),.2),0x9bffe6,.28);g.add(i);
 g.add(holo(ext([[-.22,0],[-.14,.08],[-.05,-.03],[.16,.19],[.24,.11],[-.05,-.2]],.26),0xffffff,.5));g.userData.pulse=i;return g},
data:function(c){var g=new T.Group();for(var i=0;i<3;i++){var d=holo(new T.CylinderGeometry(.34,.34,.15,32),c,.2);d.position.y=(i-1)*.24;g.add(d)}
 var sig=[];for(var k=0;k<4;k++){var s=new T.Mesh(new T.SphereGeometry(.03,8,8),mat(0xe9d0ff,.95));s.userData.a=k*1.57;g.add(s);sig.push(s)}g.userData.sig=sig;return g},
intel:function(c){var g=new T.Group(),ico=new T.IcosahedronGeometry(.44,1);g.add(holo(ico,c,.12));
 g.add(new T.Points(ico,new T.PointsMaterial(Object.assign({color:0xffe3a0,size:7,sizeAttenuation:false},add))));
 var core=new T.Mesh(new T.SphereGeometry(.17,16,16),mat(0xffd27a,.8));g.add(core);g.userData.pulse=core;return g},
design:function(c){var g=new T.Group(),s=new T.Shape();s.absellipse(0,0,.52,.4,0,Math.PI*2,false,0);var h=new T.Path();h.absarc(.22,-.13,.08,0,Math.PI*2,true);s.holes.push(h);
 var pg=new T.ExtrudeGeometry(s,{depth:.09,bevelEnabled:false});pg.translate(0,0,-.045);g.add(holo(pg,c,.22));
 [[-.3,.1,0xff5cc8],[-.12,.22,0xffffff],[.12,.22,0xff2fa0],[.32,.1,0xc58cff]].forEach(function(d){var m=new T.Mesh(new T.CylinderGeometry(.07,.07,.06,16),mat(d[2],.9));m.rotation.x=Math.PI/2;m.position.set(d[0],d[1],.07);g.add(m)});return g}};

var DEF=[['code',0x2f9bff,'[data-slot="0"]',4,[.5,.3,.45,.25]],['security',0x2ee6b0,'[data-slot="1"]',5,[.3,.35,.45,.3]],
 ['data',0xb45cff,'[data-slot="2"]',5,[.25,.4,.3,.45]],['intel',0xffa826,'[data-slot="3"]',6,[.4,.5,.3,.35,.45]],['design',0xff5cc8,'[data-slot="4"]',4,[.3,.2,.4,.3]]];
var isl=[],hover=false;

function build(d,i){
 var key=d[0],col=d[1],root=new T.Group(),tilt=new T.Group();tilt.rotation.x=TILT;root.add(tilt);
 var body=new T.Group();tilt.add(body);
 var std=function(c,e){return new T.MeshStandardMaterial({color:c,roughness:.85,metalness:.1,emissive:col,emissiveIntensity:e||0})};
 body.add(new T.Mesh(new T.CylinderGeometry(1,1.03,.16,56),std(0x2f7d46,.06)));
 var plate=new T.Mesh(new T.CylinderGeometry(.82,.82,.18,56),std(0x0e1b34,.12));plate.position.y=.03;body.add(plate);
 [.7,.48].forEach(function(r,n){var t=new T.Mesh(new T.TorusGeometry(r,.012,8,96),mat(col,.75-n*.2));t.rotation.x=Math.PI/2;t.position.y=.13;body.add(t)});
 var edge=new T.Mesh(new T.TorusGeometry(1.01,.018,8,96),mat(col,.9));edge.rotation.x=Math.PI/2;edge.position.y=.09;body.add(edge);
 var ug=new T.CylinderGeometry(1,.13,1.2,11,4),p=ug.attributes.position;
 for(var v=0;v<p.count;v++){var x=p.getX(v),y=p.getY(v),z=p.getZ(v);if(y<.59){var f=1+(hash(Math.round(x*50),Math.round(y*50),Math.round(z*50))-.5)*.3;p.setXYZ(v,x*f,y+(hash(y*9,x*5,z*3)-.5)*.1,z*f)}}
 ug.computeVertexNormals();
 var um=new T.MeshStandardMaterial({color:0x3a4560,roughness:.9,flatShading:true,emissive:col,emissiveIntensity:.05}),under=new T.Mesh(ug,um);under.position.y=-.68;body.add(under);
 var cr=lines(ug,col,.38);cr.position.y=-.68;body.add(cr);
 for(var s=0;s<3;s++){var sp=new T.Mesh(new T.ConeGeometry(.16,.5,6),um),a=s*2.1+i;sp.rotation.x=Math.PI;sp.position.set(Math.cos(a)*.25,-1.18-s*.05,Math.sin(a)*.25);body.add(sp)}
 var n=d[3],hs=d[4];for(var k=0;k<n;k++){var a2=k/n*Math.PI*2+i,h=hs[k%hs.length],tw=new T.Mesh(new T.BoxGeometry(.1,h,.1),std(0x14233f,.3));tw.position.set(Math.cos(a2)*.58,h/2+.1,Math.sin(a2)*.58);body.add(tw);var tl=lines(tw.geometry,col,.9);tl.position.copy(tw.position);body.add(tl)}
 for(var q=0;q<5;q++){var a3=q*1.3+i,tr=new T.Mesh(new T.ConeGeometry(.07,.2,6),std(0x2f8a45));tr.position.set(Math.cos(a3)*.9,.18,Math.sin(a3)*.9);body.add(tr)}
 /* projection platform: concentric rings, rotating arcs, expanding wave, uplight */
 var proj=new T.Group();proj.position.y=.2;tilt.add(proj);var rg=new T.Group();rg.rotation.x=Math.PI/2;proj.add(rg);
 var r1=new T.Mesh(new T.TorusGeometry(.34,.012,8,64),mat(col,.9)),r2=new T.Mesh(new T.TorusGeometry(.26,.014,8,48,4.2),mat(col,.9)),r3=new T.Mesh(new T.TorusGeometry(.18,.014,8,48,3),mat(0xffffff,.7)),wave=new T.Mesh(new T.TorusGeometry(.4,.01,8,64),mat(col,.6));
 rg.add(r1,r2,r3,wave);
 var glow=new T.Mesh(new T.CircleGeometry(.34,40),mat(col,.2));glow.rotation.x=-Math.PI/2;proj.add(glow);
 var beam=new T.Mesh(new T.CylinderGeometry(.12,.3,1,24,1,true),mat(col,.07));root.add(beam);
 var obj=OBJ[key](col);root.add(obj);
 var light=new T.PointLight(col,1,3);light.position.set(0,.8,.6);tilt.add(light);
 scene.add(root);
 return {key:key,el:document.querySelector(d[2]),root:root,tilt:tilt,obj:obj,beam:beam,rings:[r2,r3],wave:wave,glow:glow,light:light,edge:edge,ph:i*1.7,hv:0,sel:0,R:100,cx:0,cy:0};
}
DEF.forEach(function(d,i){isl.push(build(d,i))});

/* atmospheric particles (fewer on mobile) */
var NP=0,pp,parts;
function makeParts(){if(parts){scene.remove(parts);parts.geometry.dispose()}NP=mob()?30:70;pp=new Float32Array(NP*3);var cl=new Float32Array(NP*3),c=new T.Color();
 for(var i=0;i<NP;i++){pp[i*3]=Math.random()*W;pp[i*3+1]=-Math.random()*H;pp[i*3+2]=300;c.setHex(DEF[i%5][1]);cl.set([c.r,c.g,c.b],i*3)}
 var g=new T.BufferGeometry();g.setAttribute('position',new T.BufferAttribute(pp,3));g.setAttribute('color',new T.BufferAttribute(cl,3));
 parts=new T.Points(g,new T.PointsMaterial(Object.assign({size:3,vertexColors:true,opacity:.7,sizeAttenuation:false},add)));scene.add(parts)}

function layout(){
 var sr=stage.getBoundingClientRect();W=Math.max(1,stage.clientWidth);H=Math.max(1,stage.clientHeight);
 renderer.setPixelRatio(Math.min(devicePixelRatio||1,mob()?1.5:2));renderer.setSize(W,H,false);
 cam.left=0;cam.right=W;cam.top=0;cam.bottom=-H;cam.updateProjectionMatrix();
 isl.forEach(function(o){var r=o.el.getBoundingClientRect();o.cx=r.left-sr.left+r.width/2;o.cy=r.top-sr.top+.34*r.height;o.R=r.width*.44});
 makeParts();draw(0)}

function draw(t){
 isl.forEach(function(o){
  var R=o.R,fl=reduce?0:Math.sin(t*.9+o.ph)*R*.03,hv=o.hv,k=1+.05*hv+.03*o.sel,fh=mob()?.42:.55;
  o.root.position.set(o.cx,-o.cy-fl,0);o.root.scale.setScalar(R*k);
  o.tilt.rotation.y=reduce?0:Math.sin(t*.25+o.ph)*.12;o.tilt.rotation.z=reduce?0:Math.sin(t*.4+o.ph)*.012;
  var pulse=.5+.5*Math.sin(t*1.8+o.ph),bob=reduce?0:Math.sin(t*1.1+o.ph*1.3)*.06;
  o.obj.scale.setScalar(mob()?.42:.5);o.obj.position.y=fh+.1+bob+.04*hv;
  o.obj.rotation.y=reduce?.3:(o.key==='data'||o.key==='intel'?t*.45:Math.sin(t*.5+o.ph)*.7);
  var u=o.obj.userData;if(u.pulse)u.pulse.scale.setScalar(.85+.3*pulse+.25*o.sel);
  if(u.sig)u.sig.forEach(function(s){var a=(reduce?0:t*1.4)+s.userData.a;s.position.set(Math.cos(a)*.34,((a*.5)%1)*.7-.35,Math.sin(a)*.34)});
  o.beam.scale.set(1,fh*.9,1);o.beam.position.y=fh*.5;o.beam.material.opacity=.06+.04*pulse+.05*hv;
  o.rings[0].rotation.z=reduce?0:t*.5+o.ph;o.rings[1].rotation.z=reduce?0:-t*.8;
  var w=reduce?.5:((t*.45+o.ph)%1);o.wave.scale.setScalar(.5+w*.9);o.wave.material.opacity=(1-w)*.55;
  o.glow.material.opacity=.14+.12*pulse+.12*hv;o.light.intensity=.9+.5*pulse+1.2*hv+1.5*o.sel;o.edge.material.opacity=.75+.25*pulse+.2*hv;
  o.hv+=((o.hovered?1:0)-o.hv)*.12;o.sel*=.94;
 });
 if(parts&&!reduce){for(var i=0;i<NP;i++){pp[i*3+1]+=.15+(i%4)*.08;pp[i*3]+=Math.sin(t+i)*.1;if(pp[i*3+1]>0){pp[i*3+1]=-H;pp[i*3]=Math.random()*W}}parts.geometry.attributes.position.needsUpdate=true}
 renderer.render(scene,cam);
}
var clock=new T.Clock(),started=false;
function loop(){draw(clock.getElapsedTime());if(!started){started=true;stage.classList.add('has-3d')}requestAnimationFrame(loop)}
/* Hover works on every island, whether or not it can be registered. */
var on=function(o,v){return function(){o.hovered=v;if(reduce)for(var n=0;n<8;n++)draw(0)}};
isl.forEach(function(o){
 if(!o.el)return;
 o.el.addEventListener('pointerenter',on(o,true));o.el.addEventListener('pointerleave',on(o,false));
 o.el.addEventListener('focus',on(o,true));o.el.addEventListener('blur',on(o,false));
});

document.addEventListener('realm:select',function(e){
 var i=e.detail&&typeof e.detail.index==='number'?e.detail.index:0;
 if(isl[i]){isl[i].sel=1;if(reduce)draw(0)}
});
layout();
if(window.ResizeObserver)new ResizeObserver(layout).observe(stage);else addEventListener('resize',layout);
addEventListener('load',layout);
if(reduce){draw(0);stage.classList.add('has-3d')}else requestAnimationFrame(loop);
})();
