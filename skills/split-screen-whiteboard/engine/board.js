// Board kit: every helper is a function of timeline time. Eases are power curves, nothing overshoots.
const OUT="power3.out", IO="power2.inOut";
const tl=gsap.timeline({paused:true});
// GSAP shifts the WHOLE timeline when anything is placed before 0, which slides every graphic off the voice. Refuse it.
["to","from","fromTo","set"].forEach(m=>{const f=tl[m].bind(tl);tl[m]=(...a)=>{const t=a[a.length-1];if(typeof t==="number"&&t<0)throw new Error("board kit: nothing may start before 0 (got "+t+")");return f(...a)}});
// parts arrive by rising a short way while they fade in (about 8 frames)
const rise=(q,t,o={})=>tl.fromTo(q,{y:o.y??46,opacity:0,rotation:o.r??0,scale:o.s??1},{y:0,opacity:1,rotation:o.r1??0,scale:1,duration:o.d??.5,ease:OUT,stagger:o.g??0,immediateRender:true},t);
const leave=(q,t,o={})=>tl.to(q,{y:o.y??-40,opacity:0,duration:o.d??.34,ease:"power2.in",stagger:o.g??0},t);
// a line draws itself (path needs pathLength=1)
const draw=(q,t,d=.45,g=0)=>tl.fromTo(q,{strokeDasharray:"1 1",strokeDashoffset:1},{strokeDashoffset:0,duration:d,ease:IO,stagger:g,immediateRender:true},t);
// a dot rides a path while the orange line draws behind it; the ring on the node closes as it lands
function light(i,t,d=.34){
  const p=document.querySelector("#hot"+i),dot=document.querySelector("#rd"+i),L=p.getTotalLength(),o={k:0};
  draw(p,t,d);
  tl.set(dot,{opacity:1},t).to(o,{k:1,duration:d,ease:IO,onUpdate(){const a=p.getPointAtLength(L*o.k);dot.setAttribute("cx",a.x);dot.setAttribute("cy",a.y)}},t).to(dot,{opacity:0,duration:.12},t+d-.04);
  tl.fromTo(`#c${i} .ring`,{opacity:0},{opacity:1,duration:.16},t+d-.1);
}
const calm=(i,t)=>{tl.to([`#c${i} .ring`,`#hot${i}`],{opacity:0,duration:.3},t);tl.fromTo(`#c${i} .tick`,{scale:0},{scale:1,duration:.32,ease:OUT,immediateRender:true},t);
  tl.fromTo(`#c${i} .tick path`,{strokeDasharray:"1 1",strokeDashoffset:1},{strokeDashoffset:0,duration:.22,immediateRender:true},t+.12)};
// typing, whole characters
const type=(q,t,d)=>{const e=document.querySelector(q),s=e.dataset.text,o={n:0};tl.to(o,{n:s.length,duration:d,ease:"none",onUpdate(){e.textContent=s.slice(0,Math.round(o.n))}},t)};
// a jump cut in the footage hides inside one eased push with a small defocus at its middle
const punch=(cut,to)=>{tl.to("#cam",{scale:to,duration:.5,ease:IO},cut-.25);
  tl.fromTo("#cam",{filter:"blur(0px)"},{filter:"blur(7px)",duration:.13,ease:"power1.in",immediateRender:false},cut-.13).to("#cam",{filter:"blur(0px)",duration:.2,ease:"power1.out"},cut)};
// captions swap exactly on a finished 29.97 frame, so two groups are never blended together
const fr=t=>Math.max(0,Math.round(t*30000/1001)*1001/30000-.0005);
const caps=()=>{const C=[...document.querySelectorAll(".cap")];C.forEach((c,i)=>{const n=C[i+1],e=+c.dataset.e,s=n?+n.dataset.s:9e9;tl.set(c,{opacity:1},fr(+c.dataset.s));tl.set(c,{opacity:0},fr(Math.abs(s-e)<.12?s:e))})};
// times are written as at("take", seconds inside that take), so every version shares one body
// d is in seconds of the take as first cut; trimmed heads and the speed-up are worked out here
const at=(k,d=0)=>+(S[k][0]+(d<=0?d:Math.max(0,d-HEAD[k]))/SP).toFixed(4);
const IN={immediateRender:true};
const fade=(q,t,d=.3,o=1)=>tl.fromTo(q,{opacity:0},{opacity:o,duration:d,ease:"power1.out",...IN},t);
const clear=(q,t)=>tl.to(q,{y:-56,opacity:0,duration:.26,ease:"power2.in"},t);
const ringOn=(q,t,g=0)=>tl.fromTo(q,{opacity:0},{opacity:1,duration:.18,stagger:g,...IN},t);
const tickOn=(q,t,g=0)=>{tl.fromTo(q,{scale:0},{scale:1,duration:.32,ease:OUT,stagger:g,...IN},t);tl.fromTo(q+" path",{strokeDasharray:"1 1",strokeDashoffset:1},{strokeDashoffset:0,duration:.22,stagger:g,...IN},t+.12)};
const word=(q,t)=>tl.fromTo(q,{y:26,opacity:0},{y:0,opacity:1,duration:.22,ease:OUT,...IN},t);
const wordsOff=(q,t)=>tl.to(q,{y:-20,opacity:0,duration:.18,ease:"power2.in"},t);

// ---------- the speaker: split sits lower and a little tighter; full frame is the whole plate ----------
const UPY=0, FULL=1;
gsap.set("#cam",DOWN);
const covered=[],full=[];
function lift(t,content){ // board leaves, the speaker takes the frame
  tl.to("#board",{y:-972,duration:.7,ease:IO},t).to("#cam",{y:UPY,scale:FULL,duration:.7,ease:IO},t);
  tl.to(content+",#board .cap",{filter:"blur(7px)",duration:.28,ease:"power1.in"},t+.06); covered.push([t,t+.7]); full.push(t+.7); }
function lower(t,content){ tl.set(content+",#board .cap",{filter:"blur(0px)"},t-.02);
  tl.to("#board",{y:0,duration:.7,ease:IO},t).to("#cam",{y:DOWN.y,scale:DOWN.scale,duration:.7,ease:IO},t); covered.push([t,t+.7]); full.push(t); }

// a number that counts up: it changes only on whole finished frames (every other one), or motion blur mixes two numbers
const count=(q,to,t,steps=22,round=100)=>{for(let i=0;i<=steps;i++){const u=1-Math.pow(1-i/steps,2),v=i===steps?to:Math.round(to*u/round)*round;tl.set(q,{textContent:v.toLocaleString("en-US")},fr(t+i*2*1001/30000));}};
// call order: kit, the reel's scenes.js, then finish()
function finish(){
  // jump cuts in the footage: each hides in one small eased push; the ones under a layout move need nothing
  let tight=false; Object.values(S).forEach(([t])=>{ if(t===0||covered.some(([a,b])=>t>a-.05&&t<b-.1))return;
    if(full.some((a,i)=>i%2===0&&t>=a-.1&&t<(full[i+1]??END)))return punch(+t.toFixed(4),1.05);
    tight=!tight; punch(+t.toFixed(4),DOWN.scale*(tight?1.07:1)); });
  caps();
  // the loop burn: screen blend cannot be seen on the white board, so a plain copy covers its brightest frames
  if(LOOP){ const f=1001/30000; tl.fromTo("#lon",{opacity:.92},{opacity:0,duration:4*f,ease:"none",...IN},0); tl.fromTo("#lcn",{opacity:0},{opacity:1,duration:4*f,ease:"none",...IN},END-5*f); }
  window.__timelines=window.__timelines||{}; window.__timelines["main"]=tl;
}
