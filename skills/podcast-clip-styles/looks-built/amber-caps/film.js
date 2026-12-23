// Amber caps: the timing. One footage scene; four sub-scenes, three soft changes.
const K = Kit(), { tl, $, $$, at, set, on, drive, E, draw } = K;
const st = (s) => $(s).style, cl = (x) => Math.max(0, Math.min(1, x)), lerp = (a, b, q) => a + (b - a) * q;
const win = (t, a, b) => cl((t - a) / (b - a)), sm = (x) => x * x * (3 - 2 * x), io = (x) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2), eo = (x) => 1 - Math.pow(1 - x, 3), ei = (x) => x * x * x;

// ---------------- the three scene changes (each a soft push through a blur, 0.6 to 0.7 s) and the way in and out of the film
const C1 = [3.20, 3.92], C2 = [8.90, 9.56], C3 = [13.34, 14.00], OUT = [18.22, 18.96];

// ---------------- how the footage is framed: the face (FU, FV) held at frame point (X, Y) at zoom s, always drifting in slowly
const PW = 2282.7, PH = 1284, PX0 = -181.35, PY0 = -102, FU = 0.56, FV = 0.34;
function place(s, X, Y) { let tx = X - s * (FU * PW + PX0), ty = Y - s * (FV * PH + PY0);
  tx = Math.max(1920 - s * 2082, Math.min(s * 162, tx)); ty = Math.max(1080 - s * 1182, Math.min(s * 102, ty)); return [s, tx, ty]; }
const S1 = (t) => [1.10 + 0.010 * t, 1310, 404], S2 = (t) => [1.20 + 0.009 * (t - 3.9), 960, 430], S4 = (t) => [1.10 + 0.010 * (t - 13.6), 1352, 410];
K.shot("A", (t) => {
  if (t < 9.6) { const q = io(win(t, C1[0], C1[1])), a = S1(t), b = S2(t), k = 1 + 0.06 * ei(win(t, C2[0], C2[1]));       // 1 the speaker right, 2 centred; then a push into the board
    return place(lerp(a[0], b[0], q) * k, lerp(a[1], b[1], q), lerp(a[2], b[2], q)); }
  const p = S4(t); return place(p[0] * (1 + 0.05 * (1 - eo(win(t, C3[0], C3[1])))), p[1], p[2]);                         // 4 right again, settling out of the board
}, "0% 0%");

K.each((t) => {
  // the footage: opens out of a soft blur, softens a touch while it reframes, goes out of focus under the board
  const cb = 9 * (1 - eo(win(t, 0, 0.5))) + 4 * Math.sin(Math.PI * win(t, C1[0], C1[1])) + (t < 9.6 ? 16 * ei(win(t, C2[0], C2[1])) : 14 * (1 - eo(win(t, C3[0], C3[1]))));
  st("#camw").filter = cb > 0.3 ? `blur(${cb.toFixed(2)}px)` : "none";
  // the board dissolves in out of a blur, and out the same way
  const a = win(t, C2[0] + 0.06, C2[1]), b = win(t, C3[0], C3[1] - 0.06), op = sm(cl(a / 0.8)) * (1 - sm(cl((b - 0.2) / 0.8)));
  const g = st("#board"); g.opacity = op.toFixed(4);
  if (op > 0) { const bl = 18 * (1 - sm(a)) + 14 * ei(b); g.transform = `scale(${((1.07 - 0.07 * eo(a)) * (1 + 0.08 * ei(b))).toFixed(4)})`; g.filter = bl > 0.3 ? `blur(${bl.toFixed(2)}px)` : "none"; }
  // the film leaves out of focus
  const q = win(t, OUT[0], OUT[1]), wb = 30 * q * q;
  st("#world").transform = `scale(${(1 + 0.04 * q * q).toFixed(4)})`; st("#world").filter = wb > 0.3 ? `blur(${wb.toFixed(2)}px) brightness(${(1 - 0.22 * q * q).toFixed(3)})` : "none";
  // the shades behind the type come and go slowly
  st("#sh1").opacity = (sm(win(t, 0, 0.7))).toFixed(3); st("#sh4").opacity = sm(win(t, 13.7, 14.5)).toFixed(3);
  st("#u2shade").opacity = (sm(win(t, 3.5, 4.3)) * (1 - win(t, 9.5, 9.6))).toFixed(3);
});

// ---------------- when each group is on
gsap.set("#T1", { opacity: 1 }); tl.to("#T1", { opacity: 0, x: -46, filter: "blur(10px)", duration: 0.42, ease: "power2.in" }, at(C1[0]) - 0.04);   // 1 leaves as the camera starts across
on("#U2", 3.6, 9.6); on("#T4", 13.5);

// ---------------- type every scene shares: a word arrives on the frame it is said, with a gentle ease
$$(".w").forEach((el) => { const t = +el.dataset.t, m = el.classList.contains("mw");
  tl.fromTo(el, { opacity: 0, y: m ? 0 : 12 }, { opacity: 1, y: 0, duration: m ? 0.2 : 0.34, ease: "power3.out", immediateRender: false }, at(t));
  const h = el.querySelector(".hl"); if (h) { gsap.set(h, { scaleX: 0 }); tl.to(h, { scaleX: 1, duration: 0.3, ease: "power3.out" }, at(t)); } });
$$(".tw").forEach((el) => { const t = +el.dataset.t; tl.fromTo(el, { opacity: 0, y: 46, filter: "blur(10px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.5, ease: "power3.out", immediateRender: false }, at(t)); });

// ---------------- 2 tense, then blue in the same place: the first pair dissolves before the second is said
tl.to(["#la", "#wd1", "#us1"], { opacity: 0, y: -22, filter: "blur(9px)", duration: 0.38, ease: "power2.in" }, 6.24);
tl.to(["#lb", "#wd2", "#us2"], { opacity: 0, filter: "blur(9px)", duration: 0.4, ease: "power2.in" }, 8.84);                    // the second pair goes as the camera starts toward the board

// ---------------- 3 the chalkboard: one slow push and tilt for the whole scene
K.each((t) => { if (t < 8.8 || t > 14.1) return; const u = io(win(t, 9.0, 13.9)), s = 1.05 + 0.15 * u, r = -2.6 * u, cx = lerp(960, 1000, u), cy = lerp(482, 492, u);
  st("#bcam").transform = `translate(960px,540px) rotate(${r.toFixed(3)}deg) scale(${s.toFixed(4)}) translate(${-cx.toFixed(1)}px,${-cy.toFixed(1)}px)`; });
$$(".cw").forEach((el) => { const t = +el.dataset.t; set(el, { opacity: 1 }, t); tl.fromTo(el, { clipPath: "inset(-12% 100% -12% -6%)" }, { clipPath: "inset(-12% -30% -12% -6%)", duration: Math.min(0.34, 0.06 + el.textContent.length * 0.03), ease: "power1.out", immediateRender: false }, at(t)); });
[["#f1", 9.74], ["#f2", 10.14]].forEach(([g, t]) => { const c = $(g).querySelector(".fc"), F = Array.from($(g).querySelectorAll(".ft")), D = Array.from($(g).querySelectorAll(".dot"));
  draw(c, t, 0.46, "power1.inOut"); F.forEach((p, i) => draw(p, t + 0.4 + i * 0.07, 0.16, "power1.out")); D.forEach((d) => tl.to(d, { opacity: 1, duration: 0.12, ease: "none" }, at(t + 0.4))); });
draw("#ul", 11.92, 0.5, "power1.inOut");
draw("#ar1", 12.30, 0.34, "power1.inOut"); draw("#ah1", 12.60, 0.14, "power1.out"); draw("#ar2", 12.44, 0.34, "power1.inOut"); draw("#ah2", 12.74, 0.14, "power1.out");
draw("#qm", 12.86, 0.4, "power1.inOut"); tl.to("#qd", { opacity: 1, duration: 0.1, ease: "none" }, at(13.24));

// ---------------- 4 sing out, then the hand lettering under it, circled
tl.to("#t4a", { opacity: 0.3, duration: 0.6, ease: "power2.inOut" }, 16.78);
draw("#oval", 17.92, 0.5, "power1.inOut");

K.done();
