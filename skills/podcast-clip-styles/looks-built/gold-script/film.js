// Gold script: the timing. One footage scene; six changes:
//   1  7.36  the footage shrinks into a white-edged card and the row slides to the night card (mess)
//   2  9.34  the row slides on to the warm card (home), which opens to full frame
//   3 12.04  the warm card goes soft and the amber page comes up out of the blur
//   4 14.74  the amber page goes soft and the speaker comes back into focus
//   5 18.34  the camera pulls back: the clip is on a phone held over a mountain ridge
//   6 23.20  the film leaves out of focus
const K = Kit(), { tl, $, $$, at, set, on, drive, E, rng, draw } = K;
const st = (s) => $(s).style, cl = (x) => Math.max(0, Math.min(1, x)), lerp = (a, b, q) => a + (b - a) * q;
const win = (t, a, b) => cl((t - a) / (b - a)), sm = (x) => x * x * (3 - 2 * x), io = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2), eo = (x) => 1 - Math.pow(1 - x, 3), ei = (x) => x * x * x;
const SUB = K.SUB, END = K.END;

const CAR = [7.36, 12.6], C2 = [12.04, 12.56], C3 = [14.7, 15.14], PB = 18.34, OUT = [23.2, 23.64];

// ---------------- how the footage is framed. The plate (1080 x 1920) sits in #cam at x -101.8..1181.8,
// y -181..2101 when the zoom is 1; S0 shows all of it. place(k, u, v, X, Y): zoom k (1 = all of it), the point (u, v) of the plate held at (X, Y).
const IX = -101.8, IY = -181, IW = 1283.6, IH = 2282, S0 = 0.8414;
function place(k, u, v, X, Y) { const s = S0 * k; let tx = X - s * (IX + u * IW), ty = Y - s * (IY + v * IH);
  tx = Math.min(-s * IX, Math.max(1080 - s * (IX + IW), tx)); ty = Math.min(-s * IY, Math.max(1920 - s * (IY + IH), ty)); return [s, tx, ty]; }
const FU = 0.5, FV = 0.345, FX = 540, FY = 662;                         // the eyes: where they are in the plate, where they stay on screen
function camk(t) {
  if (t < 11) return 1 + 0.0062 * Math.min(t, 8.4);                    // the first scene: a slow push
  if (t < PB) return 1.018 + 0.0095 * (Math.max(t, 14.7) - 14.7);      // back on the speaker: the push carries on
  return lerp(1.018 + 0.0095 * (PB - 14.7), 1, sm(win(t, PB, PB + 0.5)));   // in the phone the whole frame shows
}
const cam = (t) => place(camk(t), FU, FV, FX, FY);
const css3 = (p) => `translate(${p[1].toFixed(2)}px,${p[2].toFixed(2)}px) scale(${p[0].toFixed(5)})`;
K.shot("A", cam, "0% 0%");

// ---------------- the carousel: three cards in a row (the footage, the night card, the warm card)
function car(t) {
  const a = io(win(t, 7.36, 7.88)), b = sm(win(t, 8.14, 8.6)) - sm(win(t, 9.14, 9.52)), c = io(win(t, 9.72, 10.26));
  const sc = 1 - 0.2 * a + 0.055 * b + 0.2 * c, p = io(win(t, 7.5, 8.36)) + io(win(t, 9.34, 10.06));
  return { sc, p, TR: sc * 1080 + 58, k: cl((1 - sc) / 0.1) };
}
const cardX = (t, i) => { const c = car(t); return (i - c.p) * c.TR; };

// ---------------- the phone: the photograph is drawn at scale s with the middle of its screen at (540, cy)
const SCRX = 565, SCRY = 918, SCRW = 409, SCRH = 876, PCX = SCRX + SCRW / 2, PCY = SCRY + SCRH / 2, SP0 = (1080 / SCRW) * 1.012, SP1 = 1.27;
function phone(t) {
  const e = eo(io(win(t, PB, PB + 1.56)));
  const s = Math.exp(lerp(Math.log(SP0), Math.log(SP1), e)) * (1 - 0.06 * sm(win(t, PB + 0.9, END + 0.4)));
  const cy = 960 + 334 * sm(cl((2.2 - s) / (2.2 - SP1 * 0.95)));
  return { s, cy, r: s / SP0 };
}

const HEAD = JSON.parse($("#FG").dataset.head);
function head(t) { let i = 0; while (i < HEAD.length - 2 && HEAD[i + 1][0] <= t) i++; const a = HEAD[i], b = HEAD[i + 1], q = cl((t - a[0]) / (b[0] - a[0])); return [lerp(a[1], b[1], q), lerp(a[2], b[2], q), lerp(a[3], b[3], q)]; }
const cmb = $("#cmbg"), dusts = {};
function dust(id, seed, n, box, col) {              // slow motes of dust in the light: drawn on a half-size canvas, every frame from the time alone
  const c = $(id), g = c.getContext("2d"), R = rng(seed), P = Array.from({ length: n }, () => ({ x: R(), y: R(), r: 0.8 + 2.4 * R() * R(), v: 0.012 + 0.03 * R(), w: 0.2 + 0.5 * R(), ph: 6.28 * R(), a: 0.25 + 0.6 * R() }));
  dusts[id] = (t) => { g.clearRect(0, 0, 540, 960); P.forEach((p) => { const y = ((p.y - p.v * t) % 1 + 1) % 1, x = p.x + 0.02 * Math.sin(p.ph + p.w * t * 2), tw = 0.55 + 0.45 * Math.sin(p.ph * 3 + t * (1.5 + p.w * 3));
      const X = (box[0] + x * box[2]) / 2, Y = (box[1] + y * box[3]) / 2, edge = Math.min(1, y * 6, (1 - y) * 6);
      g.globalAlpha = p.a * tw * edge; g.fillStyle = col; g.beginPath(); g.arc(X, Y, p.r, 0, 6.2832); g.fill(); }); };
}
dust("#dustW", 11, 46, [380, 760, 520, 620], "#FFE2A8");
dust("#dustP", 23, 70, [120, 160, 900, 1300], "#FFF2CC");
dust("#dustA", 37, 80, [0, 200, 1080, 1500], "#FFF0C0");

K.each((t) => {
  const inCar = t > CAR[0] && t < CAR[1], inPh = t >= PB, c = car(t), ph = phone(t);
  // ---- where the footage sits: full frame, a card in the row, or the phone's screen
  let g = "none", clipW = "none", clipF = "none", R = 0, B = 0;
  if (inCar) { g = `translate(${cardX(t, 0).toFixed(2)}px,0px) scale(${c.sc.toFixed(5)})`; R = 66 * c.k / c.sc; B = 13 * c.k / c.sc; clipW = `inset(181px 91px round ${R.toFixed(1)}px)`; clipF = `inset(0px round ${R.toFixed(1)}px)`; }
  else if (inPh) g = `translate(0px,${(ph.cy - 960).toFixed(2)}px) scale(${ph.r.toFixed(5)})`;
  st("#camw").transform = g; st("#camw").clipPath = clipW; st("#FG").transform = g; st("#FG").clipPath = clipF;
  st("#frH").borderWidth = B.toFixed(1) + "px"; st("#frH").borderRadius = R.toFixed(1) + "px";
  st("#shH").transform = g; st("#shH").borderRadius = R.toFixed(1) + "px"; st("#shH").opacity = inCar ? c.k.toFixed(3) : 0;
  // the cutout is only the head (an oval that follows it, soft at the rim): the tall word tucks behind the chin and stays in front of the chest
  const pc = cam(t), hd = head(t), hs = (pc[0] * IH / 1920) * hd[2], hx = pc[1] + pc[0] * (IX + (hd[0] / 1080) * IW), hy = pc[2] + pc[0] * (IY + (hd[1] / 1920) * IH);
  st("#cutc").transform = css3(pc);
  st("#cutw").webkitMaskImage = st("#cutw").maskImage = `radial-gradient(ellipse ${(0.8 * hs).toFixed(1)}px ${(0.8 * hs).toFixed(1)}px at ${(hx + 91).toFixed(1)}px ${(hy - 0.2 * hs + 181).toFixed(1)}px, #000 87%, transparent 100%)`;
  st("#world").background = inCar ? "linear-gradient(165deg,#F7F5F0 0%,#ECE8E0 52%,#DDD7CC 100%)" : inPh ? "#060607" : "none";

  // ---- the two illustrated cards
  [["#cW", "#shW", 1], ["#cP", "#shP", 2]].forEach(([id, sh, i]) => { const x = cardX(t, i), vis = inCar && Math.abs(x) < 1500;
    st(id).opacity = vis ? 1 : 0; st(sh).opacity = vis ? c.k.toFixed(3) : 0; if (!vis) return;
    const tr = `translate(${x.toFixed(2)}px,0px) scale(${c.sc.toFixed(5)})`, r = (66 * c.k / c.sc).toFixed(1) + "px";
    st(id).transform = tr; st(id).borderRadius = r; st(sh).transform = tr; st(sh).borderRadius = r;
    const fr = $(id + " .cfr").style; fr.borderWidth = (13 * c.k / c.sc).toFixed(1) + "px"; fr.borderRadius = r; });
  // the row's own speed smears it sideways (the 4x master frames fill in the rest)
  const vx = Math.abs(cardX(t + SUB, 1) - cardX(t, 1)) * 0.5, blurOn = inCar && vx > 0.6;
  if (blurOn) cmb.setAttribute("stdDeviation", vx.toFixed(2) + " 0");
  ["#camw", "#FG", "#cW", "#cP"].forEach((s) => { if (s !== "#camw" || inCar) st(s).filter = blurOn ? "url(#cmb)" : "none"; });

  // ---- the night card is alive: the lamp breathes, the clock's second hand steps, the picture pushes in
  if (t > 7.3 && t < 10.4) { const u = t - 7.4;
    st("#picW").transform = `scale(${(1.0 + 0.022 * u).toFixed(4)}) translate(${(-6 * u).toFixed(2)}px,${(-4 * u).toFixed(2)}px)`;
    st("#lampW").opacity = (0.62 + 0.2 * Math.sin(u * 3.1) + 0.08 * Math.sin(u * 7.3)).toFixed(3); st("#moon").opacity = (0.6 + 0.3 * Math.sin(u * 2.2 + 1)).toFixed(3);
    const n = Math.floor(u / 0.5 + 1e-6), fr = u / 0.5 - n; st("#sech").transform = `rotate(${(96 + 6 * (n + eo(cl(fr / 0.24)))).toFixed(2)}deg)`; dusts["#dustW"](t); }
  // ---- the warm card: the sun beam drifts, two paper planes glide through, dust in the light
  if (t > 9.2 && t < 12.7) { const u = t - 9.3, zz = 1 + 0.07 * ei(win(t, C2[0], C2[1]));
    st("#picP").transform = `scale(${((1.0 + 0.016 * u) * zz).toFixed(4)}) translate(${(5 * u).toFixed(2)}px,${(-5 * u).toFixed(2)}px)`;
    st("#beamP").transform = `translate(${(14 * Math.sin(u * 0.9)).toFixed(2)}px,0px)`; st("#beamP").opacity = (0.75 + 0.25 * Math.sin(u * 1.7)).toFixed(3);
    const f1 = (u + 0.4) / 3.6, f2 = (u - 0.5) / 3.9;
    st("#fly1").transform = `translate(${(-220 + 1500 * f1).toFixed(1)}px,${(1390 - 430 * f1 + 26 * Math.sin(u * 2.3)).toFixed(1)}px) rotate(${(-14 + 7 * Math.sin(u * 2.3 + 1)).toFixed(2)}deg) scale(1.25)`;
    st("#fly2").transform = `translate(${(-320 + 1400 * f2).toFixed(1)}px,${(1700 - 230 * f2 + 20 * Math.sin(u * 1.9 + 2)).toFixed(1)}px) rotate(${(-8 + 6 * Math.sin(u * 1.9)).toFixed(2)}deg) scale(.74)`;
    dusts["#dustP"](t);
    const b = 16 * ei(win(t, C2[0], C2[1])); st("#cP").filter = b > 0.3 ? `blur(${b.toFixed(2)}px)` : blurOn ? "url(#cmb)" : "none"; }

  // ---- the footage: opens out of a soft blur, and comes back into focus out of the amber page
  const cb = 9 * (1 - eo(win(t, 0, 0.5))) + (t > 12.6 && t < 16 ? 14 * (1 - eo(win(t, C3[0], C3[1]))) : 0);
  if (!inCar) st("#camw").filter = cb > 0.3 ? `blur(${cb.toFixed(2)}px)` : "none";

  // ---- the amber page comes up out of a blur, and goes the same way
  const a = win(t, C2[0] + 0.08, C2[1]), b = win(t, C3[0], C3[1] - 0.08), op = sm(cl(a / 0.8)) * (1 - sm(cl((b - 0.2) / 0.8)));
  const am = st("#amber"); am.opacity = op.toFixed(4);
  if (op > 0) { const bl = 18 * (1 - sm(a)) + 14 * ei(b); am.transform = `scale(${((1.07 - 0.07 * eo(a)) * (1 + 0.08 * ei(b))).toFixed(4)})`; am.filter = bl > 0.3 ? `blur(${bl.toFixed(2)}px)` : "none";
    const u = win(t, 12.0, 15.4), v = t - 12.1;                     // inside it everything drifts slowly, nearer things more; the sloop sails across and rides the swell
    st("#ambg").transform = `scale(${(1 + 0.06 * u).toFixed(4)}) rotate(${(1.6 * u).toFixed(3)}deg)`;
    st("#guil").transform = `rotate(${(-2.4 * u).toFixed(3)}deg)`;
    st("#sloop").transform = `translate(${(-46 + 150 * u).toFixed(2)}px,${(7 * Math.sin(v * 2.1)).toFixed(2)}px) rotate(${(-2.2 + 1.6 * Math.sin(v * 2.1 + 0.9)).toFixed(3)}deg)`;
    st("#sea").transform = `translate(${(-70 * u).toFixed(2)}px,${(3 * Math.sin(v * 2.1 + 0.4)).toFixed(2)}px)`;
    st("#bs1").transform = `translate(${(-34 * u).toFixed(2)}px,${(46 * u).toFixed(2)}px) rotate(${(14 + 5 * u).toFixed(2)}deg)`;
    st("#bs2").transform = `translate(${(52 * u).toFixed(2)}px,${(-64 * u).toFixed(2)}px) rotate(${(-12 - 4 * u).toFixed(2)}deg)`;
    st("#am1").transform = `translate(0px,${(-12 * u).toFixed(2)}px)`; dusts["#dustA"](t);
    st("#am1").opacity = (1 - sm(win(t, 14.72, 14.9))).toFixed(3); st("#engs").opacity = (1 - sm(win(t, 14.76, 14.98))).toFixed(3); }   // the words and the boat leave first, so no type crosses the face in the dissolve

  // ---- the phone
  st("#phone").opacity = inPh ? 1 : 0; st("#glass").opacity = inPh ? sm(win(ph.s, 2.3, 1.5)).toFixed(3) : 0;
  if (inPh) { st("#phone").transform = `translate(${(540 - PCX * ph.s).toFixed(2)}px,${(ph.cy - PCY * ph.s).toFixed(2)}px) scale(${ph.s.toFixed(5)})`;
    st("#glass").transform = `translate(${(540 - (SCRW / 2) * ph.s).toFixed(2)}px,${(ph.cy - (SCRH / 2) * ph.s).toFixed(2)}px) scale(${ph.s.toFixed(5)})`; }
  st("#topsh").opacity = inPh ? sm(win(t, PB + 0.5, PB + 1.3)).toFixed(3) : 0;

  // ---- the badge ring turns slowly
  $("#ring1").setAttribute("transform", `rotate(${(14 * (t - 4.6)).toFixed(2)} 100 100)`);

  // ---- the film leaves out of focus
  const q = win(t, OUT[0], OUT[1]), wb = 26 * q * q;
  st("#world").transform = `scale(${(1 + 0.04 * q * q).toFixed(4)})`; st("#world").filter = wb > 0.3 ? `blur(${wb.toFixed(2)}px) brightness(${(1 - 0.3 * q * q).toFixed(3)})` : st("#world").filter;
});

// ---------------- when each group of type is on
const fin = (s, t, d) => tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: d || 0.3, ease: "power1.out", immediateRender: false }, t);
const fout = (s, t, d) => tl.to(s, { opacity: 0, y: -16, filter: "blur(8px)", duration: d || 0.34, ease: "power2.in" }, t);
fin("#T1", 0.06, 0.5); fout("#T1", 1.92, 0.3);
fin("#T2", 2.16); fout("#T2", 5.3, 0.32);
fin("#T3", 5.52); fin("#T3t", 6.4); fout("#l3a", 6.46, 0.26); set(["#T3", "#T3t", "#bdg1", "#halo"], { opacity: 0 }, 8.56);
fin("#T5", 14.96, 0.4); fin("#T6", 16.0); fin("#T6t", 16.4); fin("#T7", 16.98); fout(["#T5", "#T6", "#T6t", "#T7"], 18.28, 0.3);
fin("#T8", 18.7, 0.4);
// the cutout is only on while something sits behind the speaker
fin("#cutw", 4.2, 0.2); set("#cutw", { opacity: 0 }, 8.6);

// ---------------- type: every word arrives on the frame it is said
$$(".w, .aw").forEach((el) => { const t = +el.dataset.t; tl.fromTo(el, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: 0.32, ease: "power3.out", immediateRender: false }, at(t)); });
// the gold script writes itself: each letter's outline is drawn, then it fills; behind it a glow swells and settles.
// The pen starts PEN s before the word so that the first ink is on screen on the frame it is said (a bare trace takes 3 to 4 frames to read)
const PEN = 0.1;
$$(".sl").forEach((el) => { const t = +el.dataset.t - PEN, d = +el.dataset.d; gsap.set(el, { strokeDasharray: 1, strokeDashoffset: 1, strokeOpacity: 0 }); tl.set(el, { strokeOpacity: 1 }, at(t));
  tl.to(el, { strokeDashoffset: 0, duration: d, ease: "power1.out" }, at(t)); tl.to(el, { fillOpacity: 1, duration: Math.max(0.14, d * 0.5), ease: "power1.out" }, at(t) + d * 0.28);
  tl.to(el, { strokeWidth: 5, duration: 0.3, ease: "power1.out" }, at(t) + d); });
$$(".sg").forEach((el) => { const t = +el.dataset.t - PEN, d = +el.dataset.d; tl.to(el, { opacity: 1, duration: d * 0.8, ease: "power1.out" }, at(t) + d * 0.3); });
$$(".scr").forEach((el) => { const t = +el.dataset.t - PEN, d = +el.dataset.dur, g = "#" + el.id + "g";
  tl.fromTo(g, { opacity: 0 }, { opacity: 0.95, duration: d + 0.1, ease: "power2.in", immediateRender: false }, at(t)); tl.to(g, { opacity: 0.4, duration: 0.7, ease: "power2.out" }, at(t) + d + 0.1); });
// the tall caps come up out of a blur
$$(".tw").forEach((el) => { const t = +el.dataset.t; tl.fromTo(el, { opacity: 0, y: 46, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "power3.out", immediateRender: false }, at(t)); });

// ---------------- 1 the badge and the glow behind the speaker
tl.fromTo("#bdg1", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.5, ease: "back.out(1.8)", immediateRender: false }, at(4.8));
tl.fromTo("#halo", { opacity: 0 }, { opacity: 0.6, duration: 0.5, ease: "power2.out", immediateRender: false }, at(4.42)); tl.to("#halo", { opacity: 0.26, duration: 0.9, ease: "power2.out" }, 4.95);
tl.to("#halo", { opacity: 0.5, duration: 0.4, ease: "power2.out" }, at(6.66)); tl.to("#halo", { opacity: 0.22, duration: 0.7, ease: "power2.out" }, 7.08);

// ---------------- 2 the cards: "it's not mess." under "home", with a drawn line under "not"
tl.to("#pl1", { opacity: 0, filter: "blur(6px)", duration: 0.3, ease: "power2.in" }, 11.0);
draw("#und", 11.46, 0.34, "power2.inOut");

// ---------------- 4 the amber page: the marker bar
tl.to("#bar1", { backgroundSize: "100% 58%", duration: 0.5, ease: "power2.out" }, at(12.8));

K.done();
