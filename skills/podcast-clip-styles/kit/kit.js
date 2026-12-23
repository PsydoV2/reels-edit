// kit.js: the same for every film. film.js starts with  const K = Kit()  and ends with  K.done().
// Everything on screen is a function of timeline time: no timers, no Math.random, nothing that plays by itself.
function Kit() {
  const FILM = window.FILM, F = 1 / FILM.fps, EPS = 0.004, END = FILM.end, W = FILM.W, H = FILM.H;
  const OX = FILM.ox, OY = FILM.oy, PX = W + 2 * OX, PY = H + 2 * OY, SUB = F / FILM.sub;       // SUB: one frame of the master render
  const tl = gsap.timeline({ paused: true });
  const $ = (s) => (typeof s === "string" ? document.querySelector(s) : s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const at = (t) => Math.max(0, Math.round(t / F) * F - EPS);              // just before a frame edge, so a change lands ON the frame
  const set = (s, v, t) => tl.set(s, v, at(t));
  const on = (s, a, b) => { set(s, { opacity: 1 }, a); if (b !== undefined) set(s, { opacity: 0 }, b); };
  // drive: run any function of progress 0..1 over a stretch of time (counters, canvases, the camera)
  function drive(t, d, fn, ease) { const o = { _p: 0 }; Object.defineProperty(o, "p", { get() { return this._p; }, set(v) { this._p = v; fn(v); } }); fn(0); tl.fromTo(o, { p: 0 }, { p: 1, duration: d, ease: ease || "none", immediateRender: false }, t); }
  // rng: seeded random numbers (the only kind allowed)
  function rng(a) { return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
  const E = Math.exp, st = (s) => $(s).style;
  // step: one move. It leaves on a fast exponential, is fastest on the seam (time c), settles on a slower one. It never stops dead or cuts.
  const step = (t, c, settle, leave) => { const X = settle / (settle + leave), d = t - c; return d < 0 ? X * E(leave * d) : 1 - (1 - X) * E(-settle * d); };

  // ---------------- the board: scenes sit side by side, one camera travels over them ----------------
  const SC = FILM.scenes, MV = FILM.moves, byId = {};
  { let c = 0, r = 0; SC.forEach((s, i) => { s.c = c; s.r = r; byId[s.id] = s; const m = MV[i], p = MV[i - 1]; if (m) { c += m.dx; r += m.dy; }
      s.a = p ? p.t - (7 / p.leave + 0.1) : 0; s.b = m ? m.t + (7 / m.settle + 0.1) : undefined; }); }
  SC.forEach((s) => on("#" + s.id, s.a, s.b)); gsap.set("#" + SC[0].id, { opacity: 1 });
  const world = (t) => { let x = 0, y = 0; MV.forEach((m) => { const p = step(t, m.t, m.settle, m.leave); x += m.dx * p; y += m.dy * p; }); return [x * PX, y * PY]; };

  // grounds: a new still every few frames, so paper and grain stay alive
  $$(".tex").forEach((el) => { const s = byId[el.dataset.scene], a = s.a, b = s.b === undefined ? END : s.b, sp = +el.dataset.step * F, im = Array.from(el.children); let n = 0, prev = null;
    for (let t = a; t < b - 0.001; t += sp) { const c = im[(n * 3) % im.length]; set(c, { opacity: 1, zIndex: 1 }, t); if (prev && prev !== c) set(prev, { opacity: 0, zIndex: 0 }, t); prev = c; n++; } });

  // ---------------- type ----------------
  function letters(el) { const t = el.textContent; el.textContent = ""; return Array.from(t).map((c) => { const s = document.createElement("span"); s.textContent = c; s.style.whiteSpace = "pre"; el.appendChild(s); return s; }); }
  // .ink (data-t, data-d): small words arrive letter by letter, in step with the voice
  $$(".ink").forEach((el) => { const t = +el.dataset.t, d = +el.dataset.d, L = letters(el); L.forEach((s, i) => { gsap.set(s, { opacity: 0 }); tl.to(s, { opacity: 1, duration: 0.1, ease: "none" }, t + (d * i) / L.length); }); });
  // rise: a word comes up letter by letter and settles. Any .rw with data-t does this by itself.
  function rise(el, t, o) { el = $(el); o = o || {}; const L = letters(el); gsap.set(el, { opacity: 1 });
    L.forEach((s, i) => { s.style.display = "inline-block"; gsap.set(s, { opacity: 0 }); const ti = at(t) + (o.st || 0.018) * i; tl.set(s, { opacity: 1 }, ti); tl.fromTo(s, { yPercent: 34, rotation: 5 }, { yPercent: 0, rotation: 0, duration: o.d || 0.5, ease: "expo.out", immediateRender: false }, ti); }); }
  $$(".rw").forEach((el) => rise(el, +el.dataset.t));
  // decode: the word shows up as digits in the accent colour that settle into letters, left to right
  function decode(el, t, d, seed) { el = $(el); const L = letters(el), R = rng(seed || 7), fin = L.map((s) => s.textContent), N = L.length, tab = L.map(() => Array.from({ length: 48 }, () => "0123456789"[Math.floor(R() * 10)])), tot = d + 0.08;
    L.forEach((s) => (s.style.display = "inline-block")); gsap.set(el, { opacity: 0 }); set(el, { opacity: 1 }, t);
    tl.fromTo(el, { y: 26 }, { y: 0, duration: 0.45, ease: "expo.out", immediateRender: false }, at(t));
    drive(at(t), tot, (p) => { const s = p * tot, n = Math.floor(s / F + 0.01); L.forEach((sp, i) => { const done = p >= 1 || s >= (d * (i + 1)) / N || !/[a-z]/i.test(fin[i]); const c = done ? fin[i] : tab[i][(n + i * 7) % 48]; if (sp.textContent !== c) sp.textContent = c; sp.style.color = done ? "" : "var(--accent)"; }); }); }
  // word: one big word at a time in the same spot (a = the frame it is said, b = the next word)
  function word(m, txt, a, b, o) { o = o || {}; const s = document.createElement("span"); s.className = "big " + (o.c || ""); s.innerHTML = txt; if (o.st) s.style.cssText += o.st; $(m).appendChild(s); on(s, a, b);
    tl.fromTo(s, { y: 48, scale: 0.985 }, { y: 0, scale: 1, duration: 0.4, ease: "expo.out", immediateRender: false }, at(a));
    if (b !== undefined && o.out !== 0) tl.to(s, { y: -24, duration: 0.07, ease: "expo.in" }, at(b) - 0.07); return s; }
  // draw: a stroke draws itself (the path needs pathLength="1"). pop: a thing lands with a small overshoot.
  function draw(sel, t, d, ease) { gsap.set(sel, { strokeDasharray: 1, strokeDashoffset: 1 }); tl.to(sel, { strokeDashoffset: 0, duration: d, ease: ease || "power2.out" }, at(t)); }
  function pop(sel, t, o) { o = o || {}; on(sel, t); tl.fromTo(sel, { scale: o.from || 0.5, rotation: o.rot || 0 }, { scale: 1, rotation: 0, duration: o.d || 0.4, ease: "back.out(2.2)", immediateRender: false, transformOrigin: o.origin || "50% 50%" }, at(t)); }

  // ---------------- the speaker's shot ----------------
  // shot(id, fn, face): how the footage is framed while scene `id` is on. fn(t) -> [zoom, slideX, slideY]; face = the point the zoom holds still.
  const shots = {}, shot = (id, fn, face) => { shots[id] = { fn, face: face || "50% 35%" }; };
  const SP = SC.filter((s) => !s.ground), SW = SP.slice(0, -1).map((s, i) => (s.b + SP[i + 1].a) / 2);    // the footage hops to its next scene while a ground covers it
  const cell = (t) => { let k = 0; while (k < SW.length && t >= SW[k]) k++; return SP[k]; };
  // each(fn): fn(t) runs on every frame with the camera. slide(sel, fn): move something by a function of time, smeared by its own speed.
  const hooks = [], each = (fn) => hooks.push(fn);
  // crop(fn): when the footage is cropped (a wide source in a tall film), fn(t) -> [x%, y%] says which part stays in frame
  let cropFn = null; const crop = (fn) => { cropFn = fn; };
  let nf = 0;
  function slide(sel, fn) { const id = "kmb" + nf++, ns = "http://www.w3.org/2000/svg", f = document.createElementNS(ns, "filter"), g = document.createElementNS(ns, "feGaussianBlur");
    f.setAttribute("id", id); f.setAttribute("x", "-5%"); f.setAttribute("y", "-5%"); f.setAttribute("width", "110%"); f.setAttribute("height", "110%"); f.setAttribute("color-interpolation-filters", "sRGB"); f.appendChild(g); $("#kitdefs").appendChild(f);
    each((t) => { const p = fn(t), q = fn(t + SUB), vx = Math.abs(q[0] - p[0]) * 0.5, vy = Math.abs(q[1] - p[1]) * 0.5; st(sel).transform = `translate(${p[0]}px,${p[1]}px)`;
      g.setAttribute("stdDeviation", vx.toFixed(2) + " " + vy.toFixed(2)); st(sel).filter = vx + vy > 0.6 ? `url(#${id})` : "none"; }); }

  const mb = $("#mbg"), rt = $("#rt"), flash = FILM.open !== "none" && !SC[0].ground, CL = FILM.close;
  function camera(t) {
    const w = world(t), w2 = world(t + SUB), vx = Math.abs(w2[0] - w[0]), vy = Math.abs(w2[1] - w[1]);       // px per frame of the master render
    const s = cell(t);
    if (s) { const sh = shots[s.id] || { fn: (u) => [1.06 + 0.012 * Math.max(0, u - s.a), 0, 0], face: "50% 35%" }, L = sh.fn(t);
      st("#camw").transform = `translate(${s.c * PX - w[0]}px,${s.r * PY - w[1]}px)`; st("#cam").transformOrigin = sh.face; st("#cam").transform = `translate(${L[1] || 0}px,${L[2] || 0}px) scale(${L[0]})`; }
    if (flash) { const fl = 1.6 * E(-11 * t); st("#cam").filter = fl > 0.01 ? `brightness(${1 + fl}) blur(${(10 * E(-12 * t)).toFixed(2)}px)` : "none"; }   // the film opens out of a flash of light
    SC.forEach((p) => { const x = p.c * PX - w[0], y = p.r * PY - w[1]; st("#" + p.id).transform = `translate(${x}px,${y}px)`;
      st("#" + p.id + "z").transform = `translate(${x * 0.13}px,${y * 0.13}px) scale(${p.base * (1 + p.drift * Math.max(0, t - p.a - 0.4))})`; });   // content lags its ground a little (depth) and never sits still
    // fills the gaps between master frames, so a fast move smears instead of strobing
    const sx = vx * 0.5, sy = vy * 0.5; if (sx + sy > 0.9) { mb.setAttribute("stdDeviation", sx.toFixed(2) + " " + sy.toFixed(2)); st("#world").filter = "url(#mb)"; } else st("#world").filter = "none";
    if (cropFn) { const c = cropFn(t); st("#plate").objectPosition = c[0] + "% " + c[1] + "%"; }
    hooks.forEach((h) => h(t));
    rt.setAttribute("seed", 1 + (Math.floor(t / (3 * F) + 0.01) % 9));                                          // pencil boil: hand-drawn marks are redrawn every 3 frames
    if (CL) { const e = H * 0.505 * E(Math.min(0, t - CL) * 12), go = t >= CL - 0.85; st("#ct").transform = `translateY(${go ? e : 0}px)`; st("#cb").transform = `translateY(${go ? -e : 0}px)`; }
  }
  function done() {
    drive(0, END, (p) => camera(p * END));
    tl.set({}, {}, END);
    window.__timelines = window.__timelines || {}; const PH = FILM.phase || 0; let out = tl;
    if (PH) { out = gsap.timeline({ paused: true }); out.fromTo(tl, { time: PH }, { time: END + PH, duration: END, ease: "none" }, 0); }
    window.__timelines["main"] = out;
  }
  return { tl, $, $$, at, set, on, drive, rng, E, step, letters, rise, decode, word, draw, pop, shot, crop, each, slide, done, scene: (id) => byId[id], F, END, W, H, SUB, FILM };
}
