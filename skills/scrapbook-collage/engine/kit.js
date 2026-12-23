  // ===== scrapbook-collage kit: every helper is a pure function of timeline time (no timers, no random) =====
  const $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const FR = 1001 / 30000;
  const fr = (n) => n * FR + 0.0005;                       // a time on the edge of frame n: put every cut on one
  const H = 9 * FR;                                        // half a swipe: a swipe runs from 9 frames before its cut to 9 frames after
  const AC = "#ff6a1f", AC2 = "#ffb27a", INK = "#15110e";
  function drive(t, d, fn, ease) { const o = { _p: 0 }; Object.defineProperty(o, "p", { get() { return this._p; }, set(v) { this._p = v; fn(v); } }); fn(0); tl.fromTo(o, { p: 0 }, { p: 1, duration: d, ease: ease || "none" }, t); }
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
  // when scene i is on screen. A side that swipes is widened by H (the scene is on screen while it slides): win(1, 0, C1 + H); win(2, C1 - H, C2)
  function win(i, a, b) { if (a > 0) tl.set("#s" + i, { visibility: "visible" }, a); if (b != null) tl.set("#s" + i, { visibility: "hidden" }, b); }

  // ---------- scene changes: two kinds only, alternated. Nothing changes size on a cut. ----------
  // swipe right: the old scene slides off to the right and the new one follows it in from the left, one eased move.
  // The sideways blur sits on #stage (both scenes at once), so the seam between them stays clean.
  function swipe(o, n, t) { const E = gsap.parseEase("power3.inOut"), so = $("#s" + o), sn = $("#s" + n), g = $("#fbxg"), st = $("#stage");
    drive(t - H, 2 * H, (p) => { const e = E(p), v = Math.abs(E(Math.min(1, p + 0.02)) - E(Math.max(0, p - 0.02))) / 0.04, on = p > 0.001 && p < 0.999;
      gsap.set(so, { x: e * 1080 }); gsap.set(sn, { x: -(1 - e) * 1080 });
      const sd = Math.min(40, v * 1080 * 0.011);
      if (on) g.setAttribute("stdDeviation", sd.toFixed(1) + " 0");
      st.style.filter = on && sd > 0.6 ? "url(#fbx)" : ""; }); }
  // burn cut: the cut sits under a film burn's white peak (tag and line from tools/burn.py); the picture only goes soft for a moment
  function burnCut(o, n, t) {
    tl.fromTo("#s" + o + "in", { filter: "blur(0px)" }, { filter: "blur(14px)", duration: 0.14, ease: "power2.in", immediateRender: false }, t - 0.14);
    tl.fromTo("#s" + n + "in", { filter: "blur(14px)" }, { filter: "blur(0px)", duration: 0.24, ease: "power2.out", immediateRender: false }, t); }
  function tail(id, a, b) { tl.to(id, { opacity: 0, duration: b - a, ease: "none" }, a); }   // a burn's red wash fades instead of dropping off
  // a line change inside one shot: the old word block leaves to the right, the new block slides in from the left
  function tswipe(a, b, t) { tl.to(a, { x: 260, opacity: 0, filter: "blur(12px)", duration: 0.2, ease: "power2.in" }, t - 0.09);
    tl.fromTo(b, { x: -180 }, { x: 0, duration: 0.5, ease: "power3.out" }, t - 0.02); }
  // the one camera move a shot gets: a slow straight push for its whole length (a to b). Never more than 1.06.
  function push(sel, a, b, s1, s0) { tl.fromTo(sel, { scale: s0 || 1 }, { scale: s1 || 1.05, duration: b - a, ease: "none" }, a); }
  // the clip's own jump cut inside a cutout scene: a small eased slide, soft at its fastest point, carries it (t = the jump's time)
  function jumpSlide(sel, t, dx) { tl.fromTo(sel, { x: 0 }, { x: dx == null ? 28 : dx, duration: 0.6, ease: "power2.inOut", immediateRender: false }, t - 0.3);
    drive(t - 0.3, 0.6, (p) => { const k = Math.sin(Math.PI * p); $(sel).style.filter = k > 0.02 ? "blur(" + (3.5 * k).toFixed(2) + "px)" : ""; }); }
  // the same inside a footage shot (close or wide): a short defocus dip on the scene's .in
  function jumpDip(i, t) { drive(t - 0.14, 0.38, (p) => { const k = p < 0.37 ? p / 0.37 : 1 - (p - 0.37) / 0.63; $("#s" + i + "in").style.filter = k > 0.02 ? "blur(" + (12 * k).toFixed(2) + "px)" : ""; }); }

  // ---------- words ----------
  // the look's one word move: defocused and tinted, it sharpens, rises a little and turns its final colour
  function bl(sel, t, o) { o = o || {}; tl.fromTo(sel, { opacity: 0, y: o.y == null ? 26 : o.y, scale: o.s || 0.95, filter: "blur(" + (o.b || 20) + "px)", color: o.c0 || AC2 }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", color: o.c || "#ffffff", duration: o.d || 0.26, ease: "power2.out" }, t); }
  // every .w inside sel, one time per word (null skips a word)
  function bls(sel, times, o) { $$(sel + " .w").forEach((el, i) => { if (times[i] != null) bl(el, times[i], o); }); }
  function digit(sel, t) { tl.fromTo(sel, { opacity: 0, scale: 0.3, y: 30, filter: "blur(8px)" }, { opacity: 1, scale: 1, y: 0, filter: "blur(0px)", duration: 0.2, ease: "back.out(2.2)" }, t); }
  // a pill's or a highlight bar's colour wipes in from the left (target the .bg of a pill, or the .bar)
  function pill(sel, t, d) { tl.fromTo(sel, { scaleX: 0 }, { scaleX: 1, duration: d || 0.2, ease: "power3.out" }, t); }
  // the big word that slams in a little large (the collage's key word)
  function slam(sel, t) { tl.fromTo(sel, { opacity: 0, scale: 1.3, filter: "blur(18px)", color: AC2 }, { opacity: 1, scale: 1, filter: "blur(0px)", color: "#ffffff", duration: 0.2, ease: "power3.out" }, t); }
  // caps on the wall build out of squares (give the element a width and height; w and h are that box)
  function pixelReveal(sel, t, d, o) {
    const el = $(sel), w = o.w, h = o.h, cell = o.cell || 30, R = rng(o.seed || 7);
    const cols = Math.ceil(w / cell), rows = Math.ceil(h / cell), cells = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) cells.push({ x: c * cell, y: r * cell, k: (c / cols) * 0.6 + R() * 0.4 });
    drive(t, d, (p) => {
      if (p >= 0.999) { el.style.clipPath = "none"; return; }
      let a = ""; for (const q of cells) if (q.k <= p) a += "M" + q.x + " " + q.y + "h" + (cell + 0.6) + "v" + (cell + 0.6) + "h-" + (cell + 0.6) + "z";
      el.style.clipPath = "path('" + (a || "M0 0") + "')";
    });
  }
  // loose orange squares that flicker round the caps while they build: mosaic(["#s2m1", ...], t)
  function mosaic(sels, t) { sels.forEach((q, i) => { const a = t + ((i * 37) % 8) * 0.035;
    tl.fromTo(q, { opacity: 0 }, { opacity: 0.85 - (i % 3) * 0.2, duration: 0.05, ease: "none" }, a); tl.to(q, { opacity: 0, duration: 0.1, ease: "none" }, a + 0.13); }); }
  function sparks(sels, t) { sels.forEach((q, i) => { gsap.set(q, { rotation: [-24, 6, 30][i % 3] });
    tl.fromTo(q, { opacity: 0, y: -40, scaleY: 0.3 }, { opacity: 1, y: 30, scaleY: 1, duration: 0.14, ease: "power2.out" }, t + i * 0.05);
    tl.to(q, { opacity: 0, y: 90, scaleY: 0.4, duration: 0.2, ease: "power1.in" }, t + 0.14 + i * 0.05); }); }
  // the script word writes on left to right with a warm glow that passes through it (set its tilt with rot)
  function writeOn(sel, t, d, rot) { gsap.set(sel, { rotation: rot == null ? -6 : rot, transformOrigin: "0% 60%" });
    drive(t, d || 0.34, (p) => { const el = $(sel); el.style.clipPath = "inset(-30% " + ((1 - p) * 104 - 2).toFixed(2) + "% -40% -6%)";
      const g = Math.sin(Math.min(1, p * 1.15) * Math.PI); el.style.filter = "brightness(" + (1 + g * 0.9).toFixed(3) + ") drop-shadow(0 0 " + (g * 26).toFixed(1) + "px rgba(255,150,40," + (g * 0.9).toFixed(2) + "))"; }, "power2.out"); }
  // a streak of light runs along one or more SVG paths (the same d on a wide blurred path and a thin bright one)
  function streak(sels, t, d) { sels.forEach((q) => { const el = $(q), L = el.getTotalLength(), D = L * 0.24;
    drive(t, d || 0.46, (p) => { el.style.opacity = p > 0.001 && p < 0.999 ? 1 : 0; el.style.strokeDasharray = D.toFixed(1) + " " + (L * 3).toFixed(1); el.style.strokeDashoffset = (-(p * (L + D) - D)).toFixed(1); }, "power1.inOut"); }); }
  // words that arrive out of the streak's glow
  function glowIn(el, t) { tl.fromTo(el, { opacity: 0, scale: 1.25, filter: "blur(10px)", color: "#ffe9b0" }, { opacity: 1, scale: 1, filter: "blur(0px)", color: "#ffffff", duration: 0.18, ease: "power2.out" }, t); }

  // ---------- paper props ----------
  // a card, polaroid or note drops onto the board with a small overshoot and settles at r degrees
  function card(sel, t, r, o) { o = o || {}; tl.fromTo(sel, { opacity: 0, scale: 0.6, rotation: r + (o.dr == null ? -14 : o.dr), y: 50 }, { opacity: 1, scale: 1, rotation: r, y: 0, duration: o.d || 0.34, ease: "back.out(1.8)" }, t); }
  // a doodle, underline, brush stroke or tick draws itself (the path needs pathLength="1")
  function draw(sel, t, d) { gsap.set(sel, { opacity: 0 }); tl.set(sel, { opacity: 1 }, t); tl.fromTo(sel, { strokeDasharray: 1, strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "power2.inOut" }, t); }
  // collage tiles slide the last few px into place as the scene arrives: tilesIn([["#s3tA", 0, -46], ...], t)
  function tilesIn(list, t) { list.forEach((q) => tl.fromTo(q[0], { x: q[1], y: q[2] }, { x: 0, y: 0, duration: 0.6, ease: "power3.out" }, t)); }
  // dust specks drift slowly for the whole scene
  function specks(sels, a, b) { sels.forEach((q, i) => tl.fromTo(q, { x: 0, y: 0 }, { x: (i % 2 ? 1 : -1) * (10 + i * 3), y: -18 - i * 4, duration: b - a, ease: "none" }, a)); }
  // a number stamps onto a tile
  function stamp(sel, t) { tl.fromTo(sel, { opacity: 0, scale: 2 }, { opacity: 1, scale: 1, duration: 0.16, ease: "power3.out" }, t); }
  // paper props breathe a few px so a long board is never frozen: breathe(["#s4sw", "#s4polw"], a, b)
  function breathe(sels, a, b) { const els = sels.map($); drive(a, b - a, (p) => { const t = p * (b - a); els.forEach((el, i) => { el.style.translate = "0px " + ((5 - (i % 2)) * Math.sin(t * (1.7 - 0.2 * i) + i)).toFixed(2) + "px"; }); }); }
  // the stopwatch: the hand sweeps to deg over [a, b] and the orange arc fills behind it. Call it again to run on from deg0.
  function sweep(i, a, b, deg, deg0, ease) { const arc = $("#s" + i + "arc"), L = arc.getTotalLength(); deg0 = deg0 || 0;
    if (!deg0) { arc.style.strokeDasharray = L; arc.style.strokeDashoffset = L; }
    tl.fromTo("#s" + i + "hand", { rotation: deg0, svgOrigin: "105 132" }, { rotation: deg, svgOrigin: "105 132", duration: b - a, ease: ease || "none", immediateRender: !deg0 }, a);
    drive(a, b - a, (p) => { if (deg0 && p <= 0) return; arc.style.strokeDashoffset = (L * (1 - (deg0 + (deg - deg0) * p) / 360)).toFixed(1); }, ease); }
  // an alert card pops in at r degrees; bump() gives it a small pulse when another one lands
  function alertIn(sel, t, r, s) { tl.fromTo(sel, { opacity: 0, scale: (s || 1) * 0.6, y: 40, rotation: (r || 3) + 7 }, { opacity: 1, scale: s || 1, y: 0, rotation: r || 3, duration: 0.34, ease: "back.out(1.6)" }, t); }
  function bump(sel, t) { tl.fromTo(sel, { scale: 1 }, { scale: 1.06, duration: 0.12, ease: "power2.out", yoyo: true, repeat: 1, immediateRender: false }, t); }
