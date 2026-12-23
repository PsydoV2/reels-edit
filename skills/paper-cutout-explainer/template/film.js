// The whole film is one function of time: render(t). Pieces sway and breathe on 3-frame holds (hand-made look),
// the camera moves smoothly on every sub-frame (real motion blur once the 240 fps master is blended down).
// FILM (film.json), RAW (the cut line), END and CTAN come from tools/make.py. W holds the word times: [lead, big, tail].
const FR=1001/30000,W=FILM.times,$=i=>document.getElementById(i),C={};
const cl=(x,a=0,b=1)=>Math.min(b,Math.max(a,x)),lerp=(a,b,p)=>a+(b-a)*p,P=(t,a,d)=>cl((t-a)/d);
const io=p=>p<.5?4*p*p*p:1-Math.pow(-2*p+2,3)/2,si=p=>.5-Math.cos(Math.PI*p)/2,out=p=>1-Math.pow(1-p,3),inn=p=>p*p*p;
const back=(p,s=1.15)=>1+(s+1)*Math.pow(p-1,3)+s*Math.pow(p-1,2);
const E=i=>C[i]||(C[i]=$(i)),hold=(t,n=3)=>Math.floor((t/FR+.02)/n)*n*FR;
const sway=(t,k,a=.5,f=.5)=>a*Math.sin(2*Math.PI*f*hold(t)+k*1.7);
// put the centre of a piece at x,y
function put(id,x,y,s=1,r=0,o=1){const e=E(id),w=+e.dataset.w,h=+e.dataset.h;e.style.transform=`translate(${(x-w/2).toFixed(2)}px,${(y-h/2).toFixed(2)}px) rotate(${r.toFixed(3)}deg) scale(${s.toFixed(4)})`;e.style.opacity=o;e.style.visibility=o>.002&&s>.002?"inherit":"hidden"}
const show=(id,v)=>{E(id).style.visibility=v?"visible":"hidden"};
// a piece thrown onto the page: from below (dy) with a small turn, settling with a little overshoot
function land(id,t,t0,x,y,s,r,k,dy=520,dr=14,d=.62){const p=P(t,t0,d),b=back(p);put(id,x,y+dy*(1-b),s,r+dr*(1-b)+sway(t,k),p>0?1:0)}
function cap(id,t,a,b,c,e){const el=E(id),on=t>=a-.02&&t<e+.3;el.style.visibility=on?"inherit":"hidden";if(!on)return;
  const q=si(P(t,e,.28)),s=el.children[0].firstChild,bg=el.children[1].children,l=el.children[2].firstChild;
  const p=io(P(t,a,.5));s.style.clipPath=`inset(-40% ${((1-p)*112-12).toFixed(1)}% -40% -12%)`;
  [...bg].forEach((x,i)=>{const z=out(P(t,b+i*.035,.42));x.style.opacity=z;x.style.transform=`translateY(${((1-z)*54).toFixed(2)}px)`;x.style.filter=z<1?`blur(${((1-z)*9).toFixed(2)}px)`:"none"});
  const w=out(P(t,c,.36));l.style.opacity=w;l.style.transform=`translateY(${((1-w)*18).toFixed(2)}px)`;
  el.style.opacity=1-q;el.style.transform=`translateY(${(-q*22).toFixed(2)}px)`}
function type(el,str,t,a,cps,caret){const n=Math.floor(cl((t-a)*cps,0,str.length)+.001);el.textContent=str.slice(0,n)+(caret&&n<str.length&&hold(t,8)/FR%16<8?"|":"")}
function bar(id,str,t,a,ty,cps,e){const el=E(id),p=back(P(t,a,.5),1),q=si(P(t,e,.3));el.style.visibility=t>=a&&q<1?"inherit":"hidden";
  el.style.opacity=cl(P(t,a,.2))*(1-q);el.style.transform=`translateY(${((1-p)*46-q*30).toFixed(2)}px) scale(${(.94+.06*p).toFixed(4)})`;
  const s=el.children[1];if(t<ty){s.textContent=FILM.bars.empty;s.style.color="#a19b8e"}else{s.style.color="#26241f";type(s,str,t,ty,cps,1)}
  const done=ty+str.length/cps,k=P(t,done+.08,.26);el.children[2].style.opacity=t>done?1:.4;el.children[2].style.transform=`scale(${(1-.16*Math.sin(Math.PI*k)).toFixed(4)})`}
const path=(el,p)=>{el.style.strokeDasharray="1 2";el.style.strokeDashoffset=(1-p).toFixed(4);el.style.visibility=p>.001?"inherit":"hidden"};
// every time below hangs off a spoken word, so a new narration moves the whole film with it
const T2=W.ka[0]+.1,T3=W.k4[0]-.59,T5=W.k5[0]+.02,T6=W.k6[0]+.16,T7=W.k7[0]+.21,CTA=W.end+.08;
const CUT=W.k3[0]-.8,ALL=W.k3[0]-.22;               // the scissors finish; everything in the scene starts moving
// one caption: comes in on its words, leaves before the next one (or before the scene change)
const word=(id,t,e)=>cap(id,t,W[id][0],W[id][1],W[id][2]||999,e);
function flock(pre,t,y){[[1,-120,90,1],[4,1180,-70,.9],[6,-360,118,.86],[3,900,-58,.72]].forEach(([n,x0,v,s],i)=>{const h=hold(t,2);
  put(pre+"b"+n,x0+v*h*1.15+ (v<0?0:60),y+[10,118,210,-70][i]+18*Math.sin(h*2.1+i*2),s*.62,7*Math.sin(h*4.2+i*1.3),1)})}
function s1(t){const c=lerp(1.0,1.075,si(P(t,0,4.4)));E("c1").style.transform=`scale(${c.toFixed(5)})`;
  E("sky1").style.transform=`translate(${(-250-16*t).toFixed(2)}px,${(150).toFixed(2)}px)`;
  const g=lerp(.34,1,out(P(t,0,.75)));          // the tear opens: already started on frame one
  put("bt1",540,520-150*g-600+70,1,-3.4);put("bb1",540,520+170*g+1000-70,1,-3.4);
  [...document.querySelectorAll("#t1 i")].forEach((x,i)=>{const z=out(P(t,.12+i*.06,.5));x.style.opacity=z;x.style.transform=`translateY(${((1-z)*70).toFixed(2)}px) rotate(${sway(t,i,.8,.4).toFixed(2)}deg)`});
  const h=back(lerp(.3,1,P(t,0,.8)),1.05);put("hall",534,1262+640*(1-h),1.02,sway(t,1,.18,.4));
  const z=back(P(t,W.k2[1]+.04,.55),1.6);put("st1",862,812,z*.92,hold(t,4)*9-30,z>0?1:0);
  flock("s1",t+1.2,185);land("cy1",t,.28,118,1380,1.0,-1.5,2,900,-9,.75);land("ok1",t,.46,912,1560,1.02,1,3,760,10,.75);
  bar("bar1",FILM.bars.first,t,.3,.75,17.5,T2-.55);
  word("k1",t,W.k2[0]-.14);word("k2",t,T2-.42)}
function bx(id,t,a,x,y,w,h,txt){const e=E(id),p=out(P(t,a,.36));e.style.visibility=p>0?"inherit":"hidden";e.style.opacity=p;const g=(1-p)*40;
  e.style.transform=`translate(${(x-w/2-g/2).toFixed(1)}px,${(y-h/2-g/2).toFixed(1)}px)`;e.style.width=(w+g)+"px";e.style.height=(h+g)+"px";e.lastChild.textContent=txt}
// the AI picture lands whole, scissors run round the outline, the backdrop drops away and the sticker stays
const LEN=RAW.pts.reduce((l,p,i,A)=>(l.push(i?l[i-1]+Math.hypot(p[0]-A[i-1][0],p[1]-A[i-1][1]):0),l),[]);
const along=q=>{const L=LEN[LEN.length-1]*q;let i=LEN.findIndex(x=>x>=L);if(i<1)i=1;const k=(L-LEN[i-1])/(LEN[i]-LEN[i-1]||1),A=RAW.pts[i-1],Z=RAW.pts[i];return[lerp(A[0],Z[0],k),lerp(A[1],Z[1],k)]};
function cutout(t,a,ms,hy){const b=back(P(t,T2-.1,.75),.9),m=io(P(t,a-.25,.75)),tp=CUT,cut=t>=tp,k=P(t,tp,.4),x=lerp(540,520,m),y=lerp(870,1090,m),sc=lerp(.86,.8,m)*(1+.05*Math.sin(Math.PI*k));
  put("edw",x,y+1300*(1-b),sc,-7*(1-b)+(cut?ms*P(t,tp+.3,.5):0));
  const q=P(t,tp,.75),e=E("editor"),h=E("rawh");E("raw").style.visibility=cut?"hidden":"inherit";e.style.visibility=cut?"inherit":"hidden";
  h.style.visibility=cut&&q<1?"inherit":"hidden";h.style.transform=`translate(${(-60*q).toFixed(1)}px,${(1750*inn(q)).toFixed(1)}px) rotate(${(-13*si(q)).toFixed(2)}deg)`;
  const tq=P(t,CUT-1.48,1.44),tr=.5*tq+.5*si(tq),l=E("trace");l.style.visibility=tr>0&&!cut?"inherit":"hidden";[...l.children].forEach(c=>path(c,tr));
  const pt=along(tr),s0=.86,hx=x+(pt[0]-E("edw").dataset.w/2)*sc-118,hy0=y+(pt[1]-E("edw").dataset.h/2)*sc+100,inb=out(P(t,CUT-1.88,.42)),bk=io(P(t,tp+.02,.7)),snip=cut?0:7*Math.sin(hold(t,2)*26);
  put("hand",lerp(hx-520*(1-inb),196,bk),lerp(hy0+260*(1-inb),1240+hy,bk),s0,-4+lerp(snip*inb,hy*.35,bk),inb>0?1:0)}
function s2(t){const u=t-T2,c=lerp(1.04,1.0,si(P(t,T2-.3,6)));E("c2").style.transform=`scale(${c.toFixed(5)})`;
  E("wc").style.transform=`translate(-54px,${(-120+8*u).toFixed(2)}px)`;
  const a=ALL,z=back(P(t,a,.6));put("sun",330,520,.98*z,hold(t,6)*3,z>0?1:0);
  const spin=hold(u,2)*62,rx=300,ry=520,rz=back(P(t,a+.22,.6));put("reelsh",rx,ry,rz*1.04,0,rz>0?1:0);put("reel",rx,ry,rz*1.12,spin,rz>0?1:0);
  const ts=sway(t,5,.5,.45);{const p=P(t,a+.4,.66),b=back(p,1);put("tvw",775+620*(1-b),560,.52,2+ts+9*(1-b),p>0?1:0)}
  const ms=sway(t,2,.9,.42);const hy=14*Math.sin(hold(t)*7),cx=12*Math.sin(hold(t)*3.1);cutout(t,a,ms,hy);land("camera",t,a+.55,884+cx,1310,.82,0,4,460,16);
  const d=a+.95,f=(v,n=1)=>(v>=0?" ":"")+v.toFixed(n);
  bx("bx1",t,d,rx,ry,400,400,"reel   "+f(spin%360,0)+"°");bx("bx2",t,d+.16,500,1086,640,912,"editor "+f(ms)+"°");
  bx("bx3",t,d+.32,196,1240+hy,400,310,"hand y "+f(hy,0));bx("bx4",t,d+.48,884+cx,1310,300,420,"cam x "+f(cx,0));
  const L=["<b>"+FILM.screen[0]+"</b>","&gt; "+FILM.screen[1],"<u>reel   "+f(spin%360,0)+"°</u>","<u>editor "+f(ms)+"°</u>","<u>hand y "+f(hy,0)+"</u>","<u>cam x  "+f(cx,0)+"</u>"];
  E("term").innerHTML=L.slice(0,Math.floor(cl((t-a-.6)*5.2,0,6))).join("\n");
  word("ka",t,W.kb[0]-.24);word("kb",t,W.k3[0]-.3);word("k3",t,T3-.42)}
const FLY=W.k4[1]+.06,FD=1.95,TOP=1290;
function s3(t){const u=t-T3,y=TOP*io(P(t,FLY,FD))+lerp(0,46,P(t,FLY+FD-.5,2.6)),X=T5-.3,ex=inn(P(t,X,.42))*760;const Y=y+ex;  // one camera, street to spire
  E("s3").style.filter=ex>0?`blur(${(inn(P(t,X,.42))*26).toFixed(2)}px)`:"none";
  E("blue").style.transform=`translate(-54px,${(-380+Y*.16).toFixed(2)}px)`;
  const pc=(id,x,yy,f,s,r,k,dr=0)=>put(id,x+dr*u,yy+Y*f,s,r+sway(t,k,.35,.35));
  pc("fc1",210,420,.55,.72,0,1,16);pc("fc2",905,-60,.55,.8,0,2,-13);pc("fc3",190,-230,.55,.74,0,3,16);pc("fc4",925,-430,.55,.62,0,4,-10);
  pc("tower",540,600,1,1,0,9);
  const r=back(P(t,T3-.02,.7),1);pc("houses",540,1520+430*(1-r),1.28,1.1,0,6);
  pc("cy3",70,1560+500*(1-back(P(t,T3+.1,.75),1)),1.5,.86,-1,7);pc("ok3",985,1640+500*(1-back(P(t,T3+.22,.75),1)),1.5,.95,1,8);
  pc("nc1",860,-560,1.75,1.12,0,1,-22);pc("nc2",60,-1130,1.75,1.2,0,2,14);pc("nc3",1010,-1010,1.75,.95,0,3,-18);
  const pt=t-W.k4b[0]-.33;put("plane",-320+470*pt+170*pt*pt,560-34*pt+6*Math.sin(hold(t)*5)+ex,1.05,-5+sway(t,3,.8,.8));
  const g=io(P(t,W.k4b[1]+.52,.4)),e=E("tag");e.style.visibility=g>0&&ex<700?"inherit":"hidden";e.style.clipPath=`polygon(0 4%,${(g*100).toFixed(2)}% 0,${(g*99).toFixed(2)}% 97%,1% 100%)`;e.style.transform=`translateY(${ex.toFixed(1)}px) rotate(${(-3+sway(t,2,.5,.5)).toFixed(2)}deg)`;
  bar("bar3",FILM.bars.second,t,T3+.2,T3+.42,25,FLY+.12);
  word("k4",t,W.k4b[0]-.16);word("k4b",t,T5-.4)}
// laptop screen: map 560x400 onto the four corners measured on the cutout
const H4=(()=>{const w=560,h=400,q=[[244,109],[618,122],[607,397],[228,377]],p=[[0,0],[w,0],[w,h],[0,h]],A=[],b=[];
  p.forEach(([x,y],i)=>{const[u,v]=q[i];A.push([x,y,1,0,0,0,-u*x,-u*y]);b.push(u);A.push([0,0,0,x,y,1,-v*x,-v*y]);b.push(v)});
  for(let i=0;i<8;i++){let m=i;for(let j=i+1;j<8;j++)if(Math.abs(A[j][i])>Math.abs(A[m][i]))m=j;[A[i],A[m]]=[A[m],A[i]];[b[i],b[m]]=[b[m],b[i]];
    for(let j=0;j<8;j++)if(j!==i){const f=A[j][i]/A[i][i];for(let k=i;k<8;k++)A[j][k]-=f*A[i][k];b[j]-=f*b[i]}}
  const c=b.map((v,i)=>v/A[i][i]);return`matrix3d(${c[0]},${c[3]},0,${c[6]},${c[1]},${c[4]},0,${c[7]},0,0,1,0,${c[2]},${c[5]},0,1)`})();
function s5(t){const inb=1-out(P(t,T5-.02,.55)),pan=1180*io(P(t,T6-.3,.95)),z=lerp(1.04,1,si(P(t,T5,2)));
  E("s5").style.filter=inb>0?`blur(${(inb*24).toFixed(2)}px)`:"none";
  E("c5").style.transform=`translate(${(-pan).toFixed(2)}px,${(-inb*130).toFixed(2)}px) scale(${z.toFixed(5)})`;
  E("dk1").style.transform="translate(-54px,-96px)";E("dk2").style.transform="translate(1133px,-96px) scaleX(-1)";
  land("typewriter",t,T5+.02,800,1500,1.15,-7,50,500,8,.7);
  {const p=P(t,T5-.02,.68),b=back(p,.9);put("newsw",500-260*(1-b),880+1250*(1-b),.86,-5-12*(1-b)+sway(t,4,.2,.3),p>0?1:0)}
  const H=FILM.captions.find(c=>c.headline).headline;type(E("hl1"),H[0],t,W.headline[0],13);type(E("hl2"),H[1],t,W.headline[1],16);
  path(E("strike").firstChild,io(P(t,W.headline[1]+.4,.32)));
  const n=T6+.2;land("n1",t,n,1488,430,1.02,-4,1,-260,-14,.55);land("n2",t,n+.11,1965,420,1.02,4,2,-260,14,.55);land("n3",t,n+.22,1450,1230,1,-5,3,300,-14,.55);land("n4",t,n+.33,1970,1210,1,4,4,300,14,.55);
  land("lapw",t,n+.16,1722,850,1.06,0,6,420,-6,.6);E("lscr").style.transform=H4;
  [[1488,330],[1965,302],[1722,536]].forEach(([x,y],i)=>{const q=back(P(t,n+.5+i*.05,.28),2);put("p"+(i+1),x,y,q,0,q>0?1:0)});
  ["sg1","sg2"].forEach((s,i)=>path(E(s),si(P(t,n+.55+i*.07,.4))));
  const r=si(P(t,T6+.12,.52));E("lpc").textContent=Math.round(r*100)+"%";E("lpb").style.transform=`scaleX(${r.toFixed(4)})`;E("lst").textContent=r<1?FILM.notes.laptop.counting:FILM.notes.laptop.counted;
  const f=out(P(t,W.k6[1]+.02,.3));E("lfl").style.opacity=f;E("lfs").style.opacity=f;E("lfl").style.transform=`translateY(${((1-f)*20).toFixed(1)}px)`;
  path(E("ring").firstChild,io(P(t,W.k6[1]+.18,.5)));
  word("k5",t,T6-.42);word("k6",t,T7-.4)}
function s7(t){const a=T7-.66,rq=P(t,a,1.0),rise=1-si(rq),c=lerp(1,1.065,si(P(t,T7,END-T7)));E("s7").style.transform=`translateY(${(rise*2720).toFixed(2)}px)`;E("s7").style.filter=rq<1?`blur(${(6*Math.sin(Math.PI*rq)).toFixed(2)}px)`:"none";E("c7").style.transform=`scale(${c.toFixed(5)})`;
  const g=io(P(t,T7-.04,.75));E("sky7").style.transform=`translate(${(-330-16*(t-T7)).toFixed(2)}px,150px)`;
  put("bt7",540,560-190*g-650+70,1,-3);put("bb7",540,560+210*g+1000-70,1,-3);flock("s7",t-T7+1.5,330);
  const p=P(t,T7-.12,.85),b=back(p,1);put("tvf",540,815+1350*(1-b),.86,sway(t,3,.3,.35)+5*(1-b),p>0?1:0);
  // the screen shows a small film of its own: the hall, clouds and a plane, with one soft channel change
  if(E("tvs").children.length>1){const u=Math.max(0,t-T7+.3),ch=P(t,T7+1.5,.3),two=ch>=.5;E("tvi").style.filter=ch>0&&ch<1?`blur(${(14*Math.sin(Math.PI*ch)).toFixed(2)}px)`:"none";
    E("tvh").style.visibility=two?"hidden":"inherit";E("tvt").style.visibility=two?"inherit":"hidden";put("tvsky",321-14*u,248,1,0);put("tvhall",330,330-9*u,.36,sway(t,1,.4,.4));put("tvplane",-60+150*u,150-6*u,.34,-4+sway(t,2,1,.8));
    put("tvtower",330,640-52*(u-1.7),.4,sway(t,4,.4,.4));put("tvc1",150-10*u,190,.4,0);put("tvc2",520+8*u,300,.46,0)}
  word("k7",t,W.end);
  // the end card: paper, thrown on after the last word, a star sticker, its big words circled in ink, one small nod
  land("ctaw",t,CTA,540,1402,1+.035*Math.sin(Math.PI*P(t,CTAN,.32)),-3,7,640,10,.7);
  const sp=P(t,CTA+.38,.42);put("st7",226,1256,.36*back(sp,1.6),-14+40*(1-out(sp))+sway(t,2),sp>0?1:0);
  path(E("ring7").firstChild,io(P(t,CTA+.56,.55)))}
// torn sheets between scenes: they cover the frame, the scene changes under them, they leave
function wipes(t){const D=1.28,w=(id,T,y0,y1,r)=>{const q=P(t,T-D/2,D),y=lerp(y0,y1,si(q)),on=q>0&&q<1;put(id,540,y,1,r,on?1:0);E(id).style.filter=on?`blur(${(8*Math.sin(Math.PI*q)).toFixed(2)}px)`:"none"};
  w("shc",T2,3360,-1440,2);w("shb",T3,-1440,3360,-2)}
function render(t){const on={s1:t<T2+.02,s2:t>=T2+.02&&t<T3+.02,s3:t>=T3+.02&&t<T5+.1,s5:t>=T5+.02&&t<T7+.5,s7:t>=T7-.66};
  for(const k in on)show(k,on[k]);show("wipes",1);
  if(on.s5&&t<T5+.1)E("s5").style.opacity=si(P(t,T5+.02,.08));else E("s5").style.opacity=1;
  if(on.s1)s1(t);if(on.s2)s2(t);if(on.s3)s3(t);if(on.s5)s5(t);if(on.s7)s7(t);wipes(t)}
(()=>{document.querySelectorAll("div.pc,i.pc").forEach(e=>{e.style.width=e.dataset.w+"px";e.style.height=e.dataset.h+"px"});const o={_p:0,get p(){return this._p},set p(v){this._p=v;render(v*END)}};const tl=gsap.timeline({paused:true});
  tl.fromTo(o,{p:0},{p:1,duration:END,ease:"none"},0);render(0);window.__timelines=window.__timelines||{};window.__timelines.main=tl})();
