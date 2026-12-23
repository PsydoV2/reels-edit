  // ===== dark-spotlight-text kit: every helper is a pure function of timeline time (no timers, no random) =====
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const FR = 1001 / 30000;
  const fr = (n) => n * FR + 0.0005;                       // a time on the edge of frame n: put every cut on one
  const AC = "#ff6a1f", AC2 = "#ffb27a";
  function drive(t, d, fn, ease) { const o = { _p: 0 }; Object.defineProperty(o, "p", { get() { return this._p; }, set(v) { this._p = v; fn(v); } }); fn(0); tl.fromTo(o, { p: 0 }, { p: 1, duration: d, ease: ease || "none" }, t); }
  function win(i, a, b) { if (a > 0) tl.set("#s" + i, { visibility: "visible" }, a); if (b != null) tl.set("#s" + i, { visibility: "hidden" }, b); }
  function hide(sel) { gsap.set(sel, { opacity: 0 }); }

  // ---------- scene changes: never a bare cut. Every change is buffered on both sides. ----------
  // footage scene in: defocused and pushed in, it pulls back and sharpens
  function sIn(i, t, z, d) { tl.fromTo("#s" + i + "in", { filter: "blur(30px)", scale: z || 1.42 }, { filter: "blur(0px)", scale: 1, duration: d || 0.7, ease: "power3.out" }, t); }
  // any scene out: defocus and a small push before the cut. s0 is the scale the scene is sitting at (1.2 after a click push)
  function sOut(i, t, s0, d) { d = d || 0.3; tl.fromTo("#s" + i + "in", { filter: "blur(0px)", scale: s0 || 1 }, { filter: "blur(24px)", scale: (s0 || 1) * 1.06, duration: d, ease: "power2.in", immediateRender: false }, t - d); }
  // black card in: the whole card comes out of defocus with a small pull-back
  function cIn(i, t) { tl.fromTo("#s" + i + "in", { filter: "blur(26px)", scale: 1.1 }, { filter: "blur(0px)", scale: 1, duration: 0.6, ease: "power2.out" }, t); }
  // black card body: the word group slides in from one side (dir -1 = from the left), then drifts; dots and arcs move slowly
  function cardBody(i, a, b, dir, arcs) { dir = dir || -1; const g = "#s" + i + "g", A = arcs || (dir < 0 ? [-150, -24, 22] : [190, 70, 26]);
    tl.fromTo(g, { x: dir * 620, filter: "blur(16px)" }, { x: dir * 26, filter: "blur(0px)", duration: 0.7, ease: "power3.out" }, a);
    tl.fromTo(g, { scale: 1.06 }, { scale: 1.0, duration: b - a, ease: "none" }, a);
    tl.to(g, { x: -dir * 24, duration: b - a - 0.7, ease: "sine.inOut" }, a + 0.7);
    tl.fromTo("#s" + i + "dots", { x: dir * 30 }, { x: -dir * 30, duration: b - a, ease: "none" }, a);
    if ($("#s" + i + "arcs")) { gsap.set("#s" + i + "arcs", { svgOrigin: "540 760" });
      tl.fromTo("#s" + i + "arcs", { rotation: A[0] }, { rotation: A[1], duration: 0.8, ease: "power3.out" }, a);
      tl.to("#s" + i + "arcs", { rotation: A[2], duration: b - a - 0.8, ease: "sine.inOut" }, a + 0.8); } }
  function glowUp(sel, t) { tl.fromTo(sel, { opacity: 0.5, scale: 0.9 }, { opacity: 1, scale: 1.15, duration: 0.3, ease: "power2.out" }, t); }
  // a film burn (tag from tools/burn.py): it plays at full strength, the tail is faded once the peak has passed
  function burnFade(sel, cut, hold) { tl.fromTo(sel, { opacity: 1 }, { opacity: 0, duration: 0.16, ease: "none", immediateRender: false }, cut + hold); }
  // slow push on a footage scene for its whole length: plate and cutout scale about the same point of the frame
  function shotPush(i, a, b, s, fx, fy) { [$("#s" + i + "v"), $("#s" + i + "c")].forEach((el) => { if (!el) return; let x = 0, y = 0, e = el;
      while (e && !e.classList.contains("in")) { x += e.offsetLeft; y += e.offsetTop; e = e.offsetParent; }
      tl.fromTo(el, { scale: 1 }, { scale: s || 1.05, duration: b - a, ease: "none", transformOrigin: ((fx || 540) - x) + "px " + ((fy || 1114) - y) + "px" }, a); }); }
  // the click punch-in: ONE gentle curve from the click to the end of the scene (leave 0.3 s for sOut), never a snap
  function pushIn(i, t, tEnd, s) { tl.to("#s" + i + "in", { scale: s || 1.2, duration: tEnd - t, ease: "power3.out" }, t); }

  // ---------- words ----------
  // thin words: a short slide from the right out of blur, tinted orange until they settle
  function land(el, t, o) { o = o || {}; tl.fromTo(el, { opacity: 0, x: o.x == null ? 26 : o.x, filter: "blur(12px)", color: o.c0 || AC2 }, { opacity: 1, x: 0, filter: "blur(0px)", color: o.c || "#ffffff", duration: o.d || 0.2, ease: "power2.out" }, t); }
  function lands(sel, times, o) { hide(sel + " .w"); $$(sel + " .w").forEach((el, i) => { if (times[i] != null) land(el, times[i], o); }); }
  // words that rise instead (the second line under a card's big word)
  function rises(sel, times) { hide(sel + " .w"); $$(sel + " .w").forEach((el, i) => tl.fromTo(el, { opacity: 0, y: 34, filter: "blur(12px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: 0.2, ease: "power3.out" }, times[i])); }
  // thin line that appears letter by letter from its last letter back to its first (the opening line, behind the streak)
  function chars(sel) { const el = $(sel), tx = el.textContent; el.textContent = ""; return tx.split("").map((ch) => { const s = document.createElement("span"); s.className = "c"; s.textContent = ch; el.appendChild(s); return s; }); }
  function revealRL(sel, t, d) { const cs = chars(sel), n = cs.length; cs.forEach((c, i) => { const k = (n - 1 - i) / Math.max(1, n - 1);
    tl.fromTo(c, { opacity: 0, x: 34, scale: 0.3 }, { opacity: 1, x: 0, scale: 1, duration: 0.16, ease: "power2.out" }, t + k * d); }); }
  // script word writes on left to right with a hot edge. later = true when it is not the first thing in its row (it starts hidden)
  function writeOn(sel, t, d, later) { const el = $(sel); if (later) { hide(sel); tl.set(sel, { opacity: 1 }, t - 0.01); }
    drive(t, d, (p) => { el.style.clipPath = "inset(-20% " + ((1 - p) * 103 - 3).toFixed(2) + "% -30% -6%)";
    const g = Math.sin(Math.min(1, p * 1.1) * Math.PI); el.style.filter = "brightness(" + (1 + g * 0.8).toFixed(3) + ") drop-shadow(0 0 " + (g * 22).toFixed(1) + "px rgba(255,150,40," + (g * 0.9).toFixed(2) + "))"; }, "power1.inOut"); }
  // big word: shoots in from the side, smeared. o.x negative = from the left
  function slideIn(sel, t, o) { o = o || {}; hide(sel); tl.fromTo(sel, { opacity: 0, x: o.x || -420, scaleX: 1.28, filter: "blur(22px)" }, { opacity: 1, x: 0, scaleX: 1, filter: "blur(0px)", duration: o.d || 0.32, ease: "power3.out" }, t); }
  // big word: grows out of a point with a small overshoot (o.s 0.3), or drops in large and settles (o.s 1.5, y 30, d 0.3).
  // The blur and opacity never use the overshoot ease: a negative blur is invalid CSS and the old value sticks.
  function pop(sel, t, o) { o = o || {}; const d = o.d || 0.38; hide(sel);
    tl.fromTo(sel, { scale: o.s || 0.3, y: o.y == null ? 46 : o.y }, { scale: 1, y: 0, duration: d, ease: "back.out(1.4)" }, t);
    tl.fromTo(sel, { opacity: 0, filter: "blur(18px)" }, { opacity: 1, filter: "blur(0px)", duration: d * 0.7, ease: "power2.out" }, t); }
  function shrinkOut(sel, t, d) { tl.to(sel, { opacity: 0, scale: 0.55, y: 40, filter: "blur(14px)", duration: d || 0.13, ease: "power2.in" }, t); }
  // lines leave to the right, smeared and glowing
  function whipOut(sel, t, d) { tl.to(sel, { x: 820, skewX: -14, opacity: 0, filter: "blur(9px) brightness(1.5)", duration: d || 0.34, ease: "power3.in" }, t); }
  function ghostOut(sel, t) { tl.to(sel, { opacity: 0, x: 60, filter: "blur(12px)", duration: 0.12, ease: "power2.in" }, t); }

  // ---------- props ----------
  // loader squares: pop one by one (on the words the speaker says while the big word has not come yet), a brightness wave runs
  // along them, then they are wiped left to right as the big word arrives
  function squares(box, times, tOut) { const sq = $$(box + " .sq");
    sq.forEach((q, i) => { tl.fromTo(q, { opacity: 0, scale: 0.5 }, { opacity: 0.5, scale: 1, duration: 0.1, ease: "back.out(2)" }, times[i]); });
    const t0 = times[0], d = tOut - t0;
    drive(t0, d, (p) => { const T = p * d; sq.forEach((q, i) => { const born = times[i] - t0; if (T < born + 0.1) return;
      const ph = (T * 2.6 - i * 0.2) % 1, b = 0.42 + 0.58 * Math.pow(Math.max(0, Math.sin(ph * Math.PI)), 2); q.style.opacity = b.toFixed(3); }); });
    sq.forEach((q, i) => { tl.to(q, { opacity: 0, scale: 0.4, duration: 0.07, ease: "power2.in", overwrite: false }, tOut + i * 0.03);
      tl.set(q, { visibility: "hidden" }, tOut + i * 0.03 + 0.075); });
  }
  // plus marks: fly in spinning, keep turning an eighth at a time, and get sucked into the icon at the swap.
  // from = [x, y, rotation] offset it flies in from; into = [x, y] offset from its own position to the icon's centre
  function plus(sel, t, from, tSwap, into) { const el = $(sel);
    tl.fromTo(el, { x: from[0], y: from[1], rotation: from[2], scale: 1.5, opacity: 1 }, { x: 0, y: 0, rotation: 45, scale: 1, duration: 0.55, ease: "power3.out" }, t);
    let r = 45; for (let tt = t + 0.62; tt < tSwap - 0.45; tt += 0.64) { r += 45; tl.to(el, { rotation: r, duration: 0.42, ease: "power2.inOut" }, tt); }
    tl.to(el, { x: into[0], y: into[1], scale: 0, rotation: r + 120, duration: 0.24, ease: "power2.in" }, tSwap); }
  // white streak: a comet with a tapered tail running along a path (three stacked paths with one class)
  function comet(cls, t, d, ease) { const ps = $$(cls), L = [0.34, 0.22, 0.1];
    drive(t, d, (p) => { const h = p * 1.36; ps.forEach((q, i) => { q.style.strokeDasharray = L[i] + " 3"; q.style.strokeDashoffset = (L[i] - h).toFixed(4); q.style.visibility = (p <= 0 || p >= 1) ? "hidden" : "visible"; }); }, ease || "power2.out"); }
  // hand-drawn loops
  function blob(cx, cy, r, k, ph) { let d = ""; for (let i = 0; i <= 72; i++) { const a = (i / 72) * Math.PI * 2, rr = r * (1 + k * Math.sin(3 * a + ph) + k * 0.6 * Math.sin(5 * a + ph * 2)); d += (i ? "L" : "M") + (cx + rr * Math.cos(a)).toFixed(1) + " " + (cy + rr * Math.sin(a)).toFixed(1); } return d + "Z"; }
  // an orange loop bursts out from behind the new big word (fast ease-out, thinning, fading)
  function ringBurst(sel, t, cx, cy, R) { const el = $(sel); el.setAttribute("d", blob(0, 0, R, 0.05, 1.1));
    drive(t, 0.86, (p) => { const g = 1 - Math.pow(1 - Math.min(1, p / 0.5), 3), s = 0.14 + 0.86 * g, a = p < 0.3 ? 1 : Math.max(0, 1 - (p - 0.3) / 0.7);
      el.setAttribute("transform", "translate(" + cx + " " + cy + ") rotate(" + (-20 + 30 * p).toFixed(2) + ") scale(" + s.toFixed(4) + ")");
      el.setAttribute("stroke-width", ((16 - 10 * g) / s).toFixed(2)); el.setAttribute("opacity", (p <= 0 ? 0 : a * 0.92).toFixed(3)); }); }
  // three white outline loops fly in from the right, over the top, and settle. list = [[sel, radius, x, y, delay], ...]
  function loopsIn(list, t) { list.forEach((q, i) => { const el = $(q[0]); el.setAttribute("d", blob(0, 0, q[1], 0.09, i * 2.1));
    drive(t + q[4], 0.62, (p) => { const e = 1 - Math.pow(1 - p, 3), a = (1 - e) * 2.2, R = 780 * (1 - e);
      const x = q[2] + R * Math.cos(-a) + (1 - e) * 240, y = q[3] + R * Math.sin(-a) * 0.5 - Math.sin(e * Math.PI) * 60, s = 1 + (1 - e) * 1.6;
      el.setAttribute("transform", "translate(" + x.toFixed(1) + " " + y.toFixed(1) + ") rotate(" + ((1 - e) * 260).toFixed(1) + ") scale(" + s.toFixed(3) + ")");
      el.setAttribute("opacity", p <= 0 ? 0 : Math.min(1, p * 5).toFixed(2)); }); }); }
  // glass phone collapses into a small glass app icon. box = [left, top, size] of the icon
  function collapse(ph, pill, t, box) { const el = $(ph), L = (a, b, p) => a + (b - a) * p;
    const x0 = el.offsetLeft, y0 = el.offsetTop, w0 = el.offsetWidth, h0 = el.offsetHeight;
    drive(t, 0.26, (p) => { const w = L(w0, box[2], p), h = L(h0, box[2], p);
      el.style.left = L(x0, box[0], p).toFixed(2) + "px"; el.style.top = L(y0, box[1], p).toFixed(2) + "px"; el.style.width = w.toFixed(2) + "px"; el.style.height = h.toFixed(2) + "px";
      el.style.borderRadius = L(124, box[2] * 0.3, p).toFixed(2) + "px"; el.style.setProperty("--m", L(52, 100, p).toFixed(2) + "%");
      el.style.backgroundColor = "rgba(" + L(255, 176, p).toFixed(0) + "," + L(255, 182, p).toFixed(0) + "," + L(255, 188, p).toFixed(0) + "," + L(0.045, 0.36, p).toFixed(3) + ")";
      el.style.borderColor = "rgba(255,255,255," + L(0.24, 0.46, p).toFixed(3) + ")"; el.style.borderWidth = L(2, 3, p).toFixed(2) + "px"; }, "power3.inOut");
    tl.to(pill, { scaleX: 0, opacity: 0, x: (box[2] - w0) / 2, duration: 0.14, ease: "power2.in" }, t); }
  // pointer: arrives from the top right, settles on the pill, clicks, turns into the tick badge on the icon
  function pointer(cur, bd, tIn, tClick, pillXY, badgeXY) {
    gsap.set(cur, { x: 1130, y: 470, rotation: 40, opacity: 1 }); gsap.set(bd, { x: badgeXY[0] - 32, y: badgeXY[1] - 32, scale: 0, rotation: -120 });
    tl.to(cur, { x: 884, y: 618, rotation: 18, duration: 0.3, ease: "power3.out" }, tIn);
    tl.to(cur, { x: pillXY[0], y: pillXY[1], rotation: -6, duration: Math.max(0.2, tClick - tIn - 0.32), ease: "power1.inOut" }, tIn + 0.3);
    tl.to(cur, { scale: 0.78, duration: 0.05, ease: "power2.in" }, tClick - 0.02); tl.to(cur, { scale: 1, duration: 0.08, ease: "power2.out" }, tClick + 0.03);
    tl.to(cur, { x: badgeXY[0] - 28, y: badgeXY[1] - 28, scale: 0, rotation: 80, duration: 0.2, ease: "power2.in" }, tClick + 0.1);
    tl.to(bd, { scale: 1, rotation: 0, duration: 0.3, ease: "back.out(2.2)" }, tClick + 0.24); }
