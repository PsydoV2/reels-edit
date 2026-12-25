// Motion for the made-up bakery reel. Times are at("take", seconds inside the take).
const E=(k,d)=>at(k,d);
// ---------- hook ----------
scene("#a",0,E("d2",.25),{first:true}); letters("#aT",.02,{d:1.0});
rays("#aB",0,2.6);
{ // five shorts swing round Claude, then fall in and become the wall
  const o={r:0,a:0},n=5; const lay=()=>$(".orb").forEach((e,i)=>{const g=(i/n)*Math.PI*2-1.2+o.a;e.style.transform=`translate(${(Math.cos(g)*330*o.r).toFixed(2)}px,${(Math.sin(g)*252*o.r).toFixed(2)}px) scale(${(.35+.65*o.r).toFixed(3)})`});
  lay(); tl.to(o,{r:1,duration:.7,ease:"power3.out",onUpdate:lay},E("d1",.62)).to(o,{r:0,duration:.34,ease:"power2.in",onUpdate:lay},E("d1",1.9)); tl.to(o,{a:1.5,duration:1.9,ease:"none",onUpdate:lay},E("d1",.62));
  fade(".orb",E("d1",.62),.16); out(".orb",E("d1",2.12),.14); draw("#ring",E("d1",.7),.7); out("#ring",E("d1",1.8),.2);
  tl.to("#aB",{scale:.78,duration:.6,ease:OUT},E("d1",.62)).to("#aB",{scale:.2,opacity:0,duration:.3,ease:"power2.in"},E("d1",2.0));
}
flick("#wall",E("d1",2.2)); tl.fromTo("#wall",{scale:.86},{scale:1,duration:1.5,ease:OUT,...IN},E("d1",2.2)); tl.set("#dim",{opacity:0},0); tl.to("#dim",{opacity:.8,duration:.25},E("d1",3.5)); out("#wall",E("d1",3.72),.2);
tl.fromTo("#ph",{scale:.13,opacity:0,transformOrigin:"540px 830px"},{opacity:1,duration:.1,...IN},E("d1",3.52)); tl.to("#ph",{scale:1,duration:.6,ease:IO},E("d1",3.56));
tl.to("#ph",{scale:1.62,x:120,y:-250,duration:.8,ease:IO},E("d1",4.32)); out("#aT",E("d1",4.3),.24); fade("#vw",E("d1",4.36),.14); tl.fromTo("#vw .m",{scaleX:0},{scaleX:1,duration:.75,ease:IO,...IN},E("d1",4.45)); count("#vn",240,E("d1",4.4),1.35,v=>String(Math.round(v)));

// ---------- step 1 ----------
scene("#b",E("s1",-.05),E("s2",.12)); letters("#bT",E("s1",.0)); tl.set("#b .cam",{y:120},0);
tl.fromTo("#bC",{y:40},{y:0,duration:.6,ease:OUT,...IN},E("s1",0)); tl.set("#bF,.bA,.bL",{opacity:0},0);
tl.to("#p3",{backgroundColor:"#cf420f",borderColor:"#ff8a5c",color:"#fff",duration:.16},E("s1",1.84)); tl.to("#p3",{scale:1.1,duration:.14,ease:OUT},E("s1",1.84)).to("#p3",{scale:1,duration:.24,ease:IO},E("s1",1.98));
tl.to(".pill:not(#p3)",{opacity:.45,duration:.2},E("s1",1.84));
cam("#b",E("files",.62),{y:0},.7); out("#p1,#p2,#p3",E("files",.6),.2); flick("#bF",E("files",.94)); tl.fromTo(".fl",{y:26},{y:0,duration:.5,ease:OUT,stagger:.06,...IN},E("files",.94));
tl.set(".bL",{opacity:1},E("files",1.4)); draw(".bL",E("files",1.42),.42,.1); out("#bI",E("files",1.62),.12); pop(".bA",E("files",1.76),{g:.12,s:.4});
tl.to("#bF",{borderColor:"#ff7a45",duration:.2},E("files",2.4));

// ---------- step 2 ----------
scene("#c",E("s2",.12),E("s3",.1)); letters("#cT",E("s2",.16));
draw(".cw0",E("s2",.7),.3); pop("#cH",E("s2",.86)); draw(".cw",E("s2",.98),.4,.12); pop(".tool",E("s2",1.02),{g:.2,s:.4});
["whisper","ffmpeg","hyper"].forEach((k,i)=>{const x=[200,540,880][i],t=i?E(k,.02):E(k,-.12),z=1.35;   // the camera walks to each tool and parks it on the left
  const y=[0,1,2].map(j=>"#c"+j).filter((_,j)=>j!==i);
  draw(".ch"+i,Math.max(0,t-.1),.3); tl.to("#c .cam",{scale:z,x:-(x-540)*z-300,y:-60-(1010-820)*z,duration:.62,ease:IO},t);
  tl.to(y.join(),{opacity:.0,duration:.3},t); tl.to("#c"+i,{opacity:1,duration:.2},t); tl.to(["#cC","#cH",".cw",".cw0",".ch0",".ch1",".ch2"],{opacity:0,duration:.3},t+(i?0:.16));
  fade("#d"+i,t+.3,.16); letters("#l"+i,t+.3,{d:.45}); if(i<2)out("#d"+i,E(["ffmpeg","hyper"][i],-.06),.14);
});
$(".wv").forEach((e,i)=>tl.to(e,{attr:{fill:"#e8501f"},duration:.08},E("whisper",.5+i*.055)));
[.92,1.23,1.4,1.57].forEach((t,i)=>tl.fromTo($(".wd")[i],{opacity:.18},{opacity:1,duration:.1,...IN},E("whisper",t)));
draw(".cx",E("ffmpeg",1.05),.18,.1); tl.to(".ck1 .tint",{opacity:1,duration:.12},E("ffmpeg",1.16)); tl.to(".ck1",{scaleY:0,opacity:0,duration:.24,ease:"power2.in"},E("ffmpeg",1.5)); out(".cx",E("ffmpeg",1.5),.14);
tl.to(".ck0",{x:90,duration:.36,ease:IO},E("ffmpeg",1.64)).to(".ck2",{x:-90,duration:.36,ease:IO},E("ffmpeg",1.64));
tl.fromTo(".gb",{scaleY:0,transformOrigin:"50% 100%"},{scaleY:1,duration:.45,ease:OUT,stagger:.07,...IN},E("hyper",.9)); draw(".gl2",E("hyper",1.4),.5);

// ---------- step 3 ----------
scene("#d",E("s3",.1),E("study",.0)); letters("#dT",E("s3",.2)); tl.set("#d .cam",{y:110},0); tl.set(".dA",{opacity:0},0);
cam("#d",E("send",.16),{y:0},.6); rise("#dR",E("send",.42),{y:180,r:-6,d:.6}); rise("#dY",E("send",1.28),{y:180,r:6,d:.6});
tl.to("#dR",{x:-150,y:-420,scale:.3,transformOrigin:"272px 1058px",duration:.42,ease:"power2.in"},E("send",2.02)).to("#dR",{opacity:0,duration:.1},E("send",2.36));
tl.to("#dY",{x:-420,y:-400,scale:.36,transformOrigin:"687px 1057px",duration:.42,ease:"power2.in"},E("send",2.16)).to("#dY",{opacity:0,duration:.1},E("send",2.5));
out("#dI",E("send",2.2),.12); pop(".dA",E("send",2.34),{g:.14,s:.5});
scene("#e",E("study",.0),E("s4",.3)); letters("#eT",E("study",.05),{d:.6});
tl.fromTo("#scan",{y:-160,opacity:0},{y:560,opacity:1,duration:.95,ease:"power1.inOut",...IN},E("study",.1)); out("#scan",E("study",.98),.14);
tl.fromTo("#pb",{scaleX:.05},{scaleX:.9,duration:3,ease:"none",...IN},E("study",0));
[[1.02,"#e0"],[1.62,"#e1"],[2.76,"#e2"]].forEach(([t,l],i)=>{const b=$(".bx")[i],c=$(".by")[i];draw(b,E("study",t),.3);draw(c,E("study",t+.12),.2);letters(l,E("study",t+.14),{d:.3})});

// ---------- step 4 ----------
scene("#f",E("mess",1.42),E("s5",.08)); letters("#fT",E("mess",1.55));
tl.to(".bad .tint",{opacity:1,duration:.12,stagger:.05},E("mess",2.1)); tl.to(".ok .tint",{opacity:.75,duration:.12},E("mess",2.7));
tl.to(".bad",{scale:.7,opacity:0,duration:.26,ease:"power2.in",stagger:.035},E("mess",2.86));
[[328,230],[616,230],[904,230]].forEach((p,i)=>{const e=$(".ok")[i],x=[40,328,616][i]-parseFloat(e.style.left),y=230-parseFloat(e.style.top);tl.to(e,{x,y,duration:.42,ease:IO},E("mess",3.12))});

// ---------- step 5 ----------
scene("#g",E("s5",.08),E("scene",.1)); letters("#gT",E("s5",.14)); tl.set("#g .cam",{y:70},0);
tl.fromTo("#mov",{x:150,y:310,scale:1.4,rotation:4,opacity:0},{opacity:1,duration:.16,...IN},E("s5",.7)); tl.to("#mov",{x:0,y:0,scale:1,rotation:0,duration:.72,ease:IO},E("s5",.92)); out("#gI",E("s5",1.1),.16);
tl.to("#g3",{backgroundColor:"#cf420f",borderColor:"#ff8a5c",color:"#fff",duration:.16},E("s5",1.96)); tl.to("#g1,#g2",{opacity:.45,duration:.2},E("s5",1.96)); tl.to("#gC .send",{scale:.82,duration:.1},E("s5",2.3)).to("#gC .send",{scale:1,duration:.2,ease:OUT},E("s5",2.42));
scene("#h",E("scene",.1),E("watch",.0)); letters("#hT",E("scene",.14),{d:1});
pop(".src",E("scene",.3),{g:.16,s:.5}); tl.set("#hv",{opacity:0},0); draw(".hw",E("scene",.75),.4,.12); draw(".hh",E("scene",1.4),.45,.2);
tl.set("#hv",{opacity:1,clipPath:"inset(0% 0% 100% 0%)"},E("scene",1.9)); tl.to("#hv",{clipPath:"inset(0% 0% 0% 0%)",duration:1.05,ease:"power1.inOut"},E("scene",2.0));
tl.fromTo("#hs",{y:0,opacity:0},{opacity:1,duration:.08,...IN},E("scene",1.96)); tl.to("#hs",{y:672,duration:1.05,ease:"power1.inOut"},E("scene",2.0)); out("#hs",E("scene",3.05),.14);
scene("#i",E("watch",.0),E("final",.25)); letters("#iT",E("watch",.05),{d:.8}); tl.fromTo("#ib",{scaleX:0},{scaleX:1,duration:2.8,ease:"none",...IN},E("watch",0));
rise("#iC",E("watch",1.0),{y:80,d:.5}); type("#iK",E("watch",1.32),.8); tl.to("#iC .send",{scale:.8,duration:.1},E("watch",2.3)).to("#iC .send",{scale:1,duration:.2,ease:OUT},E("watch",2.42));

// ---------- call to action ----------
scene("#j",E("cta",-.05),END+1); letters("#jT",E("cta",.0),{d:1});
type("#jK",E("cta",.46),.3); tl.to("#jB",{borderColor:"#ff7a45",duration:.2},E("cta",.8)); rise("#jG",E("cta",1.2),{y:-70,d:.65}); tl.fromTo(".gl",{scaleX:0},{scaleX:1,duration:.4,ease:OUT,stagger:.09,...IN},E("cta",1.8));
