// Motion for the gradient backdrop reel. Times are film seconds. Everything lands fast and then holds still:
// moves are 0.13-0.42 s, expo out, and get their smear from the 240 fps render, not from CSS blur.
const tl=gsap.timeline({paused:true}),$=s=>document.querySelector(s),$$=s=>[...document.querySelectorAll(s)],Fr=1001/30000;
const both=["#plate","#head"];
const pose=(v,k=1)=>({x:540-(540-v.x)*k-(k-1)*0,y:v.py-(v.py-v.y)*k,scale:v.s*k});         // k = extra zoom about the face
let at={x:540,y:480,s:1};                                                                 // where the canvas camera was last sent
const blur=(q,f,x,y)=>{$("#"+f+"b").setAttribute("stdDeviation",`${x.toFixed(2)} ${y.toFixed(2)}`);$(q).style.filter=x+y>1?`url(#${f})`:"none"};
const K={
 view(t,name,how,till){ // the speaker's two sizes: room and stage. how: cut (settles from a small push) or pull (big push that settles)
  const v=VIEW[name],on=name==="stage"?1:0,k={cut:1.045,pull:1.30,still:1}[how];
  tl.set("#stage",{opacity:on},t).set("#shade",{opacity:on},t);
  tl.set(both,pose(v,k),t);tl.to(both,{...pose(v,1),duration:how==="pull"?.42:.3,ease:"expo.out"},t);
  if(till-t>1)tl.to(both,{...pose(v,1.022),duration:till-t-.45,ease:"none"},t+.45)},
 swap(t,from,name,till,join,d){ // room <-> stage without a cut: the board comes down behind the speaker (or lifts away) on its soft foot while the size glides over
  const v=VIEW[name],on=name==="stage",a=t-d/2,E="power3.inOut",H=-1840,o={p:0},P=gsap.parseEase(E);
  tl.to(both,{...pose(v,1),duration:d,ease:E},a).to("#shade",{opacity:on?1:0,duration:d,ease:"none"},a);
  if(on)tl.set("#stage",{opacity:1,y:H},a).to("#stage",{y:0,duration:d,ease:E},a);else tl.to("#stage",{y:H,duration:d,ease:E},a).set("#stage",{opacity:0},a+d);
  tl.fromTo(o,{p:0},{p:1,duration:d,ease:"none",onUpdate(){const q=o.p,b=q>0&&q<1?-H*(P(Math.min(1,q+.01))-P(Math.max(0,q-.01)))/.02/d/240*.42:0;blur("#lens","smear",0,b)}},a);
  if(join)K.whip(t,on?1:-1);
  if(till-t-d>.7)tl.to(both,{...pose(v,1.022),duration:till-t-d,ease:"none"},a+d)},
 whip(t,dir,h=.2,A=130,B=78){ // the footage jumps here: the whole picture runs the way the board runs, so fast that the jump is inside the smear
  const o={u:-1};tl.fromTo(o,{u:-1},{u:1,duration:2*h,ease:"none",onUpdate(){const u=o.u,k=1-Math.abs(u),y=(u<0?1:-1)*dir*A*k*k*k;
   gsap.set("#scene",{y,scale:1+2.1*Math.abs(y)/1920,transformOrigin:"50% 50%"});blur("#scene","smearA",0,B*k*k)}},t-h)},
 peel(t,d=.5){ // the paper is pulled up off the picture
  const o={p:0},P=gsap.parseEase("power3.inOut"),a=t-d/2;tl.to("#card",{y:-2300,duration:d,ease:"power3.inOut"},a).set("#card",{opacity:0},a+d);
  tl.fromTo(o,{p:0},{p:1,duration:d,ease:"none",onUpdate(){const q=o.p,b=q>0&&q<1?2300*(P(Math.min(1,q+.01))-P(Math.max(0,q-.01)))/.02/d/240*.6:0;blur("#card","smearC",0,b)}},a)},
 leave(q,t,dy=-46,d=.16){tl.to(q,{y:dy,opacity:0,duration:d,ease:"power2.in"},t-d)},
 cam(t,x,y,z,d,tilt){ // the whip: one hard push across the canvas, a small roll that straightens as it lands
  const p={x:540-x*z,y:FY-y*z,scale:z};
  const a=at;at={x,y,s:z};if(!d)return tl.set("#world",{...p,rotation:0},t);
  const m=(a.s+z)/2,dx=Math.abs(x-a.x)*m,dy=Math.abs(y-a.y)*m,E=gsap.parseEase("expo.inOut"),o={p:0}; // fills the gaps between the 240 fps samples, along the move only
  tl.to(o,{p:1,duration:d,ease:"none",onUpdate(){const q=o.p,v=q>0&&q<1?(E(Math.min(1,q+.01))-E(Math.max(0,q-.01)))/.02/d/240*.42:0,bx=dx*v,by=dy*v;blur("#lens","smear",bx,by)}},t-d*.6);
  tl.to("#world",{...p,duration:d,ease:"expo.inOut"},t-d*.6);
  if(tilt)tl.to("#world",{rotation:tilt,duration:d*.45,ease:"power2.in"},t-d*.6).to("#world",{rotation:0,duration:d*.75,ease:"expo.out"},t-d*.15)},
 drift(t,x,y,z,d){at={x,y,s:z};tl.to("#world",{x:540-x*z,y:FY-y*z,scale:z,duration:d,ease:"none"},t)},
 slam(q,t,o=1.1){tl.set(q,{opacity:1},t).fromTo(q,{scale:o,transformOrigin:"50% 50%"},{scale:1,duration:.4,ease:"expo.out",immediateRender:false},t)},
 slide(q,t,dx,dy,d=.17){tl.fromTo(q,{x:dx,y:dy,opacity:0},{x:0,y:0,opacity:1,duration:d,ease:"power3.out",immediateRender:false},t)},
 drop(q,t,dy=-430){tl.set(q,{opacity:1},t).fromTo(q,{y:dy},{y:0,duration:.24,ease:"expo.out",immediateRender:false},t)},
 lift(q,t,dy=-430){tl.to(q,{y:dy,duration:.13,ease:"power3.in"},t-.13).set(q,{opacity:0},t)},
 hide(q,t){tl.set(q,{opacity:0},t)},
 move(q,t,dx,dy,d=.5,e="power2.inOut"){tl.to(q,{x:dx,y:dy,duration:d,ease:e},t)},
 fade(q,t,to=1,d=.13){tl.to(q,{opacity:to,duration:d,ease:"power1.out"},t)},
 ink(q,t,d=.36){$$(q+" path").forEach(p=>{const P=JSON.parse(p.dataset.pen),n=P.length-1,o={u:0};       // the outline of the stroke so far, round at both ends
  const put=()=>{if(o.u<=0)return p.setAttribute("d","");const m=Math.max(2,Math.round(o.u*n)),L=[],R=[];
   for(let i=0;i<=m;i++){const [x,y,r]=P[i],a=P[Math.max(0,i-1)],b=P[Math.min(n,i+1)],l=Math.hypot(b[0]-a[0],b[1]-a[1])||1,nx=-(b[1]-a[1])/l*r,ny=(b[0]-a[0])/l*r;L.push((x+nx).toFixed(1)+" "+(y+ny).toFixed(1));R.push((x-nx).toFixed(1)+" "+(y-ny).toFixed(1))}
   const e=P[m][2],s=P[0][2];p.setAttribute("d","M"+L.join("L")+`A${e} ${e} 0 0 0 `+R.reverse().join("L")+`A${s} ${s} 0 0 0 ${L[0]}Z`)};
  put();tl.to(o,{u:1,duration:d,ease:"power1.inOut",onUpdate:put},t)})},
 fan(id,t0,t1,n){const c=$$(id+" .fcard"),R=FANR; // opens like a hand of cards from the right, closes to the left
  const a=i=>90-180*i/(n-1),set=(i,r)=>`rotate(${r}deg) translateY(${-R}px)`;
  c.forEach((e,i)=>{const o={r:92};const put=()=>{e.style.transform=set(i,o.r)};put();
   tl.set(e,{opacity:1},t0+(n-1-i>n-3?0:.03));
   tl.to(o,{r:a(i),duration:.95,ease:"expo.out",onUpdate:put},t0+.02);
   tl.to(o,{r:-90,duration:.36,ease:"power3.inOut",onUpdate:put},t1-.2);
   tl.to(e,{opacity:0,duration:.12},t1+.14)})},
 orbit(q,t,x,y,r){ // an app tile swings up from behind the shoulder and stops behind the head
  const o={a:88,s:.35};const e=$(q),put=()=>{const g=(o.a-90)*Math.PI/180;e.style.transform=`translate(${x+Math.cos(g)*r}px,${y+Math.sin(g)*r}px) rotate(${o.a}deg) scale(${o.s})`};put();
  tl.set(e,{opacity:1},t).to(o,{s:1,duration:.2,ease:"power2.out",onUpdate:put},t).to(o,{a:0,duration:.72,ease:"expo.out",onUpdate:put},t)},
 tuck(q,t,x,y,r,d=.22){ // and drops back behind the head when it is done
  const o={p:0},e=$(q);tl.to(o,{p:1,duration:d,ease:"power2.in",onUpdate(){if(o.p>0)e.style.transform=`translate(${x}px,${y-r*(1-o.p)}px) rotate(0deg) scale(${1-.45*o.p})`}},t-d).set(e,{opacity:0},t)},
 card(z){ // opener: small lockup, jump to size, then the camera dives to one corner
  tl.set("#card",{opacity:1},0).set("#cardcam",{x:540*(1-.42),y:FC*(1-.42),scale:.42},0);
  tl.to("#cardcam",{x:0,y:0,scale:1,duration:.42,ease:"expo.out"},z.up).to("#cardcam",{x:540*(-.035),y:FC*(-.035),scale:1.035,duration:Math.max(.05,z.dive-z.up-.42),ease:"none"},z.up+.42);
  tl.to("#cardcam",{x:540-z.x*z.k,y:z.sy-z.y*z.k,scale:z.k,duration:.34,ease:"expo.out"},z.dive).fromTo("#cardcam",{rotation:0},{rotation:-3.5,duration:.08,ease:"power2.out",immediateRender:false},z.dive).to("#cardcam",{rotation:0,duration:.26,ease:"expo.out"},z.dive+.08);
  tl.fromTo("#paper",{scale:2.35},{scale:1.35,duration:.42,ease:"expo.out",immediateRender:true},z.up);
  K.peel(z.out)},
 type(q,t,d){const e=$(q),s=e.dataset.text;const o={n:0},put=()=>{e.textContent=s.slice(0,Math.round(o.n))};put();tl.to(o,{n:s.length,duration:d,ease:"none",onUpdate:put},t)},
 cursor(q,t,x,y,d=.4){tl.to(q,{x,y,duration:d,ease:"power2.inOut"},t-d)},
};
