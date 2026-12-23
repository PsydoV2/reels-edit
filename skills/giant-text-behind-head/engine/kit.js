// Motion kit. Every helper is a function of timeline time; frame-exact things sit on finished 29.97 frames via fr().
const F=1001/30000, tl=gsap.timeline({paused:true}), IN={immediateRender:true};
["to","from","fromTo","set"].forEach(m=>{const f=tl[m].bind(tl);tl[m]=(...a)=>{const t=a[a.length-1];if(typeof t!=="number"||t<0)throw new Error("motion kit: bad time "+t+" for "+a[0]);return f(...a)}});
const fr=(t,k=0)=>Math.max(0,(Math.round(t/F)+k)*F-.0005);
const on=(q,t)=>tl.set(q,{opacity:1},fr(t)), off=(q,t)=>tl.set(q,{opacity:0},fr(t));
// states that last whole frames: [[frame offset, value], ...]
const steps=(q,prop,t,list)=>list.forEach(([k,v])=>tl.set(q,{[prop]:v},fr(t,k)));

// ---- camera on the speaker. Both layers (room, cutout) move as one, so the headline between them never slips.
const cam=(t0,s0,t1,s1,ease="sine.inOut")=>{tl.set(".cam",{scale:s0},fr(t0)).to(".cam",{scale:s1,duration:t1-t0-F,ease},fr(t0)+.001)};
const dim=(t,v,d=.3)=>tl.to("#dim",{opacity:v,duration:d,ease:"power1.out"},t);

// ---- type
// words fall in from above, dip under the line, then ease back up to it
const drop=(q,times)=>times.forEach((t,i)=>{const w=`${q} .w:nth-of-type(${i+1})`;t=fr(t);
  tl.fromTo(w,{y:-36,opacity:0},{y:12,opacity:1,duration:4*F,ease:"power2.out",...IN},t).to(w,{y:0,duration:.5,ease:"sine.inOut"},t+4*F)});
// a sign flickering on: two frames of the italic twin, one frame of nothing, then the real thing
const flick=(real,twin,t,first=0)=>{if(first)steps(real,"opacity",t,[[0,1],[first,0]]);steps(twin,"opacity",t,[[first,1],[first+2,0]]);steps(real,"opacity",t,[[first+3,1]])};
// headline rows arriving from opposite sides
const slide=(q,t,d=130)=>[0,1,2].forEach(i=>{const r=`${q} .r${i}`;if(document.querySelector(r))tl.fromTo(r,{x:i%2?-d:d},{x:0,duration:.86,ease:"power3.out",...IN},fr(t))});
const smear=(q,t,b=9,d=.14)=>tl.fromTo(q,{filter:`blur(${b}px)`},{filter:"blur(0px)",duration:d,ease:"power1.out",immediateRender:false},fr(t)).set(q,{filter:"none"},fr(t)+d+.002);
const glow=(q,t,d=.34)=>{tl.fromTo(q+" .face",{attr:{fill:"#45dcf6"}},{attr:{fill:"#ffffff"},duration:d,ease:"power1.in",...IN},fr(t));
  tl.fromTo(q,{filter:"drop-shadow(0px 0px 16px rgba(25,227,224,1)) drop-shadow(0px 0px 58px rgba(25,227,224,.9))"},{filter:"drop-shadow(0px 0px 6px rgba(25,227,224,0)) drop-shadow(0px 0px 20px rgba(25,227,224,0))",duration:d*1.5,ease:"power2.out",immediateRender:false},fr(t)).set(q,{filter:"none"},fr(t)+d*1.5+.002)};
// a red front runs through the type and leaves it white
const wipe=(id,t,d=.5)=>document.getElementById(id).querySelectorAll("stop").forEach(s=>tl.fromTo(s,{attr:{offset:+s.dataset.a}},{attr:{offset:+s.dataset.b},duration:d,ease:"power1.out",...IN},fr(t)));
const cells=(id,t,d=.36)=>document.getElementById(id).querySelectorAll("rect").forEach(r=>tl.fromTo(r,{attr:{height:0}},{attr:{height:+r.dataset.h},duration:d,ease:`steps(${Math.round(r.dataset.h/40)})`,...IN},fr(t)+ +r.dataset.g*F));
const goo=(id,t)=>document.getElementById(id).querySelectorAll("circle").forEach(c=>tl.fromTo(c,{attr:{r:0}},{attr:{r:+c.dataset.r},duration:.2,ease:"power1.inOut",...IN},fr(t)+ +c.dataset.g*.2));

// ---- small things
const burstIn=(q,t,s=1.26)=>{on(q,t);tl.fromTo(q,{scale:s,filter:"brightness(3) blur(5px)"},{scale:1,filter:"brightness(1) blur(0px)",duration:5*F,ease:"power2.out",immediateRender:false},fr(t)).set(q,{filter:"none"},fr(t,5)+.004)};
const softIn=(q,t,r=0)=>{on(q,t);tl.fromTo(q,{scale:1.16,opacity:0,rotation:r-5,filter:"blur(6px)"},{scale:1,opacity:1,rotation:r,filter:"blur(0px)",duration:6*F,ease:"power2.out",immediateRender:false},fr(t))};
const dragIn=(q,t,d=1)=>{on(q,t);tl.fromTo(q,{x:420*d,y:22,opacity:0,filter:"blur(7px)"},{x:26*d,y:8,opacity:1,filter:"blur(0px)",duration:.3,ease:"power2.out",immediateRender:false},fr(t)).to(q,{x:0,y:0,duration:.34,ease:"sine.inOut"},fr(t)+.42);
  tl.fromTo(q,{filter:"brightness(1)"},{filter:"brightness(1.9)",duration:F,immediateRender:false},fr(t)+.78).to(q,{filter:"brightness(1)",duration:4*F},fr(t)+.78+F).to(q+" .hand",{opacity:0,duration:.1},fr(t)+1.2)};
const count=(q,list,t,every=1)=>list.forEach((v,i)=>tl.set(q,{textContent:v},fr(t,i*every)));
const type=(q,t,d)=>{const e=document.querySelector(q),s=e.dataset.text,n=s.length;for(let i=0;i<=n;i++)tl.set(q,{textContent:s.slice(0,i)},fr(t+d*i/n))};
const show=(q,a,b)=>{on(q,a);off(q,b)};

// ---- changes between scenes
const blurCut=t=>{tl.fromTo("#stage",{filter:"blur(0px)"},{filter:"blur(9px)",duration:3*F,ease:"power2.in",immediateRender:false},fr(t,-3)).fromTo("#stage",{filter:"blur(26px)"},{filter:"blur(0px)",duration:5*F,ease:"power2.out",immediateRender:false},fr(t)).set("#stage",{filter:"none"},fr(t,5)+.004)};
const lineCut=(t,dir="v")=>{steps(dir==="v"?".lv":".lh","opacity",t,[[-2,.05],[-1,.11],[0,.66],[1,.31],[2,.13],[3,.04],[4,0]]);
  tl.fromTo("#stage",{filter:"blur(9px)"},{filter:"blur(0px)",duration:3*F,ease:"power1.out",immediateRender:false},fr(t)).set("#stage",{filter:"none"},fr(t,3)+.004)};
const flashCut=t=>steps("#stage","filter",t,[[-1,"url(#pix)"],[0,"invert(1) brightness(1.5) contrast(1.25) blur(5px)"],[1,"grayscale(1) brightness(1.7) contrast(1.6) blur(5px)"],[2,"invert(1) brightness(1.9) contrast(1.2) blur(9px)"],[3,"none"]])||steps(".tint.cy","opacity",t,[[0,.30],[1,.62],[2,.18],[3,0]]);
// the speaker's whole frame shrinks into a shape: a circle in the middle, or a rounded tile. o:{cx,cy} where it lands, {w,h,r} its size on screen, scale, fx/fy the face
const shrink=(t,o,d=.62)=>{const s=o.scale,W=o.w/s,H=o.h/s,L=o.fx-W/2,T=o.fy-H*(o.fv??.5),R=1080-L-W,B=1920-T-H,c=(a,b,c1,d1,r)=>`inset(${a}px ${b}px ${c1}px ${d1}px round ${r}px)`;
  const x=o.cx-(540+(L+W/2-540)*s), y=o.cy-(960+(T+H/2-960)*s);
  tl.fromTo("#person",{clipPath:c(0,0,0,0,0),scale:1,x:0,y:0},{clipPath:c(T,R,B,L,o.r/s),scale:s,x,y,duration:d,ease:"power3.out",immediateRender:false},fr(t));
  tl.fromTo("#person",{filter:"blur(0px)"},{filter:"blur(5px)",duration:3*F,immediateRender:false},fr(t)).to("#person",{filter:"blur(0px)",duration:.3},fr(t,3)).set("#person",{filter:"none"},fr(t,3)+.31)};
const unshrink=t=>tl.set("#person",{clipPath:"none",scale:1,x:0,y:0},fr(t));
const finish=()=>{window.__timelines=window.__timelines||{};window.__timelines["main"]=tl};
