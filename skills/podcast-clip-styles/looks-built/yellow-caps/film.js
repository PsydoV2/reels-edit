// Yellow caps: the timing. One footage scene; the changes (written clock, see CLOCK in film.py):
//   0  0.33  the film opens on the speaker out of a soft blur, settling back
//   1  2.20  a torn paper edge sweeps right to left across the whole frame. Behind it the speaker has moved left and the paint
//            brushes stand on torn paper behind them. A camera cut in your clip can hide under this sweep: put it at 2.2 to 3.0
//   2  3.95  the camera slides the other way: the brushes leave, a truck comes in behind the speaker on the left
//   3  5.25  the truck slides off and the speaker is centred again
//   4  6.67  a short defocus while the caption changes. A second camera cut can hide here: see CARRY
//   5  8.06  a second paper edge sweeps left to right and leaves the grey studio: a house model with brackets and thin scan lines,
//            which shrinks into the first row of a list of neighbours; pills turn to Booked, the ground darkens to one lit row
//   6 10.66  one camera travel down the ground to a website window (it tilts flat as it arrives): brackets draw on, a scan bar, a
//            cursor glides to the yellow button and presses it, a slow push
//   7 12.36  the window rides an arc down while the ground leaves behind a paper edge; the window lands as the first of three cards over the chest
//   8 16.38  the cards leave in a slice glitch, the film goes out of focus and a thin yellow scan line passes down
// The times below are on the written clock, T0 later than film time; everything is moved T0 earlier where it meets the kit
// (at, set, on and the per-frame hook).
const K = Kit(), { tl, $, $$, rng } = K, T0 = 8 / 24;
const at = (t) => K.at(t - T0), set = (s, v, t) => K.set(s, v, t - T0), on = (s, a, b) => K.on(s, a - T0, b === undefined ? b : b - T0);
const st = (s) => $(s).style, cl = (x) => Math.max(0, Math.min(1, x)), lerp = (a, b, q) => a + (b - a) * q, PI = Math.PI;
const win = (t, a, b) => cl((t - a) / (b - a)), sm = (x) => x * x * (3 - 2 * x), s5 = (x) => x * x * x * (x * (6 * x - 15) + 10);
const eo = (x) => 1 - Math.pow(1 - x, 3), eo5 = (x) => 1 - Math.pow(1 - x, 5), ei = (x) => x * x, as = (x) => sm(Math.pow(x, 0.7));     // as: leaves quickly, settles slowly
const END = K.END, F24 = 1 / 24;
const SW1 = [2.2, 3.0], SW2 = [8.06, 8.76], MOVE = [10.66, 11.44], PUSH = [11.8, 12.46], SW3 = [12.44, 13.1], BACK = [12.36, 13.0], GLT = 16.375, OUT = [16.4, 16.6667];

// Things that move fast get a blur along their path, sized to how far they travel in one of the four renders behind each film frame
// (the kit does this for slide(); this is the same for things placed by hand). mbf(pad) -> f(vx, vy): the CSS filter to set.
const SUB = K.SUB || 1 / 240; let mbn = 0;
function mbf(pad) { const id = "ymb" + mbn++, ns = "http://www.w3.org/2000/svg", f = document.createElementNS(ns, "filter"), g = document.createElementNS(ns, "feGaussianBlur");
  f.setAttribute("id", id); f.setAttribute("x", -pad + "%"); f.setAttribute("y", -pad + "%"); f.setAttribute("width", 100 + 2 * pad + "%"); f.setAttribute("height", 100 + 2 * pad + "%");
  f.setAttribute("color-interpolation-filters", "sRGB"); f.appendChild(g); $("#kitdefs").appendChild(f);
  return (vx, vy) => { if (vx + vy < 0.6) return ""; g.setAttribute("stdDeviation", vx.toFixed(2) + " " + vy.toFixed(2)); return `url(#${id})`; }; }
const spd = (fn, t) => 0.5 * Math.abs(fn(t + SUB) - fn(t));
// the three paper sweeps: where the torn edge is (each crosses the whole frame, from just outside it to just outside it)
const X1 = (t) => lerp(1380, -40, sm(win(t, SW1[0], SW1[1]))), X2 = (t) => lerp(-100, 1290, sm(win(t, SW2[0], SW2[1]))), Y3 = (t) => lerp(80, 2250, sm(win(t, SW3[0], SW3[1])));
const fS1 = mbf(20), fS2 = mbf(20), fS3 = mbf(20), fBW = mbf(40), fScan = mbf(30), fHbar = mbf(30), fCur = mbf(120);

// ---------------- how the footage is framed. The plate (1080 x 1920) sits in #cam at x -101.8..1181.8, y -181..2101
// when the zoom is 1; S0 shows all of it. place(k, u, v, X, Y): zoom k, the point (u, v) of the plate held at (X, Y).
const IX = -101.8, IY = -181, IW = 1283.6, IH = 2282, S0 = 0.8414;
function place(k, u, v, X, Y) { const s = S0 * k; let tx = X - s * (IX + u * IW), ty = Y - s * (IY + v * IH);
  tx = Math.min(-s * IX, Math.max(1080 - s * (IX + IW), tx)); ty = Math.min(-s * IY, Math.max(1920 - s * (IY + IH), ty)); return [s, tx, ty]; }
// The camera never sits still. Shot A settles back and then pushes slowly (it carries on under the paper sweep, on the far side).
// Shot B pushes, then pulls back into the defocus at CUT2; shot C goes on, then pushes again.
// CARRY: with a camera cut at CUT2 where the speaker is smaller afterwards, set it to how much (0.06 = 6 %). Shot C then starts that
// much closer, so the size carries across the cut, and it keeps pulling back at the speed shot B had. 0 = no cut there.
const CUT2 = 160 / 24, CARRY = 0;
const camA = (t) => 1.0 + 0.05 * (1 - eo(win(t, T0, 1.5))) + 0.022 * sm(win(t, 0.9, SW1[1]));
function camk(t) { const n = Math.floor(t * 24 + 1e-6);
  if (t < SW1[0] - 1e-6) return camA(t);
  if (n < 160) return 1.012 + 0.04 * sm(win(t, SW1[0], 5.9)) - 0.052 * ei(win(t, 6.2, CUT2));
  if (t < 10.7) return 1.0 + CARRY * (1 - eo(win(t, CUT2, CUT2 + 0.85))) + 0.035 * sm(win(t, 7.2, 9.2));
  return 1 + 0.045 * sm(win(t, 12.3, 16.9)); }
const camW = (t) => (t < 10.7 ? place(camk(t), 0.5, 585 / 1920, 540, 585) : place(camk(t), 0.5, 470 / 1920, 540, 470)), cam = (t) => camW(t + T0);
K.shot("A", cam, "0% 0%");
const slideW = (sel, fn) => K.slide(sel, (t) => fn(t + T0)), tf = (p) => `translate(${p[1].toFixed(2)}px,${p[2].toFixed(2)}px) scale(${p[0].toFixed(5)})`;

// ---------------- 1-3 the pictures behind the speaker. The camera slides are baked into the footage (project.json "media" -> "slide").
const offR = (t) => 90 * (1 - eo(win(t, SW1[0] + 0.1, SW1[0] + 1.25))) + 740 * s5(win(t, 3.95, 4.62));          // settles in behind the sweep; leaves to the right
const offL = (t) => -640 * (1 - eo5(win(t, 4.02, 5.0))) - 640 * s5(win(t, 5.25, 5.92));
on("#pRs", SW1[0], 4.64); on("#pLs", 4.0, 5.94); on("#cutw", SW1[0], 6.25);
on("#oa", SW1[0] - 0.08, SW1[1] + 0.02); on("#sw1", SW1[0] - 0.08, SW1[1] + 0.02);
slideW("#pRs", (t) => [offR(t), 0]); slideW("#pLs", (t) => [offL(t), 0]);
tl.to("#pRu", { scaleX: 1, duration: 0.45, ease: "power2.out" }, at(3.04)); tl.to("#pLu", { scaleX: 1, duration: 0.45, ease: "power2.out" }, at(4.98));     // a thin yellow line draws under each label

// ---------------- 5 the studio, the house and the list
on("#Gc2", SW2[0] - 0.04, SW3[1] + 0.04); on("#sw2", SW2[0] - 0.04, SW2[1] + 0.04); on("#sw3", SW3[0] - 0.04, SW3[1] + 0.04);
gsap.set("#hbrk", { opacity: 0 }); set("#hbrk", { opacity: 1 }, 8.5); $$("#hbrk .bk").forEach((p, i) => K.draw(p, 8.52 - T0 + 0.07 * i, 0.3)); tl.to("#hbrk", { opacity: 0, duration: 0.2, ease: "power1.in" }, at(9.04));
const pmove = (t) => as(win(t, MOVE[0], MOVE[1])), scrollY = (t) => -150 * sm(win(t, 8.9, MOVE[1])), rowE = (i, t) => eo(win(t, 9.1 + 0.045 * i, 9.7 + 0.045 * i));
slideW("#LW", (t) => [0, -2450 * pmove(t)]); slideW("#LW2", (t) => [0, -2450 * pmove(t)]);
const NR = $$("#rows .row").length;
[9.56, 9.68, 9.8, 9.92, 10.04].forEach((t, i) => { tl.to("#p1_" + i, { opacity: 1, duration: 0.1, ease: "none" }, at(t));
  tl.fromTo($("#p1_" + i).parentNode, { scale: 1.2 }, { scale: 1, duration: 0.34, ease: "power2.out", immediateRender: false }, at(t)); });      // each pill flips with a small pulse
const MO = $$(".mote").map((el, i) => { const R = rng(900 + i * 37); return { el, ax: 8 + 22 * R(), ay: 6 + 14 * R(), ph: 6.28 * R(), sp: 0.5 + 0.9 * R(), vy: 10 + 26 * R() }; });

// ---------------- 6-7 the website window, which becomes the first card. Its WEBSITE label rides with it from the word on.
set("#BWs", { opacity: 1 }, MOVE[0]);
slideW("#BWs", (t) => [0, 1560 * (1 - pmove(t))]);
const BWX = 160, BWY = 456, BP = [380, -185], PUSHK = 1.14, CS = 246 / 794, FIN = [112 + 123, 1172 + (984 * CS) / 2];
function bw(t) { const a = sm(win(t, PUSH[0], PUSH[1])), b = s5(win(t, BACK[0], BACK[1])), s1 = lerp(1, PUSHK, a) * (1 + 0.014 * sm(win(t, MOVE[1] - 0.2, PUSH[0] + 0.2)));
  const c1 = [BWX + BP[0] * (1 - s1) + 380 * s1, BWY + BP[1] * (1 - s1) + 475 * s1], s = Math.exp(lerp(Math.log(s1), Math.log(CS), b));
  const cx = lerp(c1[0], FIN[0], Math.pow(b, 1.6)), cy = lerp(c1[1], FIN[1], Math.pow(b, 0.6));          // down first, then across: an arc that keeps the window under the paper edge until it is below the chin
  return { s, cx, cy, tx: cx - BWX - 380 * s, ty: cy - BWY - 475 * s, a, b }; }
gsap.set("#t1", { opacity: 0 }); tl.fromTo("#t1", { opacity: 0, y: 44, filter: "blur(14px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.36, ease: "power2.out", immediateRender: false }, at(11.2));
gsap.set("#wbrk", { opacity: 0 }); set("#wbrk", { opacity: 1 }, 11.3); $$("#wbrk .bk").forEach((p, i) => K.draw(p, 11.32 - T0 + 0.07 * i, 0.3)); tl.to("#wbrk", { opacity: 0, duration: 0.22, ease: "power1.in" }, at(12.2));

// ---------------- 8 the slice glitch: the cards are shown once more as horizontal slices that slide apart, a new offset every 24th of a second
set("#cardsG", { opacity: 0 }, GLT); set("#GL", { opacity: 1 }, GLT);
const GA = [12, 40, 78, 120, 165, 210], GO = [1, 0.92, 0.74, 0.5, 0.24, 0], NS = $$("#GL .gs").length;
const GLW = [["#gy1", 2.02, 0.5], ["#gy2", 6.1, 0.42], ["#gy3", 7.96, 0.44], ["#gy4", 15.3, 0.5]];      // one pass of light across each yellow phrase, just after its last word
const CGL = [["#gl1", 13.16, 0.5], ["#gl2", 13.42, 0.5], ["#gl3", 15.74, 0.5]];                          // a white glint across each card once it is down

K.each((tk) => { const t = tk + T0;
  st("#cutc").transform = tf(camW(t));
  // ---- the footage: opens out of a soft blur; a short defocus at CUT2; soft under the studio and back as it clears
  const u2 = win(t, SW2[0], SW2[1]), u3 = win(t, SW3[0], SW3[1]);
  const fb = 10 * (1 - eo(win(t, T0, T0 + 0.4))) + 13 * Math.exp(-Math.pow((t - CUT2) / 0.105, 2)) + (t < 11 ? 9 * sm(u2) : 10 * (1 - sm(win(t, SW3[0], SW3[1] + 0.12))));
  st("#camw").filter = fb > 0.25 ? `blur(${fb.toFixed(2)}px)` : "none";
  // ---- paper sweep 1: the old shot on the far (left) side of the torn edge, drifting the same way, a touch soft as it goes
  if (t >= SW1[0] - 0.12 && t <= SW1[1] + 0.05) { const u = win(t, SW1[0], SW1[1]), X = X1(t);
    st("#oa").transform = `translateX(${X.toFixed(2)}px)`; st("#oai").transform = `translateX(${(-X).toFixed(2)}px)`; st("#sw1").transform = `translateX(${X.toFixed(2)}px)`;
    $("#sw1").firstChild.style.filter = `${fS1(spd(X1, t), 0)} drop-shadow(-16px 8px 22px rgba(0,0,0,.44))`;
    st("#oac").transform = tf(place(camA(t), 0.5, 585 / 1920, 540, 585)); st("#oac").filter = u > 0.05 ? `blur(${(4 * u * u).toFixed(2)}px)` : "none"; }
  // ---- the pictures: a slow push inside each photo, and the photo lags its torn edge a little as the panel moves (depth)
  st("#pRi").transform = `translateX(${(-0.07 * offR(t)).toFixed(2)}px) scale(${(1.13 - 0.07 * sm(win(t, SW1[0], 4.6))).toFixed(4)})`;
  st("#pLi").transform = `translateX(${(-0.07 * offL(t)).toFixed(2)}px) scale(${(1.13 - 0.07 * sm(win(t, 4.0, 5.9))).toFixed(4)})`;
  // ---- the light that crosses each yellow phrase once
  GLW.forEach(([s, a, d]) => { const u = win(t, a, a + d), e = st(s); if (u <= 0 || u >= 1) { e.opacity = "0"; return; }
    const p = -18 + 136 * sm(u); e.opacity = "1"; e.webkitMaskImage = e.maskImage = `linear-gradient(100deg,transparent ${(p - 14).toFixed(1)}%,#000 ${p.toFixed(1)}%,transparent ${(p + 14).toFixed(1)}%)`; });

  // ---- the studio
  if (t >= SW2[0] - 0.06 && t <= SW3[1] + 0.06) {
    const x2 = X2(t), y3 = Y3(t), p = pmove(t);
    st("#Gc2").transform = `translateX(${x2.toFixed(2)}px)`; st("#Gi2").transform = `translateX(${(-x2).toFixed(2)}px)`; st("#sw2").transform = `translateX(${x2.toFixed(2)}px)`;
    st("#Gc3").transform = `translateY(${y3.toFixed(2)}px)`; st("#Gi3").transform = `translateY(${(-y3).toFixed(2)}px)`; st("#sw3").transform = `translateY(${y3.toFixed(2)}px)`;
    $("#sw2").firstChild.style.filter = `${fS2(spd(X2, t), 0)} drop-shadow(16px 8px 22px rgba(0,0,0,.44))`; $("#sw3").firstChild.style.filter = `${fS3(0, spd(Y3, t))} drop-shadow(0 -14px 22px rgba(0,0,0,.44))`;
    st("#G").transform = `scale(${(1.035 - 0.035 * eo(win(t, SW2[0], SW2[1] + 0.7)) + 0.006 * Math.max(0, t - 9.1)).toFixed(5)})`;
    st("#motes").transform = `translateY(${(-700 * p).toFixed(2)}px)`;
    MO.forEach((m) => { m.el.style.transform = `translate(${(m.ax * Math.sin(t * m.sp + m.ph)).toFixed(2)}px,${(-m.vy * (t - 8) + m.ay * Math.cos(t * m.sp * 0.7 + m.ph)).toFixed(2)}px)`; });
    // the house model: settles in as the sweep uncovers it, turns a little, thin scan lines pass down it, then it rides an arc into the first row's avatar
    const sc = scrollY(t), e0 = rowE(0, t), rs = 0.9 + 0.1 * e0, hin = eo(win(t, SW2[0] + 0.15, SW2[0] + 1.0)), hs = s5(win(t, 9.1, 9.64));
    const tg = [525 - 309 * rs, 586 + 160 * (1 - e0) + sc], hx = lerp(540, tg[0], Math.pow(hs, 0.8)), hy = lerp(897 + 26 * (1 - hin), tg[1], Math.pow(hs, 1.5)), hk = Math.exp(lerp(Math.log(0.94 + 0.06 * hin), Math.log(0.11), hs));
    const H = st("#HS"); H.transform = `translate(${(hx - 540).toFixed(2)}px,${(hy - 897).toFixed(2)}px) scale(${hk.toFixed(5)})`; H.opacity = (1 - win(hs, 0.88, 1)).toFixed(3);
    st("#hp").transform = `perspective(1400px) rotateY(${((-10 + 17 * sm(win(t, SW2[0] + 0.2, 9.3))) * (1 - hs)).toFixed(3)}deg)`;
    st("#hsh").opacity = (hin * (1 - win(hs, 0, 0.4))).toFixed(3);
    const hq0 = win(t, 8.56, 9.06), hq = 0.5 * (hq0 + sm(hq0)), bar = st("#hbar"), by = 640 * hq, hl = st("#hlines");
    bar.transform = `translateY(${(-110 + by).toFixed(2)}px)`; bar.filter = fHbar(0, spd((x) => { const q = win(x, 8.56, 9.06); return 320 * (q + sm(q)); }, t)); bar.opacity = (sm(win(t, 8.54, 8.62)) * (1 - sm(win(t, 9.0, 9.1)))).toFixed(3);
    hl.webkitMaskImage = hl.maskImage = `linear-gradient(to bottom,transparent ${(by - 230).toFixed(1)}px,#000 ${by.toFixed(1)}px,transparent ${(by + 1).toFixed(1)}px)`; hl.opacity = (0.95 * (1 - sm(win(t, 9.0, 9.14)))).toFixed(3);      // the thin lines trail behind the bar and fade
    st("#avh").opacity = sm(win(hs, 0.84, 1)).toFixed(3); $("#row0").firstChild.style.transform = `scale(${(1 + 0.16 * Math.sin(PI * win(t, 9.58, 9.86))).toFixed(4)})`;
    // the rows: each comes up from further away (smaller and soft), sharpening as it lands
    st("#rows").transform = st("#rows2").transform = `translateY(${sc.toFixed(2)}px)`;
    for (let i = 0; i < NR; i++) { const e = rowE(i, t), r = st("#row" + i); r.opacity = cl(e * 1.5).toFixed(3); r.transform = `translateY(${(160 * (1 - e)).toFixed(2)}px) scale(${(0.9 + 0.1 * e).toFixed(4)})`; r.filter = e < 0.985 ? `blur(${(6 * (1 - e)).toFixed(2)}px)` : "none"; }
    // the ground darkens and one row stays lit: it lifts 6 px and its glow grows
    const dk = sm(win(t, 10.16, 10.44)) * (1 - sm(win(t, MOVE[0], MOVE[0] + 0.32))); st("#dk").opacity = dk.toFixed(4); st("#LW2").opacity = cl(dk * 6).toFixed(3);
    const L = st("#litrow"); L.transform = `translateY(${(-6 * dk).toFixed(2)}px)`; L.boxShadow = `0 0 ${(60 + 50 * dk).toFixed(0)}px rgba(255,255,255,${(0.2 + 0.3 * dk).toFixed(3)}),0 ${(10 + 10 * dk).toFixed(0)}px 34px rgba(0,0,0,.4)`;
  }
  // ---- the window: arrives tilted and settles flat, a slow push (it grows down from its label, which stays inside the phone safe area), then an arc down into the first card slot
  if (t >= MOVE[0] - 0.02) { const w = bw(t), w2 = bw(t + SUB), B = st("#BW"), p = pmove(t);
    st("#BWg").transform = `translate(${w.tx.toFixed(2)}px,${w.ty.toFixed(2)}px) scale(${w.s.toFixed(5)})`;
    const tin = 1 - eo(win(t, MOVE[0] + 0.15, MOVE[1] + 0.4)), arc = Math.sin(PI * w.b);
    st("#BWt").transform = `perspective(2200px) rotateX(${(14 * tin + 5 * arc).toFixed(3)}deg) rotateY(${(-9 * tin + 15 * arc).toFixed(3)}deg) rotateZ(${(-4 * arc).toFixed(3)}deg)`;
    B.borderRadius = lerp(28, 64, w.b).toFixed(1) + "px"; { const dx = Math.abs(w2.cx - w.cx), dy = Math.max(Math.abs(w2.cy - w.cy), Math.abs(w2.cy - 575 * w2.s - (w.cy - 575 * w.s)), Math.abs(w2.cy + 475 * w2.s - (w.cy + 475 * w.s)));      // its label and its foot move further than its middle while it shrinks
      st("#BWt").filter = fBW((0.9 * dx) / w.s, (0.9 * dy) / w.s) || "none"; }
    B.boxShadow = `0 0 0 ${(17 * w.b).toFixed(1)}px #fff, 0 ${lerp(30, 58, w.b).toFixed(0)}px ${lerp(90, 140, w.b).toFixed(0)}px rgba(0,0,0,${lerp(0.22, 0.42, w.b).toFixed(3)})`;
    $$("#BW .heroimg")[0].style.transform = `scale(${(1.1 - 0.1 * sm(win(t, MOVE[0], BACK[0]))).toFixed(4)})`;
    const ws = st("#wsh"); ws.opacity = (p * (1 - sm(win(t, BACK[0], BACK[0] + 0.24)))).toFixed(3); ws.transform = `translateY(${(1500 * (1 - p) + 159 * w.a).toFixed(2)}px) scale(${(1 + 0.12 * w.a).toFixed(4)})`;
    // the scan bar with its trailing glow
    const scy = (x) => { const q = win(x, 11.42, 12.14); return -262 + 615 * (q + sm(q)); }, S = st("#scan"); S.transform = `translateY(${scy(t).toFixed(2)}px)`; S.filter = fScan(0, spd(scy, t)) || "none"; S.opacity = (sm(win(t, 11.4, 11.5)) * (1 - sm(win(t, 12.06, 12.2)))).toFixed(3);
    st("#tint").opacity = (0.9 * sm(win(t, 11.42, 11.62)) * (1 - sm(win(t, 11.8, 12.2)))).toFixed(3);
    // the cursor glides to the button and presses it: the button dips, a ring spreads
    const cux = (x) => lerp(640, 186, s5(win(x, 11.5, 12.02))) - 4, cuy = (x) => { const c = s5(win(x, 11.5, 12.02)); return lerp(900, 722, c) - 46 * Math.sin(PI * c) - 4; }, pr = sm(win(t, 12.04, 12.1)) * (1 - sm(win(t, 12.14, 12.28))), C = st("#cur");
    C.opacity = (sm(win(t, 11.46, 11.62)) * (1 - sm(win(t, 12.28, 12.42)))).toFixed(3);
    C.transform = `translate(${cux(t).toFixed(2)}px,${cuy(t).toFixed(2)}px) scale(${(1 - 0.1 * pr).toFixed(4)})`; C.transformOrigin = "0 0"; C.filter = `${fCur(spd(cux, t), spd(cuy, t))} drop-shadow(0 5px 7px rgba(0,0,0,.35))`;
    const bt = $$("#BW .btn")[0].style; bt.transform = `scale(${(1 - 0.06 * pr).toFixed(4)})`; bt.filter = pr > 0.02 ? `brightness(${(1 - 0.08 * pr).toFixed(3)})` : "none";
    const r = win(t, 12.06, 12.52), rp = st("#rip"); rp.opacity = r > 0 && r < 1 ? (0.85 * (1 - r)).toFixed(3) : "0"; rp.transform = `scale(${(1 + 4.6 * eo(r)).toFixed(4)})`; }
  // ---- the cards: a glint across each once, and they breathe a little while they are down
  CGL.forEach(([s, a, d]) => { const u = win(t, a, a + d), e = st(s); e.opacity = u > 0 && u < 1 ? Math.sin(PI * u).toFixed(3) : "0"; e.transform = `translateX(${lerp(-110, 200, sm(u)).toFixed(2)}%) skewX(-16deg)`; });
  st("#cardsG").transform = `translateY(${(2.5 * Math.sin(1.7 * (t - 13.2)) * sm(win(t, 13.2, 14)) * (1 - sm(win(t, GLT - 0.5, GLT)))).toFixed(2)}px)`;
  st("#shade2").opacity = (0.8 * sm(win(t, 12.7, 13.2)) * (1 - win(t, GLT, GLT + 0.12))).toFixed(3);
  // ---- the slice glitch
  if (t >= GLT - 1e-4) { const n = Math.floor((t - GLT) / F24 + 1e-4);
    for (let i = 0; i < NS; i++) { const R = rng(4000 + i * 131 + n * 977), a = R(), b = R(), g = st("#gs" + i);
      if (n >= GA.length) { g.opacity = 0; continue; }
      g.transform = `translate(${((2 * a - 1) * GA[n] * (i % 2 ? 1 : -1) * (0.45 + 0.55 * b)).toFixed(1)}px,0px)`; g.opacity = (b < 0.14 * n ? 0 : GO[n]).toFixed(2); } }
  // ---- the film leaves out of focus, with one thin yellow scan line passing down
  const q = win(t, OUT[0], OUT[1]);
  if (q > 0) { st("#world").transform = `scale(${(1 + 0.04 * q * q).toFixed(4)})`; st("#world").filter = `blur(${(30 * Math.pow(q, 1.5)).toFixed(2)}px) brightness(${(1 - 0.45 * q * q).toFixed(3)})`; }
  // (it crosses the frame in 0.3 s, far too fast to blur into anything but a haze, so it is placed once per film frame and stays a crisp thin line)
  const tq = Math.floor((t - T0) * 60 + 0.1) / 60 + T0, el = win(tq, 16.36, 16.66), E = st("#endl"); E.opacity = el > 0 && el < 1 ? Math.min(1, 4 * Math.sin(PI * el)).toFixed(3) : "0"; E.transform = `translateY(${lerp(-10, 1930, sm(el)).toFixed(1)}px)`;
});

// ---------------- type: every word arrives on the frame it is said, rising out of a small blur
$$(".w").forEach((el) => { const t = +el.dataset.t;                                           // data-t is already film time
  if (el.closest(".tag")) tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: 0.08, ease: "none", immediateRender: false }, K.at(t));        // a word on a card label is simply there when its label lands
  else tl.fromTo(el, { opacity: 0, y: 14, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.34, ease: "power2.out", immediateRender: false }, K.at(t)); });
$$(".cw").forEach((el) => tl.fromTo(el, { scaleX: 1.07 }, { scaleX: 1, duration: 1.0, ease: "power2.out", immediateRender: false }, K.at(+el.querySelector(".w").dataset.t)));   // the white line tracks in (a width change: letter-spacing itself snaps to whole pixels in the renderer)
// a caption swap is a crossfade with a 12 px slide: the old group goes up and out while the new words come up
const fout = (s, t) => tl.to(s, { opacity: 0, y: -12, duration: 0.32, ease: "power2.inOut" }, t - T0);
fout("#c1", 5.2); fout("#c2", 6.42); set("#c3", { opacity: 0 }, SW2[1] + 0.02); set("#shade", { opacity: 0 }, SW2[1] + 0.02);            // the third caption is wiped by the paper sweep
tl.fromTo("#c2", { y: 12 }, { y: 0, duration: 0.5, ease: "power2.out", immediateRender: false }, at(5.5)); tl.fromTo("#c3", { y: 12 }, { y: 0, duration: 0.5, ease: "power2.out", immediateRender: false }, at(6.73));
tl.to("#shade", { opacity: 1, duration: 0.5, ease: "power1.out" }, 0.36 - T0);

// ---------------- the two cards that pop in (a small tilt that settles, no overshoot) and their labels
const pop = (s, t) => { tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: 0.14, ease: "none", immediateRender: false }, at(t));
  tl.fromTo(s, { scale: 0.8, y: 28, rotationY: -26, rotationX: 10, transformPerspective: 900 }, { scale: 1, y: 0, rotationY: 0, rotationX: 0, duration: 0.6, ease: "power3.out", immediateRender: false, transformOrigin: "50% 60%" }, at(t)); };
const tagin = (s, t) => { tl.fromTo(s, { opacity: 0, y: 12, scale: 0.9 }, { opacity: 1, y: 0, scale: 1, duration: 0.36, ease: "power3.out", immediateRender: false }, at(t)); };
pop("#k2", 13.1); tagin("#t2", 13.1); pop("#k3", 15.45); tagin("#t3", 15.45);

K.done();
