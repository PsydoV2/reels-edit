// Cyan glow: the timing. One kit footage scene; the film's own scenes are the .ss layers.
// Three scene changes only: soft pixel wipe (3.35), dissolve (6.45), soft pixel wipe (11.40). Everything else eases.
const K = Kit(), { tl, $, $$, at, set, on, drive, rng, E, step } = K;
const W = 1920, H = 1080, st = (s) => $(s).style;
const sm = (t, a, b) => { const x = Math.min(1, Math.max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x); };
const blurIn = (el, t, d, b) => tl.fromTo(el, { opacity: 0, filter: `blur(${b || 8}px)` }, { opacity: 1, filter: "blur(0px)", duration: d || 0.3, ease: "power2.out", immediateRender: false }, at(t));
gsap.set("#S1", { opacity: 1 });

// ---------------- the footage: one camera. The speaker sits left; the frame holds on the face and drifts in slowly ----------------
const FACE = [911, 450], about = (z, dx, dy) => [z, (FACE[0] - 960) * (1 - z) + dx, (FACE[1] - 540) * (1 - z) + (dy || 0)];
K.crop(() => [0, 50]);
K.shot("A", (t) => {
  if (t < 7.5) return about(1.085 + 0.05 * E(-3.2 * t) + 0.007 * t, -236, 12);                                  // opening settle, then a slow push
  return about(1.1 + 0.011 * (t - 11.3) + 0.045 * sm(t, 13.25, 14.6), -236 - 4 * (t - 11.3), 10);               // the return: a touch tighter, pushing into the fade
}, "50% 50%");
// focus: opens soft, pulls sharp again as the second wipe gives the footage back, and falls out of focus under the closing fade
K.each((t) => { let b = 9 * E(-6 * t); if (t > 11.2 && t < 12.6) b = 7 * E(-8 * Math.max(0, t - 11.56)); if (t >= 13.27) b = 20 * sm(t, 13.27, 13.95);
  st("#cam").filter = b > 0.3 ? `blur(${b.toFixed(2)}px)` : "none"; });

// ---------------- the keyword line: thin grotesk lead, serif keyword on a cyan bar that wipes in just before the word ----------------
gsap.set(".kwd .cb, .kd .ub", { scaleX: 0, transformOrigin: "0% 50%" });
const leadIn = (sel) => $$(sel + " .lw").forEach((el) => blurIn(el, +el.dataset.t));
const keyIn = (k, t, first) => { tl.to(k.querySelector(".cb"), { scaleX: 1, duration: first ? 0.5 : 0.36, ease: "power3.out" }, at(t - (first ? 0.2 : 0.1)));
  tl.fromTo(k.querySelector("b"), { opacity: 0, filter: "blur(9px)", x: -10 }, { opacity: 1, filter: "blur(0px)", x: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, at(t)); };

// ---------------- the faint network in the dark side of the frame (slow) ----------------
const NR = rng(5), NODES = Array.from({ length: 26 }, () => ({ a: 150 + NR() * 62, r: 260 + NR() * 900, s: 2.2 + NR() * 3.2, ph: NR() * 6.28, o: 0.3 + NR() * 0.6 }));
function net(cv, t, t0) { const c = cv.getContext("2d"), hx = 2050, hy = 500, grow = 1 - 0.3 * E(-1.6 * Math.max(0, t - t0)); c.clearRect(0, 0, W, H);
  const g = c.createRadialGradient(1965, 520, 0, 1965, 520, 170); g.addColorStop(0, "rgba(70,160,255,.45)"); g.addColorStop(1, "rgba(70,160,255,0)"); c.fillStyle = g; c.fillRect(1700, 300, 220, 440);
  NODES.forEach((n) => { const a = ((n.a + 1.2 * Math.sin(t * 0.35 + n.ph) + 0.3 * (t - t0)) * Math.PI) / 180, r = n.r * (1 + 0.025 * Math.sin(t * 0.6 + n.ph)) * grow, x = hx + r * Math.cos(a), y = hy + r * Math.sin(a);
    const al = Math.min(1, Math.max(0, (x - 900) / 520)) * n.o; if (al <= 0.01) return;
    c.strokeStyle = `rgba(96,170,255,${(al * 0.26).toFixed(3)})`; c.lineWidth = 1.4; c.beginPath(); c.moveTo(hx, hy); c.lineTo(x, y); c.stroke();
    c.fillStyle = `rgba(150,205,255,${(al * 0.75).toFixed(3)})`; c.beginPath(); c.arc(x, y, n.s, 0, 6.2832); c.fill(); }); }
const NETS = [["#S1", -1, 4.4], ["#S4", 11.1, 15]].map(([s, a, b]) => [$(s + " .net"), a, b]);
K.each((t) => NETS.forEach(([cv, a, b]) => { if (t >= a && t <= b) net(cv, t, a); }));

// ---------------- the soft pixel wipe: big blocks fade up in blue from a seed point, the next scene is under them as they fade away ----------------
const CELL = 160, CW = 12, CH = 7, WIPES = [], SCENES = $$(".ss"), COL = ["#3F9BEA", "#2E86DC", "#62B1F3", "#4AA4EE"], wc = $("#wipe").getContext("2d");
const SPREAD = 0.4, IN = 0.14, HOLD = 0.04, OUT = 0.26;
function wipe(t0, from, to, sx, sy, seed) { const R = rng(seed), far = Math.max(...[[0, 0], [W, 0], [0, H], [W, H]].map(([x, y]) => Math.hypot(x - sx, y - sy))), cells = [];
  for (let r = 0; r < CH; r++) for (let c = 0; c < CW; c++) { const d = Math.hypot((c + 0.5) * CELL - sx, (r + 0.5) * CELL - sy) / far, a = t0 + d * SPREAD + (R() - 0.5) * 0.06;
    cells.push({ x: c * CELL, y: r * CELL, a, m: a + IN, col: COL[Math.floor(R() * 4)] }); }
  const lo = Math.min(...cells.map((c) => c.a)), hi = Math.max(...cells.map((c) => c.m)) + HOLD + OUT;
  set(to, { opacity: 1 }, lo - 0.04); set(from, { opacity: 0 }, hi - OUT); WIPES.push({ cells, lo, hi, from: $(from), to: $(to) }); return { lo, hi }; }
K.each((t) => { wc.clearRect(0, 0, W, H); const clip = new Map();
  WIPES.forEach((w) => { if (t < w.lo - 0.06 || t > w.hi + 0.04) return; let pin = "", pout = "";
    w.cells.forEach((c) => { const r = `M${c.x} ${c.y}h${CELL}v${CELL}h${-CELL}z`; if (t >= c.m) pin += r; else pout += r;
      const al = t < c.a ? 0 : t < c.m ? sm(t, c.a, c.m) : 1 - sm(t, c.m + HOLD, c.m + HOLD + OUT);
      if (al > 0.004) { wc.globalAlpha = al; wc.fillStyle = c.col; wc.fillRect(c.x, c.y, CELL, CELL); } });
    wc.globalAlpha = 1; clip.set(w.to, pin ? `path("${pin}")` : "inset(50%)"); clip.set(w.from, pout ? `path("${pout}")` : "inset(50%)"); });
  SCENES.forEach((el) => { el.style.clipPath = clip.get(el) || "none"; }); });
wipe(3.35, "#S1", "#S2", 330, 800, 3);            // starts from the speaker's side of the frame; the line on the right is covered last
wipe(11.4, "#S3", "#S4", 1500, 440, 21);         // starts on the ring; the wall where the last line lands is clear first

// ---------------- S1  We are really no longer a pottery studio.  ->  We are really a hobby studio.  (the same line, changed in place) ----------------
leadIn("#b1"); keyIn($("#k1a"), 1.42, true); keyIn($("#k1b"), 1.64);
{ const dim = (s, o) => tl.to(s, { opacity: o, duration: 0.26, ease: "power1.inOut" }, at(1.98)), lit = (s, t) => tl.to(s, { opacity: 1, duration: 0.2, ease: "power1.out" }, at(t));
  // as the first sentence ends the line dims; "no longer" drops out and "a" closes up to "really"
  dim(["#w0", "#w1", "#w2", "#w5", "#k1s", "#k1m"], 0.34); dim(["#k1a .cb", "#k1b .cb"], 0.4);
  tl.to(["#w3", "#w4"], { opacity: 0, filter: "blur(7px)", duration: 0.3, ease: "power1.in" }, at(1.98));
  // each word lights again on the frame it is said the second time
  lit("#w0", 2.25); lit("#w1", 2.31); lit("#w2", 2.54); lit("#w5", 2.7); lit("#k1m", 3.22); lit("#k1b .cb", 3.2);
  // "pottery" rolls up and out, "hobby" rolls in, the bar stretches to fit
  tl.to("#k1s", { opacity: 0, y: -46, filter: "blur(8px)", duration: 0.3, ease: "power2.in" }, at(2.84) - 0.22);
  tl.fromTo("#k1i", { opacity: 0, y: 46, filter: "blur(8px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.34, ease: "power2.out", immediateRender: false }, at(2.84));
  lit("#k1a .cb", 2.8);
  const ka = $("#k1a"), ks = $("#k1s"), ki = $("#k1i"), w3 = $("#w3"), w5 = $("#w5");
  K.each((t) => { if (t > 4.4) return; const q = sm(t, 2.7, 3.08); ka.style.width = (ks.offsetWidth + (ki.offsetWidth - ks.offsetWidth) * q).toFixed(1) + "px";
    w5.style.transform = `translateX(${(-(w5.offsetLeft - w3.offsetLeft) * sm(t, 2.04, 2.5)).toFixed(1)}px)`; }); }

// ---------------- S2  We're really a hobby studio.  (off-white; orbits draw, the hobbies drift round the words as icon chips) ----------------
$$("#p2 .lw").forEach((el) => blurIn(el, +el.dataset.t));
tl.to("#p2a .ub", { scaleX: 1, duration: 0.5, ease: "power3.out" }, at(4.97) - 0.2);
$$(".kws b").forEach((el) => blurIn(el, +el.dataset.t, 0.34, 10));
["#o0", "#o1"].forEach((s, i) => { const o = $(s), L = Math.ceil(o.getTotalLength()) + 2; o.style.strokeDasharray = L + " " + L; o.style.strokeDashoffset = L;
  K.each((t) => { if (t < 3.3 || t > 7.2) return; o.style.strokeDashoffset = (L * (1 - sm(t, 3.7 + i * 0.25, 5.3 + i * 0.25))).toFixed(1); }); });
{ const ORB = [{ rx: 830, ry: 440, rot: -7, w: 2.6 }, { rx: 640, ry: 318, rot: 6, w: -3.2 }], A0 = [12, 68, 128, 192, 250, 308, 36, 128, 216, 306], CX = 960, CY = 548;
  $$(".chip").forEach((el, i) => { const o = ORB[i < 6 ? 0 : 1], t0 = 4.97 + [0, 3, 6, 1, 8, 4, 2, 7, 5, 9][i] * 0.075, cr = Math.cos((o.rot * Math.PI) / 180), sr = Math.sin((o.rot * Math.PI) / 180);
    K.each((t) => { if (t < 3.3 || t > 7.2) return; const a = ((A0[i] + o.w * (t - 5)) * Math.PI) / 180, ex = o.rx * Math.cos(a), ey = o.ry * Math.sin(a), q = sm(t, t0, t0 + 0.4);
      el.style.opacity = q.toFixed(3); el.style.transform = `translate(${(CX + ex * cr - ey * sr).toFixed(1)}px,${(CY + ex * sr + ey * cr).toFixed(1)}px) scale(${(0.78 + 0.22 * q).toFixed(3)})`; }); }); }
K.each((t) => { if (t < 3.3 || t > 7.2) return; const z = 1 + 0.012 * (t - 3.5) + 0.06 * sm(t, 6.3, 7.1); st("#S2z").transform = `scale(${z.toFixed(4)})`; st("#S2z").transformOrigin = "50% 51%"; });

// ---------------- change 2 (6.45 - 7.0): the off-white scene pushes in and dissolves into the dark one ----------------
tl.fromTo("#S3", { opacity: 0 }, { opacity: 1, duration: 0.56, ease: "power1.inOut", immediateRender: false }, at(6.45)); set("#S2", { opacity: 0 }, 7.06);

// ---------------- S3  Pottery studio, the word pottery, who you sit down with, who you invite, ----------------
const RC = [1390, 540];
K.each((t) => { if (t < 6.3 || t > 12.3) return; const u = t - 6.45, z = 1 + 0.16 * E(-2.4 * Math.max(0, u));
  $("#ringg").setAttribute("transform", `translate(${RC[0]} ${RC[1]}) scale(${z.toFixed(4)})`); $("#arc").setAttribute("transform", `rotate(${(-150 + 26 * u).toFixed(2)})`);
  st("#S3z").transform = `scale(${(1 + 0.006 * Math.max(0, u)).toFixed(4)})`; st("#S3z").transformOrigin = "40% 50%"; });
$$("#S3 .rg span").forEach((el) => blurIn(el, +el.dataset.t));
tl.to("#r1", { opacity: 0.42, duration: 0.4, ease: "power1.inOut" }, at(7.9));
gsap.set("#Rit", { clipPath: "inset(0% 100% 0% 0%)" }); tl.to("#Rit", { clipPath: "inset(0% 0% 0% 0%)", duration: 0.6, ease: "power2.out" }, at(8.16));
// the people: you in the middle appear with "pottery,"; the others wait as dim dots
gsap.set(".nd .ns", { scale: 0.6, transformOrigin: "0px 0px" }); gsap.set(".ln", { opacity: 0 });
tl.to("#you", { opacity: 1, duration: 0.4, ease: "power1.out" }, at(8.16)); tl.to("#you .ns", { scale: 1, duration: 0.6, ease: "power2.out" }, at(8.16));
$$(".nd").forEach((el, i) => { if (el.id === "you") return; tl.to(el, { opacity: 0.4, duration: 0.5, ease: "power1.out" }, at(8.3) + i * 0.035); });
const link = (ln, nd, t, d) => { const p = $(ln), L = Math.ceil(p.getTotalLength()) + 1; p.style.strokeDasharray = L + " " + L; p.style.strokeDashoffset = L;
  set(ln, { opacity: p.classList.contains("fo") ? 0.75 : 1 }, t); drive(at(t), d, (q) => { p.style.strokeDashoffset = (L * (1 - q * q * (3 - 2 * q))).toFixed(1); });
  tl.to(nd, { opacity: 1, duration: 0.3, ease: "power1.out" }, at(t) + d * 0.7); tl.to(nd + " .ns", { scale: 1, duration: 0.4, ease: "power2.out" }, at(t) + d * 0.7);
  tl.to(nd + " .nb", { attr: { fill: "#2F6FE8" }, duration: 0.3 }, at(t) + d * 0.7); };
[9.03, 9.19, 9.42, 9.6, 9.77, 9.9].forEach((t, i) => link("#lh" + i, "#nh" + i, t, 0.36));           // who you sit down with: one person per word
for (let i = 0; i < 12; i++) link("#lf" + i, "#nf" + i, 10.88 + [0, 5, 9, 2, 7, 11, 4, 1, 8, 3, 10, 6][i] * 0.012, 0.38);   // who you invite: the lines reach out past the ring

// ---------------- S4  but we don't lose that.  then the frame falls out of focus and fades before the next sentence ----------------
leadIn("#b4"); keyIn($("#b4 .kwd"), 13.05, true);
tl.to("#fade", { opacity: 1, duration: 0.62, ease: "power1.inOut" }, 13.9);

K.done();
