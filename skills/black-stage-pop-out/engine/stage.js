// Black stage kit. The speaker, the window and the cut-out are a pure function of time; graphics are tweens on one paused timeline.
const OUT="power3.out",IO="power2.inOut",IN={immediateRender:true},$=(q,r=document)=>[...r.querySelectorAll(q)];
const tl=gsap.timeline({paused:true});
["to","from","fromTo","set"].forEach(m=>{const f=tl[m].bind(tl);tl[m]=(...a)=>{const t=a[a.length-1];if(typeof t==="number"&&t<0)throw new Error("stage kit: nothing may start before 0 (got "+t+")");return f(...a)}});
// at("take", seconds inside the take as reel.json cuts it) -> finished seconds
const at=(k,d=0)=>+Math.max(0,S[k][0]+(d<=0?d:Math.max(0,d-HEAD[k]))/SP).toFixed(4);
// swaps land on a whole finished frame, so motion blur never mixes two states
const fr=t=>Math.max(0,Math.round(t*30000/1001)*1001/30000-.0005);

// ---------- the speaker ----------
const WIN={s:.475,y:1424,top:1328},BIG={s:1,y:836},OPEN=.5;   // size, where the face sits, where the window starts
const FX=1176,FY=FACE,lerp=(a,b,k)=>a+(b-a)*k,io=k=>{k=Math.min(1,Math.max(0,k));return k<.5?4*k*k*k:1-Math.pow(-2*k+2,3)/2};
const openness=t=>{for(const[a,b]of CLOSE)if(t>=a&&t<=b+OPEN)return t<b?io((t-a)/OPEN):1-io((t-b)/OPEN);return 0};
const CUTS=Object.values(S).map(x=>x[0]).filter(t=>t>.2);
// the caption rides above the head: one height for the whole window, its own height in each close-up
const TK=Object.keys(S),LOW=Math.min(...Object.values(CAP)),above=(t,k)=>{let v=CAP[TK[0]];TK.forEach((q,i)=>{if(i&&t>S[q][0]-.15)v=lerp(v,CAP[q],io((t-S[q][0]+.15)/.3))});return lerp(LOW,v,k)};
const el={w:document.querySelector("#win"),p:$(".plate"),pop:document.querySelector("#pop"),c:document.querySelector("#caps"),st:document.querySelector("#stage")};
function speaker(t){
  const k=openness(t);
  // jump cuts in the footage hide in one small eased push; a close-up also creeps in the whole time
  let z=1;CUTS.forEach((c,i)=>{const to=i%2?1:1.055,from=i%2?1.055:1;if(t>c-.15)z=lerp(from,to,io((t-c+.15)/.3))});
  let creep=0;for(const[a,b]of CLOSE)if(t>a&&t<b+OPEN)creep=.05*Math.min(1,(t-a)/Math.max(1.5,Math.min(b,END)-a));
  const s=Math.exp(lerp(Math.log(WIN.s),Math.log(BIG.s),k))*z*(1+creep*k),y=lerp(WIN.y,BIG.y,k);
  const near=CUTS.reduce((m,c)=>Math.max(m,1-Math.abs(t-c)/.1),0),bl=near>0?near*lerp(3,8,k):0;
  const m=`translate(${(540-FX*s).toFixed(3)}px,${(y-FY*s).toFixed(3)}px) scale(${s.toFixed(5)})`;
  el.p.forEach(e=>{e.style.transform=m;e.style.filter=bl>.05?`blur(${(bl/s).toFixed(2)}px)`:"none"});
  el.w.style.clipPath=`inset(${(WIN.top*(1-k)).toFixed(2)}px ${(71*(1-k)).toFixed(2)}px 0px ${(71*(1-k)).toFixed(2)}px round ${(42*(1-k)).toFixed(1)}px ${(42*(1-k)).toFixed(1)}px 0px 0px)`;
  el.pop.style.opacity=k<.55?1:0; el.st.style.opacity=k>.9999?0:1;   // nothing on the stage shows behind a full close-up
  el.c.style.transform=`translateY(${Math.max(lerp(0,200,k),y+(above(t,k)-FY)*s-lerp(74,86,k)).toFixed(2)}px)`;
}

// ---------- arriving and leaving ----------
// the signature: a graphic flickers up out of the black over eight frames, then holds
const FL=[.42,.6,.28,.72,.5,.34,.9,1];
const flick=(q,t,o={})=>{const f=1001/30000;tl.set(q,{opacity:0},0);FL.forEach((v,i)=>tl.set(q,{opacity:v*(o.o??1)},fr(t+i*f)));};
const rise=(q,t,o={})=>tl.fromTo(q,{y:o.y??46,opacity:0,scale:o.s??1,rotation:o.r??0},{y:0,opacity:1,scale:1,rotation:0,duration:o.d??.5,ease:OUT,stagger:o.g??0,...IN},t);
const pop=(q,t,o={})=>tl.fromTo(q,{scale:o.s??.6,opacity:0},{scale:1,opacity:1,duration:o.d??.42,ease:OUT,stagger:o.g??0,...IN},t);
const fade=(q,t,d=.3,o=1)=>tl.fromTo(q,{opacity:0},{opacity:o,duration:d,ease:"power1.out",...IN},t);
const out=(q,t,d=.2)=>tl.to(q,{opacity:0,duration:d,ease:"power1.in"},t);
const draw=(q,t,d=.45,g=0)=>tl.fromTo(q,{strokeDasharray:"1 1",strokeDashoffset:1},{strokeDashoffset:0,duration:d,ease:IO,stagger:g,...IN},t);
const type=(q,t,d)=>{const e=document.querySelector(q),s=e.dataset.text,o={n:0};tl.to(o,{n:s.length,duration:d,ease:"none",onUpdate(){e.textContent=s.slice(0,Math.round(o.n))}},t)};
const count=(q,to,t,d=.9,fmt=v=>v.toLocaleString("en-US"))=>{const n=Math.round(d*15);for(let i=0;i<=n;i++){const u=1-Math.pow(1-i/n,2.2);tl.set(q,{textContent:fmt(to*u)},fr(t+i*2*1001/30000));}};
// a scene lives from t0 to t1. Its world floats up the whole time, and `cam` moves it: cam("#s1",t,{x,y,scale},d)
function scene(id,t0,t1,o={}){
  if(o.first){tl.set(id,{opacity:1},0)}else flick(id,t0);
  if(t1<END){tl.to(id,{opacity:0,duration:.14,ease:"power1.in"},t1-.14)}
  const w=document.createElement("div");w.className="world";const h=document.querySelector(id),f=document.createElement("div");f.className="world";f.append(...h.childNodes);w.append(f);const g=document.createElement("div");g.className="fit";g.append(w);h.append(g);
  $(".title",f).forEach(x=>h.append(x)); $(".free",f).forEach(x=>w.append(x)); // the title stands still; .free parts drift but do not ride the camera
  tl.fromTo(w,{y:o.y??24},{y:-(o.y??24),duration:Math.min(t1,END)-t0+.2,ease:"none",...IN},t0); f.classList.add("cam");
}
const cam=(id,t,to,d=.8,e="power3.inOut")=>tl.to(id+" .cam",{...to,duration:d,ease:e},t);
// letters fade in left to right while the line or bar runs under them
function letters(q,t,o={}){
  const L=document.querySelector(q),C=$(".c",L),d=o.d??Math.min(.9,.03*C.length+.15);
  if(o.still)return; C.forEach((c,i)=>tl.fromTo(c,{opacity:0},{opacity:1,duration:.2,ease:"none",...IN},t+d*i/C.length));
  $(".m",L).forEach(m=>tl.fromTo(m,{scaleX:0},{scaleX:1,duration:d,ease:"power2.inOut",...IN},t+d*.22));
}
const bar=(q,t,d=.4)=>tl.fromTo(q+" .m",{scaleX:0},{scaleX:1,duration:d,ease:"power2.inOut",...IN},t);
// loose rays that breathe and turn slowly round Claude's tile
function rays(id,t0,t1){
  tl.fromTo(id+" .spin",{rotation:-14,svgOrigin:"0 0"},{rotation:26,duration:t1-t0,ease:"none",...IN},t0);
  $(id+" .ray").forEach((r,i)=>{const n=Math.ceil((t1-t0)/.5),b=+r.getAttribute("height"),y=+r.getAttribute("y");for(let k=0;k<n;k++){const u=((i*7+k*5)%9)/9*.34;tl.to(r,{attr:{height:b*(1-u),y:y+b*u},duration:.5,ease:"sine.inOut"},t0+k*.5)}});
}
// the condensed italic takes the room it looks like it takes
document.fonts.ready.then(()=>0);
const squeeze=()=>$(".lock i").forEach(i=>{i.style.marginRight=(-.24*i.offsetWidth+.02*parseFloat(getComputedStyle(i).fontSize)).toFixed(2)+"px"});
const caps=()=>{const C=$(".cap");C.forEach((c,i)=>{const n=C[i+1],e=+c.dataset.e,s=n?+n.dataset.s:9e9;tl.set(c,{opacity:1},fr(+c.dataset.s));tl.set(c,{opacity:0},fr(Math.abs(s-e)<.12?s:e))})};
function finish(){
  squeeze();document.fonts.ready.then(squeeze); caps();
  tl.fromTo("#tex",{x:-22,y:26},{x:22,y:-26,duration:END,ease:"none",...IN},0);
  const o={t:0};tl.to(o,{t:END,duration:END,ease:"none",onUpdate:()=>speaker(o.t)},0); speaker(0);
  window.__timelines=window.__timelines||{};window.__timelines["main"]=tl;
}
