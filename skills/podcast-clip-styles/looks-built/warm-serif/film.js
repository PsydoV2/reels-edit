// Warm serif, on the baker's transcript. Five scenes, four changes, every change a slow push out of a blur.
const K = Kit(), { tl, $, $$, at, set, on, drive, E, rise, draw, pop } = K;
const W = 1920, SUB = K.SUB, cl = (x) => Math.max(0, Math.min(1, x)), sm = (x) => x * x * (3 - 2 * x), eo = (x) => 1 - Math.pow(1 - x, 3), ei = (x) => x * x * x,
  eio = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);
const st = (s) => $(s).style, win = (t, c, d) => cl((t - (c - d / 2)) / d);          // 0 → 1 across a change centred on c that takes d seconds

// ---- stages: when a ground or a type block is on, and how it arrives and leaves. Nothing cuts, nothing whips. ---------------
//  in:  push (out of a blur, growing to size) | soft (fades in, settling) | slide (type: a short slide out of a blur)
//  out: push (grows, blurs, fades) | under (waits under the next ground, then is gone) | slide | up
const S = [];
function stage(sel, a, kin, b, kout, da, db) { S.push({ el: $(sel), a, kin, b, kout, da: da || 0.5, db: db || 0.5 }); }
function pose(s, t) { const p = s.a === null ? 1 : win(t, s.a, s.da), q = s.b === null ? 0 : win(t, s.b, s.db); let op = 1, x = 0, y = 0, sc = 1, bl = 0;
  if (p <= 0 || q >= 1) return null;
  if (s.kin === "push") { op = sm(cl(p / 0.7)); sc = 0.92 + 0.08 * eo(p); bl = 10 * (1 - p); }
  else if (s.kin === "soft") { op = sm(p); sc = 1.035 - 0.035 * eo(p); bl = 6 * (1 - p); }
  else if (s.kin === "slide") { x = 70 * (1 - eo(p)); op = sm(p); bl = 6 * (1 - p); }
  if (s.kout === "push") { sc *= 1 + 0.14 * ei(q); op *= 1 - sm(cl((q - 0.2) / 0.8)); bl += 10 * q; }
  else if (s.kout === "slide") { x -= 70 * ei(q); op *= 1 - sm(q); bl += 6 * q; }
  else if (s.kout === "up") y = -440 * eio(q);
  return { op, x, y, sc, bl }; }
K.each((t) => S.forEach((s) => { const P = pose(s, t), e = s.el.style; if (!P) { e.opacity = 0; return; }
  e.opacity = P.op; e.transform = `translate(${P.x.toFixed(2)}px,${P.y.toFixed(2)}px) scale(${P.sc.toFixed(4)})`; e.filter = P.bl > 0.3 ? `blur(${P.bl.toFixed(2)}px)` : "none"; }));

stage("#X1", null, null, 1.66, "up", 0, 0.56);
stage("#G2", 1.9, "push", 4.46, "under", 0.5, 0.02);        // the tiles
stage("#G3", 4.14, "soft", 5.64, "push", 0.6, 0.5);         // the same brown world: the tiles give way to the counter
stage("#X4", 5.74, "slide", 7.46, "slide", 0.3, 0.26);
stage("#G5", 7.6, "push", 11.64, "push", 0.5, 0.5);         // the silver line: TVs, then the hours
stage("#X7a", 11.66, "slide", 13.08, "slide", 0.3, 0.2);
stage("#X7c", 13.22, "slide", 14.3, "slide", 0.22, 0.2);
stage("#X7d", 14.44, "slide", null, null, 0.22);

// ---- the footage: three camera angles in the source (cuts at 5.00 and 11.44, both under a ground). [zoom, x, y] about the frame centre;
//      hold(F, z) keeps the face still while the zoom changes.
const hold = (F, z, dx, dy) => [z, (F[0] - 960) * (1 - z) + (dx || 0), (F[1] - 540) * (1 - z) + (dy || 0)];
K.shot("A", (t) => {
  if (t < 5) return hold([653, 363], 1.08 + 0.1 * E(-3.5 * t) + 0.012 * t + 0.16 * ei(win(t, 1.9, 0.5)), 0, 96 * (1 - eio(win(t, 1.66, 0.56))));       // under the white band, then up as it leaves
  if (t < 11.44) return hold([591, 351], 1.1 + 0.014 * (t - 5.6) + 0.12 * (1 - eo(win(t, 5.64, 0.5))) + 0.14 * ei(win(t, 7.6, 0.5)), -40, 16);          // the speaker on the left, the line on the right
  return hold([810, 381], 1.1 + 0.012 * (t - 11.5) + 0.14 * (1 - eo(win(t, 11.64, 0.5))) + 0.07 * sm(win(t, 13.3, 0.8)) + 0.16 * ei(win(t, 16.24, 0.32)), -262 - 12 * sm(win(t, 13.3, 0.8)), 0);
}, "50% 50%");
K.each((t) => { const b = 8 * E(-6 * t) + (t < 3 ? 10 * win(t, 1.9, 0.5) : 0) + (t > 5 && t < 6.4 ? 9 * (1 - win(t, 5.64, 0.5)) : 0) + (t > 7 && t < 8.4 ? 9 * win(t, 7.6, 0.5) : 0)
    + (t > 11 && t < 12.4 ? 10 * (1 - win(t, 11.64, 0.5)) : 0) + 16 * win(t, 16.24, 0.32);
  st("#cam").filter = b > 0.3 ? `blur(${b.toFixed(2)}px)` : "none"; st("#GE").opacity = sm(win(t, 16.27, 0.26)); });

// 1  You gotta weigh your starter.
tl.fromTo("#box1", { scaleX: 0 }, { scaleX: 1, duration: 0.5, ease: "power3.out", immediateRender: false }, at(0.8)); rise("#h1", 0.96);

// 2  three questions, three tiles
[["#t1", 2.04], ["#t2", 2.80], ["#t3", 3.40]].forEach(([s, t]) => { tl.fromTo(s, { opacity: 0, y: 46, scale: 0.97 }, { opacity: 1, y: 0, scale: 1, duration: 0.7, ease: "power3.out", immediateRender: false }, at(t - 0.1)); });
tl.fromTo("#mk", { scale: 0.12, transformOrigin: "250px 230px" }, { scale: 1, duration: 0.7, ease: "power3.out", immediateRender: false }, at(2.2)); rise("#k1", 2.5);
draw("#gr", 2.86, 0.5); draw("#gra", 3.26, 0.16); rise("#k2", 3.08);
tl.fromTo("#mg", { scaleX: 0 }, { scaleX: 1, duration: 0.5, ease: "power3.out", immediateRender: false }, at(3.5)); draw("#mgb", 3.7, 0.3); rise("#k3", 3.54);
K.each((t) => { st("#G2in").transform = `scale(${1 + 0.012 * Math.max(0, t - 1.9)})`; });

// 3  a million times: same ground, the stills drift past the counter
K.slide("#r1", (t) => [-200 - 110 * (t - 4.1), 0]); K.slide("#r2", (t) => [-1180 + 110 * (t - 4.1), 0]);
{ const c = $("#cnt"), fmt = (v) => String(v).replace(/\B(?=(\d{3})+(?!\d))/g, ",");
  drive(at(4.4), 0.44, (p) => { const h = fmt(p >= 1 ? 1000000 : Math.max(1, Math.floor(Math.pow(10, 6 * p)))); if (c.textContent !== h) c.textContent = h; });
  on("#times", 4.92); tl.fromTo("#times", { y: 10 }, { y: 0, duration: 0.4, ease: "power3.out", immediateRender: false }, at(4.92)); }

// 4  I bake this every day. is type over the speaker (stage X4).

// 5  How many croissants are there?  6  When are you gonna bake bread? What hour?   One line, one slow camera along it.
{ // the TVs give way to the hours in a soft sliding dissolve on the same ground: no whip along the line
  const J = 9.2, cam = (t) => t < J ? [14 * (t - 7.6), 1 - 0.4 * eio(win(t, 8.5, 1.1))] : [3650 + 20 * (t - J), 1];
  K.each((t) => { if (t < 7.2 || t > 12.1) return; const [cx, z] = cam(t), q = win(t, J - 0.13, 0.26), p = cl((t - J) / 0.42), e = st("#strip");
    const dx = t < J ? -70 * ei(q) : 70 * (1 - eo(p)), op = t < J ? 1 - sm(q) : sm(p), bl = t < J ? 7 * q : 7 * (1 - p);
    e.transform = `translate(${(960 - cx * z + dx).toFixed(2)}px,${(600 - 600 * z).toFixed(2)}px) scale(${z.toFixed(4)})`; e.opacity = op.toFixed(3); e.filter = bl > 0.3 ? `blur(${bl.toFixed(2)}px)` : "none"; }); }
on("#cap", 7.8, 9.3); tl.to("#cap", { opacity: 0, y: -16, duration: 0.26, ease: "power2.in" }, at(8.96));
$$("#cap span").forEach((s, i) => { const t = [7.84, 7.98, 8.12, 8.56, 8.88][i], d = [0.12, 0.12, 0.4, 0.14, 0.2][i]; set(s, { opacity: 1 }, t); tl.fromTo(s, { backgroundSize: "0% 100%" }, { backgroundSize: "100% 100%", duration: d, ease: "none", immediateRender: false }, at(t)); });
for (let i = 0; i < 5; i++) tl.fromTo("#b" + i, { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "power3.out", immediateRender: false }, at(9.56 + i * 0.08));
for (let i = 6; i < 11; i++) tl.fromTo("#b" + i, { scaleY: 0 }, { scaleY: 1, duration: 0.5, ease: "power3.out", immediateRender: false }, at(10.0 + (i - 6) * 0.09));
draw("#pf", 9.6, 1.0, "power1.inOut");
pop("#ring", 9.86, { from: 0.6, d: 0.5 });
tl.fromTo("#month", { scaleX: 0 }, { scaleX: 1, duration: 0.36, ease: "power3.out", immediateRender: false }, at(10.12)); on("#m1", 10.24); on("#m2", 10.32);

// 7  the keyword on an orange band behind the head; then the line it ends on
on("#cut", 12.0, 13.32);
tl.fromTo("#oband", { scaleX: 0, transformOrigin: "100% 50%" }, { scaleX: 1, duration: 0.4, ease: "power3.out", immediateRender: false }, at(12.4));
on("#obw", 12.72); tl.fromTo("#obw", { x: 60 }, { x: 0, duration: 0.5, ease: "power3.out", immediateRender: false }, at(12.72));
tl.to("#oband", { scaleX: 0, transformOrigin: "0% 50%", duration: 0.2, ease: "power2.in" }, at(13.02));
rise("#h7", 15.06);
K.done();
