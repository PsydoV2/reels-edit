  // ---------- glowing-keywords kit: everything is a pure function of timeline time (safe to seek to any frame) ----------
  const FR = 1001 / 30000, $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const fe = (t) => Math.round(t / FR) * FR + 0.0005; // hard changes sit on frame edges
  function drive(t, d, fn, ease) { const o = { _p: 0 }; Object.defineProperty(o, "p", { get() { return this._p; }, set(v) { this._p = v; fn(v); } }); fn(0); tl.fromTo(o, { p: 0 }, { p: 1, duration: d, ease: ease || "none" }, t); }
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
  function split(w) { const tx = w.textContent; w.textContent = ""; return Array.from(tx).map((ch) => { const s = document.createElement("span"); s.className = "c"; s.textContent = ch; w.appendChild(s); return s; }); }
  function words(sel) { const el = $(sel); let ws = Array.from(el.querySelectorAll(".w")); if (!ws.length) { const tx = el.textContent; el.textContent = ""; const w = document.createElement("span"); w.className = "w"; w.textContent = tx; el.appendChild(w); ws = [w]; } return ws; }

  // lead(id, times, tOut, cls): the small line. Each word pops on as small letters already in their final slots, full size 3 frames
  // later. times = one start per word (when it is spoken). It leaves at tOut on a short defocus (null = stays). cls picks one of two
  // lead lines in the same lockup (".la" then ".lb") so a keyword can hold while the sentence goes on above it.
  function lead(id, times, tOut, cls) {
    const ls = id + " " + (cls || ".lead");
    words(ls).forEach((w, i) => split(w).forEach((c, j) => tl.fromTo(c, { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.1, ease: "power1.out" }, times[i] + j * 0.008)));
    if (tOut != null) tl.to(ls, { opacity: 0, x: 22, filter: "blur(9px)", duration: 0.16, ease: "power2.in" }, tOut - 0.12);
  }
  // keyDots(sel, times, st): the keyword's main entry. Letter by letter, each one a soft blurred dot that grows sharp.
  // times = one start per word, st = seconds between letters per word (0.03 for a quick word, 0.085 for a slow one).
  function keyDots(sel, times, st) {
    words(sel).forEach((w, i) => { const cs = split(w); const s = (st && st[i]) || 0.085;
      cs.forEach((c, j) => tl.fromTo(c, { opacity: 0, scale: 0.28, filter: "blur(14px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: 0.2, ease: "power2.out" }, times[i] + j * s)); });
  }
  // keyStreak(sel, times, o): the punchline entry. Letters arrive as tall vertical streaks from below, spread wide, then close up.
  // For the big keyword leave o empty; for the small bold line (.sb) use { y: 60, sy: 2.4, sp: 12 }.
  function keyStreak(sel, times, o) {
    o = o || {};
    words(sel).forEach((w, i) => { const cs = split(w), n = cs.length;
      cs.forEach((c, j) => { const t = times[i] + j * 0.014; gsap.set(c, { transformOrigin: "50% 100%" });
        tl.fromTo(c, { y: o.y || 120, scaleY: o.sy || 3, scaleX: 0.5, x: (j - (n - 1) / 2) * (o.sp || 26) }, { y: 0, scaleY: 1, scaleX: 1, x: 0, duration: 0.32, ease: "power3.out" }, t);
        tl.fromTo(c, { opacity: 0 }, { opacity: 1, duration: 0.05, ease: "none" }, t); }); });
  }
  // lines(id, t, x, y, w, n, seed): thin vertical light lines that flash where a streak word is about to land (start 0.04 s before it)
  function lines(id, t, x, y, w, n, seed) {
    const R = rng(seed), host = $(id);
    for (let i = 0; i < n; i++) { const el = document.createElement("div"); el.className = "ln"; const h = 60 + R() * 90;
      el.style.cssText = "left:" + (x + (i + 0.2 + R() * 0.6) * (w / n)).toFixed(1) + "px;top:" + (y + R() * 50).toFixed(1) + "px;width:" + (3 + R() * 3).toFixed(1) + "px;height:" + h.toFixed(1) + "px";
      host.appendChild(el); const tt = t + R() * 0.05;
      tl.fromTo(el, { opacity: 0, y: 70, scaleY: 0.4 }, { opacity: 0.9, y: 10, scaleY: 1, duration: 0.07, ease: "none" }, tt);
      tl.to(el, { opacity: 0, y: -40, scaleY: 0.5, duration: 0.09, ease: "none" }, tt + 0.07); }
  }
  // smear(sel, t): the exit. The word smears sideways out of focus over 0.24 s.
  function smear(sel, t) { tl.to(sel, { x: 70, scaleX: 1.1, opacity: 0, filter: "blur(18px)", duration: 0.24, ease: "power2.in" }, t); }
  // fadeOut(sel, t): light strokes, underlines and clocks leave with their word
  function fadeOut(sel, t) { tl.to(sel, { opacity: 0, duration: 0.2, ease: "none" }, t); }
  // drift(id, a, b): the lockup slides a few pixels right and grows a touch while it is up (a = first word, b = after its exit)
  function drift(id, a, b) { tl.fromTo(id, { x: 0, scale: 1 }, { x: 18, scale: 1.035, duration: b - a, ease: "none" }, a); }
  // under(sel, t): the short orange dash draws under a keyword
  function under(sel, t) { tl.fromTo(sel, { scaleX: 0, opacity: 1 }, { scaleX: 1, duration: 0.16, ease: "power3.out" }, t); }
  // arc(svgSel, e, a1, len, t, d, o): a light stroke runs round the word's ellipse e = {cx, cy, rx, ry} and settles as a short bracket.
  // a1 = where it settles (0-1 round the ellipse: 0.44 is low left, 0.9 is high right), len = bracket length (0.05-0.08).
  function arc(svgSel, e, a1, len, t, d, o) {
    o = o || {}; const p = document.createElementNS("http://www.w3.org/2000/svg", "path");
    p.setAttribute("d", "M" + (e.cx + e.rx) + " " + e.cy + " A" + e.rx + " " + e.ry + " 0 1 1 " + (e.cx - e.rx) + " " + e.cy + " A" + e.rx + " " + e.ry + " 0 1 1 " + (e.cx + e.rx) + " " + e.cy);
    p.setAttribute("pathLength", "1"); p.setAttribute("fill", "none"); p.setAttribute("stroke", "#fff"); p.setAttribute("stroke-width", o.sw || 8); p.setAttribute("stroke-linecap", "round");
    $(svgSel).appendChild(p);
    drive(t, d, (q) => { const L = len * (1 + (1 - q) * 1.5), a = a1 - (1 - q) * (o.run || 0.42);
      p.style.opacity = q > 0.001 ? 1 : 0; p.style.strokeDasharray = L.toFixed(4) + " " + (1 - L).toFixed(4); p.style.strokeDashoffset = (-(((a % 1) + 1) % 1)).toFixed(4); }, "power3.out");
    return p;
  }
  // draw(sel, t, d): draw an svg path on (the path needs pathLength="1")
  function draw(sel, t, d) { gsap.set(sel, { opacity: 0 }); tl.set(sel, { opacity: 1 }, t); tl.fromTo(sel, { strokeDasharray: 1, strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "power2.out" }, t); }
  // script(wordEl, t, d): a script word writes on left to right with a hot edge. The .scr element lives inside #cam, under a head cutout.
  function script(w, t, d) {
    drive(t, d, (p) => { w.style.visibility = p > 0.001 ? "visible" : "hidden"; w.style.clipPath = "inset(-40% " + ((1 - p) * 122 - 22).toFixed(2) + "% -50% -8%)";
      const g = Math.sin(Math.min(1, p * 1.1) * Math.PI); w.style.filter = "brightness(" + (1 + g * 0.8).toFixed(3) + ") drop-shadow(0 0 " + (g * 24).toFixed(1) + "px rgba(255,150,40," + (g * 0.9).toFixed(2) + "))"; w.style.color = p < 0.999 ? "rgb(255," + Math.round(214 + 41 * p) + "," + Math.round(160 + 95 * p) + ")" : "#fff"; }, "power2.out");
  }
  function scriptOut(sel, t) { tl.to(sel, { opacity: 0, x: 40, filter: "blur(14px)", duration: 0.24, ease: "power2.in" }, t); }
  // comet(id, t, d): the light trail. A short bright dash runs the svg's .g (glow) and .k (core) paths once.
  function comet(id, t, d) {
    $$(id + " .g, " + id + " .k").forEach((el) => { const L = el.getTotalLength(), D = L * 0.26;
      drive(t, d, (p) => { el.style.opacity = p > 0.001 && p < 0.999 ? 1 : 0; el.style.strokeDasharray = D.toFixed(1) + " " + (L * 3).toFixed(1); el.style.strokeDashoffset = (-(p * (L + D) - D)).toFixed(1); }, "power1.inOut"); });
  }
  // card(id, t, r): a card is born as an overexposed glow and cools into its photo or tile. r = tilt in degrees.
  function card(id, t, r) {
    gsap.set(id, { rotation: r });
    tl.fromTo(id, { opacity: 0, scale: 0.16 }, { opacity: 1, scale: 1, duration: 0.42, ease: "power3.out" }, t);
    tl.fromTo(id + " .wh", { opacity: 1 }, { opacity: 0, duration: 0.3, ease: "power1.in" }, t + 0.1);
    tl.fromTo(id + " .gl", { opacity: 1 }, { opacity: 0, duration: 0.5, ease: "power1.out" }, t + 0.12);
  }
  function cardsOut(sels, t) { tl.to(sels, { x: 90, scale: 0.7, opacity: 0, filter: "blur(14px)", duration: 0.26, ease: "power2.in", stagger: 0.02 }, t); }
  // tiles(prefix, list, t0, o): a chain of numbered tiles along a trail. list = [[centre x, centre y, width], ...] (height is 1.25 x width).
  // The last one is orange. o.gap = seconds between tiles (0.05), o.tilt = first tilt (11), o.labels = text per tile (default 1, 2, 3...).
  function tiles(prefix, list, t0, o) {
    o = o || {};
    list.forEach((n, i) => { const w = n[2], h = w * 1.25, el = document.createElement("div"); el.className = "card tile" + (i === list.length - 1 ? " hot" : ""); el.id = prefix + (i + 1);
      el.style.cssText = "left:" + (n[0] - w / 2) + "px;top:" + (n[1] - h / 2) + "px;width:" + w + "px;height:" + h + "px";
      el.innerHTML = '<div class="gl"></div><div class="tf" style="font-size:' + Math.round(w * 0.62) + 'px">' + ((o.labels && o.labels[i]) || i + 1) + '</div><div class="wh"></div>';
      $("#ui").appendChild(el); card("#" + prefix + (i + 1), t0 + i * (o.gap || 0.05), (o.tilt == null ? 11 : o.tilt) + i * 0.6); });
  }
  // sparks(t, x, y, seed, n): soft capsules scatter where a trail ends
  function sparks(t, x, y, seed, n) {
    const R = rng(seed), host = $("#ui");
    for (let i = 0; i < n; i++) { const el = document.createElement("div"); el.className = "sp"; el.style.left = x + "px"; el.style.top = y + "px"; host.appendChild(el);
      const a = (-0.15 + R() * 1.3) * Math.PI, r = 70 + R() * 110, rot = (a * 180) / Math.PI + 90, s = 0.5 + R() * 0.6, tt = t + R() * 0.06;
      gsap.set(el, { rotation: rot });
      tl.fromTo(el, { opacity: 0, x: 0, y: 0, scale: s * 0.5 }, { opacity: 1, x: Math.cos(a) * r * 0.6, y: Math.sin(a) * r * 0.6, scale: s, duration: 0.1, ease: "power2.out" }, tt);
      tl.to(el, { opacity: 0, x: Math.cos(a) * r, y: Math.sin(a) * r + 26, scale: s * 0.5, duration: 0.26, ease: "power1.out" }, tt + 0.1); }
  }

  // camera(CAM): one shot, never cut. CAM = [[time of the phrase change, scale], ...], first entry [0, 1.2] (it opens pushed in).
  // Each move is a 0.75 s sine zoom that starts 0.3 s before its phrase change; in between the shot creeps in slowly.
  // Scales: 1.0 wide, 1.2 close. Keep at least 2 s between moves: more often than that feels restless.
  function camera(CAM) {
    const ZD = 0.75, ZL = 0.3; let sc = 1.0;
    CAM.forEach((c, i) => { const t0 = i ? c[0] - ZL : 0, d = i ? ZD : 0.85, e = i + 1 < CAM.length ? CAM[i + 1][0] - ZL : END, to = c[1], creep = to > 1.1 ? 0.045 : 0.03;
      tl.fromTo("#cam", { scale: sc }, { scale: to, duration: d, ease: i ? "sine.inOut" : "power2.out", immediateRender: i === 0 }, t0);
      tl.fromTo("#cam", { scale: to }, { scale: to + creep, duration: e - t0 - d, ease: "none", immediateRender: false }, t0 + d);
      sc = to + creep; });
  }
  // dips(times): a jump cut inside the source clip is not hidden by a zoom alone. Each one gets a defocus dip on the shot that
  // peaks on the cut (the type stays sharp above it). times = the first frame of each new shot, in seconds (src/cuts.json).
  function dips(times) {
    times.forEach((t) => {
      tl.fromTo("#cam", { filter: "blur(0px)" }, { filter: "blur(22px)", duration: 0.26, ease: "power2.in", immediateRender: false }, t - 0.26);
      tl.fromTo("#cam", { filter: "blur(26px)" }, { filter: "blur(0px)", duration: 0.45, ease: "power2.out", immediateRender: false }, t); });
  }
  // opening(): a pale square folds to a line, drops onto the speaker, who flashes white (tinted, white silhouette, grey, gone). Needs #sq and #cutF.
  function opening() {
    tl.set("#sq", { opacity: 0.88 }, 0);
    tl.to("#sq", { opacity: 0.62, duration: 3 * FR, ease: "none" }, 0);
    tl.to("#sq", { x: 330, y: 300, scaleX: 1.28, scaleY: 0.05, opacity: 0.85, duration: 2 * FR, ease: "sine.inOut" }, 3 * FR);
    tl.to("#sq", { x: 250, y: 420, scaleX: 0.26, scaleY: 0.26, opacity: 1, duration: 2 * FR, ease: "sine.inOut" }, 5 * FR);
    tl.to("#sq", { x: HEAD[0] - 310, y: HEAD[1] - 640, scaleX: 0.3, scaleY: 0.3, opacity: 0, duration: 2.6 * FR, ease: "power1.in" }, 7 * FR);
    const FA = "brightness(1.5) invert(0) saturate(1.5) hue-rotate(185deg) grayscale(0)", FB = "brightness(0) invert(1) saturate(1) hue-rotate(0deg) grayscale(0)", FC = "brightness(2.1) invert(0) saturate(1) hue-rotate(0deg) grayscale(1)";
    gsap.set("#cutF", { filter: FA });
    tl.fromTo("#cutF", { opacity: 0 }, { opacity: 1, duration: 1.5 * FR, ease: "none" }, 8.5 * FR);
    tl.fromTo("#cutF", { filter: FA }, { filter: FB, duration: 1.2 * FR, ease: "none" }, 10 * FR);
    tl.fromTo("#cutF", { filter: FB }, { filter: FC, duration: 1.2 * FR, ease: "none", immediateRender: false }, 13 * FR);
    tl.to("#cutF", { opacity: 0, duration: 2.5 * FR, ease: "none" }, 14.2 * FR);
  }
  // hold(): the footage freezes at HOLD (bake.py baked the freeze into the plate); the still head cutout takes over so a script word stays behind the head
  function hold() { tl.set("#cutE", { opacity: 1 }, HOLD); }
