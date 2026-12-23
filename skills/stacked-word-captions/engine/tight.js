// The motion kit. G = word groups, CAMS = camera moves, JOINS = buffered cuts, all worked out by tight.py in seconds.
const F=1001/30000, tl=gsap.timeline({paused:true});
// a swap must sit exactly on a finished frame or motion blur mixes two words
const fr=t=>Math.max(0,Math.round(t/F)*F-.0005);
function bez(x1,y1,x2,y2){return x=>{if(x<=0)return 0;if(x>=1)return 1;let a=0,b=1,t=.5;for(let i=0;i<32;i++){t=(a+b)/2;(3*(1-t)*(1-t)*t*x1+3*(1-t)*t*t*x2+t*t*t)<x?a=t:b=t}return 3*(1-t)*(1-t)*t*y1+3*(1-t)*t*t*y2+t*t*t}}
// ---- camera: one curve per shot
const CURVE={pull:bez(.113,.508,0,1),punch:bez(.317,.038,0,1),push:bez(.331,.06,.086,1),drift:x=>x};
gsap.set("#cam",{scale:CAMS[0].from});
// written as one function of time, so a move that runs past its shot is simply cut off there
const cam={t:0};
const camAt=t=>{let c=CAMS[0];for(const q of CAMS)if(t>=q.a-1e-4)c=q;const x=Math.min(1,Math.max(0,(t-c.s)/c.d));return (c.from+(c.to-c.from)*CURVE[c.k](x))*(1+c.creep*(Math.min(t,c.s)-c.a))};
tl.to(cam,{t:END,duration:END,ease:"none",onUpdate(){gsap.set("#cam",{scale:camAt(cam.t)})}},0);
// ---- buffered cuts: a short defocus that peaks on the cut. The words stay sharp
for(const [t,out,inn,px] of JOINS){
  tl.fromTo(".foot",{filter:"blur(0px)"},{filter:`blur(${px}px)`,duration:out,ease:"power2.in",immediateRender:false},t-out);
  tl.fromTo(".foot",{filter:`blur(${px}px)`},{filter:"blur(0px)",duration:inn,ease:"power2.out",immediateRender:false},t+.0002);
}
// ---- words
const SLIDE=bez(.08,.85,.25,1), STROBE=[.82,.72,1,1,.28,.62,.95,.8,.92,.85];
G.forEach((g,i)=>{const id="#g"+i;
  tl.set(id,{visibility:"visible"},fr(g.a)); tl.set(id,{visibility:"hidden"},fr(g.b));
  if(g.kind==="stack")g.lines.forEach((l,j)=>{const q=`#g${i}w${j}`;
    tl.fromTo(q,{y:g.dist},{y:0,duration:Math.max(.8,Math.min(2,1.5*(g.b-l))),ease:SLIDE,immediateRender:true},l);
    tl.fromTo(q,{opacity:0},{opacity:1,duration:7*F,ease:"none",immediateRender:true},l)});
  if(g.strobe)STROBE.forEach((o,k)=>tl.set(id,{opacity:o},fr(g.b-(STROBE.length-k)*F)));
});
SHADE.forEach(([id,a,b])=>{tl.set(id,{opacity:1},fr(a));tl.set(id,{opacity:0},fr(b))});
window.__timelines=window.__timelines||{}; window.__timelines["main"]=tl;
