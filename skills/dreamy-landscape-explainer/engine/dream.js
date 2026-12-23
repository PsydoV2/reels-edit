// Dreamscape motion kit. Everything is a function of timeline time, so every frame can be rendered on its own.
gsap.defaults({lazy:false});const tl=gsap.timeline({paused:true}),q=i=>document.getElementById(i),NS="http://www.w3.org/2000/svg";
const E={settle:"power4.out",in:"power3.in",io:"power2.inOut",soft:"power2.out",grab:"power3.inOut"};
const defs=q("defs");
function mb(id){let f=q("mb-"+id);if(f)return f.firstChild;f=document.createElementNS(NS,"filter");f.id="mb-"+id;for(const[k,v]of[["x","-40%"],["y","-40%"],["width","180%"],["height","180%"],["color-interpolation-filters","sRGB"]])f.setAttribute(k,v);
 const b=document.createElementNS(NS,"feGaussianBlur");b.setAttribute("stdDeviation","0 0");f.appendChild(b);defs.appendChild(f);return b}
// one move: from state a to state b {x,y,s,r,o}. Blur follows the real speed, along the direction of travel.
function mv(id,a,b,t,d,ease,blur=1){const el=q(id),fn=gsap.parseEase(ease),dx=b.x-a.x,dy=b.y-a.y,dist=Math.hypot(dx,dy);
 tl.set(el,{visibility:"visible"},t);
 tl.fromTo(el,{x:a.x,y:a.y,scale:a.s,rotation:a.r},{x:b.x,y:b.y,scale:b.s,rotation:b.r,duration:d,ease,immediateRender:false},t);
 if(a.o!==b.o)tl.fromTo(el,{opacity:a.o},{opacity:b.o,duration:Math.min(d,b.o>a.o?.16:d),ease:"none",immediateRender:false},t);else tl.set(el,{opacity:a.o},t);
 if(blur&&dist>120){const g=mb(id),p={v:0},h=.004;tl.fromTo(p,{v:0},{v:1,duration:d,ease:"none",immediateRender:false,onUpdate(){const u=p.v,v=u<=0||u>=1?0:Math.abs(fn(Math.min(1,u+h))-fn(Math.max(0,u-h)))/(2*h)/d*dist*.0034*blur,m=Math.min(30,v);
   if(m<.6){el.style.filter="none";return}const r=-(a.r+(b.r-a.r)*fn(u))*Math.PI/180,s=a.s+(b.s-a.s)*fn(u),c=dx/dist,n=dy/dist;
   g.setAttribute("stdDeviation",(Math.abs(c*Math.cos(r)-n*Math.sin(r))*m/s).toFixed(2)+" "+(Math.abs(c*Math.sin(r)+n*Math.cos(r))*m/s).toFixed(2));el.style.filter=`url(#mb-${id})`}},t)}}
function out(id,t,d=.2){tl.to(q(id),{opacity:0,duration:d,ease:"power1.in"},t);tl.set(q(id),{visibility:"hidden"},t+d)}
// the camera on a world: enters wide, settles in about 0.6 s, then a slow push
function cam(id,t,d){const w=q(id);if(t<=0)gsap.set(w,{scale:1.107});tl.fromTo(w,{scale:1.107},{scale:.994,duration:Math.min(.58,d),ease:"sine.inOut",immediateRender:false},t);
 if(d>.6)tl.to(w,{scale:.994+.056*Math.sin(Math.min(1,(d-.58)/6.3)*Math.PI/2),duration:Math.min(6.3,d-.58),ease:x=>Math.sin(x*Math.min(1,(d-.58)/6.3)*Math.PI/2)/Math.sin(Math.min(1,(d-.58)/6.3)*Math.PI/2)},t+.58)}
function digits(id,t,d){const a=q(id+"a"),b=q(id+"b"),p={v:0};tl.fromTo(p,{v:0},{v:d,duration:d,ease:"none",onUpdate(){const k=Math.floor(p.v/.2+1e-4)%2;a.style.opacity=k?0:1;b.style.opacity=k?1:0}},t)}
function words(id,t,step=.08){q(id).querySelectorAll("span").forEach((s,i)=>tl.fromTo(s,{opacity:0,x:22,filter:"blur(16px)"},{opacity:1,x:0,filter:"blur(0px)",duration:.3,ease:"power2.out",immediateRender:false},t+i*step))}
function wordsOut(id,t){tl.to(q(id).querySelectorAll("span"),{opacity:0,x:-26,filter:"blur(14px)",duration:.24,ease:"power2.in"},t)}
function type(id,t,d,caret=1,hold=.5){const el=q(id),full=[...el.querySelectorAll("i")],p={v:0},c=q(id+"c");tl.fromTo(p,{v:0},{v:1,duration:d,ease:"none",onUpdate(){const n=Math.round(p.v*full.length);full.forEach((x,i)=>x.style.display=i<n?"inline":"none")}},t);
 if(caret&&c){tl.set(c,{opacity:1},t-.02);tl.set(c,{opacity:0},t+d+hold)}}
function ring(id,t,grow=1.55,d=.55){tl.fromTo(q(id),{scale:.9,opacity:.95},{scale:grow,opacity:0,duration:d,ease:"power2.out",immediateRender:false},t)}
function pop(id,t,o=1){tl.fromTo(q(id),{scale:.2,opacity:0},{scale:1,opacity:o,duration:.32,ease:"back.out(2.2)",immediateRender:false},t)}
function fade(id,v,t,d=.15){tl.to(q(id),{opacity:v,duration:d,ease:"none"},t)}
function press(id,t){const h=q(id+"h");tl.to(q(id),{scale:.9,duration:.08,ease:"power1.in"},t);tl.to(q(id),{scale:1,duration:.3,ease:"back.out(2)"},t+.08);if(h)tl.to(h,{opacity:1,duration:.08,ease:"none"},t+.02)}
function spin(id,t,d){tl.fromTo(q(id),{rotation:0},{rotation:360*d/.8,duration:d,ease:"none",immediateRender:false},t)}
function grow(id,a,b,t,d){tl.fromTo(q(id),{scaleX:a},{scaleX:b,duration:d,ease:"power2.inOut",immediateRender:false},t)}
function unroll(id,t,d=.42){const el=q(id);tl.set(el,{visibility:"visible"},t);tl.fromTo(el,{scaleX:.12,scaleY:.35,opacity:0},{scaleX:1,scaleY:1,opacity:1,duration:d,ease:"back.out(1.35)",immediateRender:false},t);const k=el.firstElementChild;if(k)tl.fromTo(k,{opacity:0},{opacity:1,duration:.16,ease:"none",immediateRender:false},t+.14)}
function iris(id,ringId,x,y,t,d){const s=q(id),r=q(ringId),p={v:0};tl.fromTo(p,{v:0},{v:1,duration:d,ease:"power2.in",onUpdate(){const R=24+p.v*2050;if(p.v>=1){s.style.clipPath="none";r.style.opacity=0;return}s.style.clipPath=`circle(${R}px at ${x}px ${y}px)`;r.style.opacity=p.v>0?.95:0;r.style.left=x-R+"px";r.style.top=y-R+"px";r.style.width=r.style.height=2*R+"px"}},t)}
function wheel(id,n,times,gap,t0){const el=q(id),it=[...el.querySelectorAll(".it")],p={v:0};const draw=()=>it.forEach((x,i)=>{const k=i-p.v,a=Math.abs(k);gsap.set(x,{y:k*gap,scale:Math.max(.6,1-a*.1),opacity:a>2.4?0:Math.max(.08,1-a*.62)})});
 tl.fromTo(p,{v:0},{v:0,duration:.01,onUpdate:draw},t0);times.forEach((t,i)=>tl.to(p,{v:i+1,duration:.34,ease:"power3.inOut",onUpdate:draw},t))}
function draw(id,t,d,ease="power2.inOut"){const e=q(id),L=e.getTotalLength();tl.fromTo(e,{strokeDasharray:L,strokeDashoffset:L},{strokeDashoffset:0,duration:d,ease,immediateRender:true},t)}
function ride(id,path,t,d,ease="power2.inOut"){const e=q(id),P=q(path),L=P.getTotalLength(),p={v:0};tl.set(e,{opacity:1},t);tl.fromTo(p,{v:0},{v:1,duration:d,ease,onUpdate(){const c=P.getPointAtLength(L*p.v);e.setAttribute("cx",c.x);e.setAttribute("cy",c.y)}},t)}
function finish(end){tl.set({}, {}, end);window.__timelines=window.__timelines||{};window.__timelines.main=tl}
