// Animation for the bakery example. Times are at("take", seconds): seconds inside the take as reel.json cuts it.
// ---------- hooks ----------
const TILE=[100+7*58.8+28-291,384+2*112+53-562];   // the one tile that grows, seen from the card it becomes
const HK=V==="B"?"b2":"setup";
if(V==="D"){
  // raw clip in, finished reel out
  tl.fromTo("#dr",{x:-26,rotation:-3},{x:0,rotation:0,duration:.5,ease:OUT,...IN},0); tl.fromTo("#dv",{y:44},{y:0,duration:.55,ease:OUT,...IN},0);
  draw(".dw",.05,.25,.1); draw(".dh",.36,.3,.32);
  // the finished reel becomes one of sixty; Claude moves up to sit over the wall
  tl.to("#dr,.dw,.dh",{opacity:0,duration:.22,ease:"power1.in"},at("d1",1.42)); tl.to("#dv",{opacity:0,scale:.3,duration:.4,ease:"power2.in"},at("d1",1.42));
  tl.to("#hDc",{x:-47,y:-230,duration:.6,ease:IO},at("d1",1.42));
  tl.fromTo(".wt",{opacity:0,scale:.5,y:34},{opacity:1,scale:1,y:0,duration:.36,ease:OUT,stagger:{each:.012,from:"center",grid:[4,15]},...IN},at("d1",1.78));
  // this one
  tl.to(".wt:not(:nth-child(38))",{opacity:.18,duration:.3},at("d1",3.42)); tl.to(".wt",{opacity:0,duration:.25},at("d1",3.82)); tl.to("#hDc",{opacity:0,y:-280,duration:.26,ease:"power2.in"},at("d1",3.5));
  tl.fromTo("#pap",{x:TILE[0],y:TILE[1],scale:.15,opacity:0},{opacity:1,duration:.12,...IN},at("d1",3.5)); tl.to("#pap",{x:0,y:0,scale:1,duration:.72,ease:IO},at("d1",3.55));
  count("#pn",240,at("d1",4.32));
  rise("#pig",at("d1",4.05),{y:36,d:.42}); fade("#pn",at("d1",4.3),.16); rise("#pw",at("d1",5.96),{y:26,d:.36});
  clear("#hDp",at("d2",-.16));
  // the same thing behind a lock and a price
  rise("#sys",at("d2",.06),{y:80,d:.55}); rise(".si",at("d2",.62),{y:34,g:.07,d:.4});
  tl.to("#sysb",{filter:"blur(9px)",opacity:.55,duration:.32},at("d2",1.86)); tl.fromTo("#lkk",{y:-90,opacity:0},{y:0,opacity:1,duration:.4,ease:OUT,...IN},at("d2",1.86)); tl.fromTo("#shk",{y:-22},{y:0,duration:.16,ease:"power2.in",...IN},at("d2",2.3));
  tl.fromTo("#tag",{y:70,rotation:9,opacity:0},{y:0,rotation:-4,opacity:1,duration:.5,ease:OUT,...IN},at("d2",2.92));
  lift(at("setup",-.3),"#hD2");
}
if(V==="A"){
  const rx=[-9,7,-5,10,-8,6],dy=[60,-40,90,-30,70,20],dx=[40,-30,50,-60,30,-50];
  tl.fromTo(".clip6",{x:i=>dx[i],y:i=>dy[i],rotation:i=>rx[i]},{x:0,y:0,rotation:0,duration:.6,ease:OUT,stagger:.04,...IN},.3);
  tl.fromTo("#hAw .wv",{scaleY:.1,transformOrigin:"50% 50%"},{scaleY:1,duration:.4,ease:OUT,stagger:.012,...IN},.75);
  fade("#hAp",1.0,.2); tl.fromTo("#hAp",{x:0},{x:880,duration:1.45,ease:"power1.inOut",...IN},1.15);
  tl.fromTo("#hAw .wv",{fill:"#cfcdc6"},{fill:"#e8501f",duration:.05,stagger:.03,...IN},1.2);
  clear("#hA",at("a2",-.24));
  rise("#cal",at("a2",.04),{y:90,d:.55}); tl.fromTo(".cb",{opacity:0,scale:.9},{opacity:1,scale:1,duration:.3,ease:OUT,stagger:.018,...IN},at("a2",.45));
  rise("#bE",at("a2",2.7),{y:-120,d:.5}); rise("#bF",at("a2",3.5),{y:-120,d:.5}); rise("#so0,#so1",at("a2",4.4),{y:50,g:.12,d:.45});
  lift(at("setup",-.3),"#hA2");
}
if(V==="B"){
  tl.fromTo("#mh",{rotation:0,svgOrigin:"60 60"},{rotation:1440,duration:2.75,ease:"power1.inOut",...IN},0); tl.fromTo("#hh",{rotation:0,svgOrigin:"60 60"},{rotation:120,duration:2.75,ease:"power1.inOut",...IN},0);
  tl.fromTo("#b1b",{scaleX:.12},{scaleX:1,duration:2.5,ease:"power1.inOut",...IN},.1); fade("#b1l",at("b1",.72),.2);
  rise("#hBc",at("b1",2.72),{y:50,d:.45}); tl.fromTo("#b2b",{scaleX:0},{scaleX:1,duration:.4,ease:OUT,...IN},at("b1",3.55)); rise("#b2l",at("b1",3.72),{y:24,d:.4});
  lift(at("b2",-.3),"#hB");
}
if(V==="C"){
  tl.fromTo(".rc",{y:i=>20+i*24},{y:0,duration:i=>.45+i*.06,ease:OUT,...IN},0);
  draw(".cw",.1,.5,.05); draw(".ch",at("c1",.95),.4,.17); ringOn(".rc .ring2",at("c1",1.25),.17); tickOn(".rc .tick",at("c1",1.6),.17);
  rise("#cs0,#cs1",at("c1",2.75),{y:40,g:.1,d:.45});
  lift(at("setup",-.3),"#hC");
}
const h1=V==="B"?.3:.46,h2=V==="B"?.5:.9;
word("#b1",at(HK,h1)); word("#b2",at(HK,h2)); wordsOff("#b1,#b2",at("s1",-.16));

// ---------- step 1: get set up with Claude Code ----------
lower(at("s1",-.1),"#s1");
tl.set("#hA,#hA2,#hB,#hC,#hD,#hDw,#hDc,#hDp,#hD2",{opacity:0},at("s1",-.14));
fade("#st1",at("s1",-.13),.01); fade("#term",at("s1",-.13),.01);
type("#t1",at("s1",.72),.62); fade("#t2",at("s1",1.4),.14); fade("#t3w",at("s1",1.46),.12); type("#t3",at("s1",1.52),.22); rise("#wel",at("s1",1.8),{y:36,d:.42});
clear("#s1",at("files",-.2));
rise("#sFc",at("files",.1),{y:40}); fade(".lap",at("files",.28),.12); draw(".lap",at("files",.3),.6,.12); rise(".fr",at("files",.75),{y:36,g:.1,d:.42});
draw(".fw",at("files",1.12),.4,.05); draw(".fh",at("files",1.5),.34,.3); ringOn(".fr .ring2",at("files",1.78),.3);

// ---------- step 2: three free tools ----------
clear("#sF",at("s2",-.22));
rise("#st2",at("s2",.04),{y:24,d:.36}); rise("#s2c",at("s2",.42),{y:-26,d:.42}); draw(".wire",at("s2",.7),.42,.06); rise(".chip",at("s2",.96),{y:30,g:.09,d:.42});
["whisper","ffmpeg","hyper"].forEach((k,i,a)=>{light(i,at(k,-.06),.3);rise("#p"+i,at(k,.08),{y:46,d:.45});calm(i,i<2?at(a[i+1],-.06):at("hyper",2.0))});
[.1,.41,.63,.91,1.21,1.41,1.57].forEach((t,i)=>{const e=document.querySelectorAll(".wd")[i];tl.fromTo(e,{opacity:0,y:10},{opacity:1,y:0,duration:.14,...IN},at("whisper",t));});
// the pause between two takes comes out and the ends close up
fade("#cutl",at("ffmpeg",.74),.16); tl.to(".dead",{opacity:0,scaleY:.1,transformOrigin:"50% 50%",duration:.24,ease:"power2.in"},at("ffmpeg",1.18)); tl.to("#cutl",{opacity:0,duration:.16},at("ffmpeg",1.36));
tl.to(".lv",{x:40,duration:.4,ease:IO},at("ffmpeg",1.42)).to(".rv",{x:-40,duration:.4,ease:IO},at("ffmpeg",1.42));
draw(".gx",at("hyper",.7),.42,.1);

// ---------- step 3: show it a style you like ----------
clear("#s2",at("s3",-.22));
rise("#st3",at("s3",.04),{y:24,d:.36}); rise("#drop3",at("s3",.5),{y:50,d:.5}); rise("#s3c",at("s3",.84),{y:36,d:.42});
tl.to("#s3c",{opacity:0,y:-30,duration:.24,ease:"power2.in"},at("send",.3)); tl.to("#drop3",{opacity:0,duration:.3},at("send",.5));
rise("#reel",at("send",.54),{y:130,r:-5,d:.55}); rise("#yt",at("send",1.36),{y:130,r:4,d:.55});
tl.to("#yt",{y:-40,opacity:0,duration:.26,ease:"power2.in"},at("study",-.1));
rise(".row3",at("study",.22),{y:44,g:.09,d:.42});
[["#fx0",1.05,"#q0"],["#fx1",1.62,"#q1"],["#fx2",2.72,"#q2"]].forEach(([f,t,q],i,a)=>{draw(f,at("study",t),.3);tickOn(q+" .tick",at("study",t+.2));if(a[i+1])tl.to(f,{opacity:0,duration:.2},at("study",a[i+1][1]-.04));});

// ---------- step 4: start filming ----------
clear("#s3",at("s4",-.2));
rise("#st4",at("s4",.04),{y:24,d:.36}); rise("#cam4",at("s4",.2),{y:80,d:.55});
tl.fromTo("#rd",{scale:.2,opacity:.3},{scale:1,opacity:1,duration:.24,ease:OUT,...IN},at("s4",.84));
tl.to("#cam4",{y:-50,opacity:0,duration:.26,ease:"power2.in"},at("mess",-.16));
[.08,.72,1.12].forEach((t,i)=>rise("#k"+i,at("mess",t),{y:60,d:.45}));
draw(".xx0",at("mess",2.02),.3); draw(".xx1",at("mess",2.3),.3,.12); tl.to("#k0,#k1",{opacity:.32,duration:.3},at("mess",2.95)); tickOn("#k2 .tick",at("mess",3.0));

// ---------- step 5: drop the file in; it builds the scene ----------
clear("#s4",at("s5",-.2));
rise("#st5",at("s5",.04),{y:24,d:.36}); rise("#w5",at("s5",.2),{y:70,d:.5});
tl.fromTo("#mov",{y:-330,x:210,rotation:5,opacity:0},{opacity:1,duration:.22,...IN},at("s5",.8)); tl.to("#mov",{y:0,x:0,rotation:0,duration:.75,ease:IO},at("s5",1.0)); fade("#dzh",at("s5",1.6),.2);
clear("#s5",at("scene",-.2));
rise("#ph",at("scene",.06),{y:90,d:.55}); rise(".sy",at("scene",1.1),{y:40,g:.08,d:.42});
[2.26,2.6,2.8].forEach((t,i)=>tl.to("#sy"+i,{color:i===2?"#e8501f":"#202020",duration:.1},at("scene",t)));
tl.fromTo("#mg0",{opacity:0,y:20},{opacity:1,y:0,duration:.3,ease:OUT,...IN},at("scene",2.26)); draw(".mw",at("scene",2.56),.3,.04); tl.fromTo(".mb",{opacity:0,y:24},{opacity:1,y:0,duration:.3,ease:OUT,stagger:.05,...IN},at("scene",2.8)); fade("#mcap",at("scene",3.0),.16);
// watch it back, say what to fix
tl.to("#say",{y:-40,opacity:0,duration:.24,ease:"power2.in"},at("watch",-.12));
tl.fromTo("#pbar",{scaleX:0},{scaleX:1,duration:2.6,ease:"none",...IN},at("watch",.16));
rise("#fx",at("watch",1.16),{y:50,d:.45}); type("#fxt",at("watch",1.5),.95); tl.to("#fxs",{scale:.84,duration:.09},at("watch",2.56)).to("#fxs",{scale:1,duration:.2,ease:OUT},at("watch",2.65));

// ---------- nothing's shared until you say so / comment LOAF ----------
lift(at("final",.84),"#s6"); word("#b3",at("final",1.42)); word("#b4",at("final",1.7)); wordsOff("#b3,#b4",at("cta",-.12));
word("#b5",at("cta",.06)); word("#b6",at("cta",.46)); wordsOff("#b5,#b6",at("cta",1.1));
tl.set("#s6",{opacity:0},at("cta",0)); fade("#s7",at("cta",0),.01);
lower(at("cta",.98),"#s7");
draw("#lk",at("cta",1.5),.3); rise("#gd",at("cta",1.36),{y:80,d:.55}); draw(".gl",at("cta",1.9),.3,.08);
