  const tl = gsap.timeline({ paused: true });
  const FR = 1001 / 30000, $ = (s) => document.querySelector(s), $$ = (s) => Array.from(document.querySelectorAll(s));
  const F = (n) => n * FR + 0.0005;                    // a time that sits on a frame edge: every scene change uses F(frame)

  // ---------- everything is a pure function of timeline time (the renderer only seeks) ----------
  function drive(t, d, fn, ease) { const o = { _p: 0 }; Object.defineProperty(o, "p", { get() { return this._p; }, set(v) { this._p = v; fn(v); } }); fn(0); tl.fromTo(o, { p: 0 }, { p: 1, duration: d, ease: ease || "none" }, t); }
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
  function win(i, a, b) { if (a > 0) tl.set("#s" + i, { visibility: "visible" }, a); if (b != null) tl.set("#s" + i, { visibility: "hidden" }, b); }

  // ---------- words ----------
  // the look's word move: each word comes out of a soft blur in 5 frames, on the frame it is spoken
  function wd(el, t, o) { o = o || {}; tl.fromTo(el, { opacity: 0, y: o.y == null ? 7 : o.y, filter: "blur(" + (o.b || 12) + "px)" }, { opacity: 1, y: 0, filter: "blur(0px)", duration: o.d || 0.17, ease: "power2.out" }, t); }
  function wds(sel, times, o) { $$(sel + " .w").forEach((el, i) => { if (times[i] != null) wd(el, times[i], o); }); }
  // the heavy word: dim and very soft, it takes about 12 frames to sharpen
  function big(el, t, o) { o = o || {}; tl.fromTo(el, { opacity: 0, scale: 0.95, filter: "blur(" + (o.b || 34) + "px)" }, { opacity: 1, scale: 1, filter: "blur(0px)", duration: o.d || 0.4, ease: "power2.out" }, t); }
  // the one serif word: lands brighter and a little larger than it rests
  function serif(el, t) { tl.fromTo(el, { opacity: 0, scale: 1.25, filter: "blur(14px) brightness(2)" }, { opacity: 1, scale: 1, filter: "blur(0px) brightness(1)", duration: 0.32, ease: "power2.out" }, t); }

  // ---------- small parts ----------
  function draw(sel, t, d) { gsap.set(sel, { opacity: 0 }); tl.set(sel, { opacity: 1 }, t); tl.fromTo(sel, { strokeDasharray: 1, strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "power2.inOut" }, t); }
  function pop(sel, t, d) { tl.fromTo(sel, { opacity: 0, scale: 0.2 }, { opacity: 1, scale: 1, duration: d || 0.3, ease: "back.out(1.35)" }, t); }
  // thought bubble: small dot, bigger dot, then the disc, 2 frames apart; t is when the first dot pops
  function bubble(d2, d1, bb, t) { pop(d2, t, 0.16); pop(d1, t + 0.05, 0.18); pop(bb, t + 0.10, 0.24); }
  // every scene drifts: a slow linear scale so no frame is still (use different amounts on text and on the speaker for depth)
  function drift(sel, a, b, s0, s1) { tl.fromTo(sel, { scale: s0 }, { scale: s1, duration: b - a, ease: "none" }, a); }
  // a white stroke that lets go at t0 and runs the path with a bright head and a stretching tail, arriving at t1
  function comet(sel, t0, t1, o) { o = o || {}; const el = $(sel), L = el.getTotalLength(), D0 = o.len || 88, lead = o.lead || 108, w0 = o.w || 40;
    drive(t0, t1 - t0, (p) => { const e = Math.pow(p, 2.3), head = lead + (L - lead) * e, D = D0 + 240 * Math.sin(Math.PI * Math.min(1, e * 1.05)) * (0.35 + 0.65 * p);
      el.style.opacity = p > 0 ? 1 : 0; el.style.strokeWidth = (w0 - 10 * p).toFixed(1);
      el.style.strokeDasharray = D.toFixed(1) + " " + (L * 3).toFixed(1); el.style.strokeDashoffset = (-(head - D)).toFixed(1); }); }
  // a few lime pixel blocks that fade up and away beside a word (host = an empty .in div, R = rng(seed))
  let _bk = 0;
  function blocks(host, x, y, t, n, R) { const g = 44, used = {}; let cx = 0, cy = 0;
    for (let i = 0; i < n; i++) { const el = document.createElement("div"); el.className = "blk"; el.id = "kb" + (_bk++); el.style.left = (x + cx * g) + "px"; el.style.top = (y + cy * g) + "px"; $(host).appendChild(el);
      const on = t + Math.floor(R() * 3) * FR, life = (3 + Math.floor(R() * 4)) * FR, a = [1, 0.75, 0.45][Math.floor(R() * 3)];
      tl.to(el, { opacity: a, duration: 3 * FR, ease: "sine.out" }, on); tl.to(el, { opacity: 0, duration: 6 * FR, ease: "sine.inOut" }, on + life + 2 * FR);
      used[cx + "," + cy] = 1; for (let k = 0; k < 8; k++) { const d = [[1, 0], [0, 1], [-1, 0], [0, -1]][Math.floor(R() * 4)]; if (!used[(cx + d[0]) + "," + (cy + d[1])]) { cx += d[0]; cy += d[1]; break; } } } }
  // glass cards fly out of one point to their places, big ones first: list = [[cx, cy, scale, time], ...], html(i) = the card's inside
  let _cd = 0;
  function cards(host, O, list, html) { list.forEach((c, i) => { const el = document.createElement("div"); el.className = "lcard"; el.id = "kc" + (_cd++); el.style.left = (c[0] - 130) + "px"; el.style.top = (c[1] - 75) + "px"; el.innerHTML = html(i); $(host).appendChild(el);
    tl.fromTo(el, { opacity: 0, x: (O.x - c[0]) * 0.85, y: (O.y - c[1]) * 0.85, scale: c[2] * 0.22, filter: "blur(9px)" }, { opacity: 1, x: 0, y: 0, scale: c[2], filter: "blur(0px)", duration: 0.5, ease: "power3.out" }, c[3]); }); }
  // sparks around a point for the first frames of a scene
  function sparks(host, O, t, n, R) { for (let i = 0; i < n; i++) { const a = R() * 6.283, r = 60 + R() * 240, s = 4 + R() * 7, el = document.createElement("div"); el.className = "spk";
    el.style.cssText = "left:" + (O.x + r * Math.cos(a) - s / 2).toFixed(0) + "px;top:" + (O.y + r * Math.sin(a) * 0.95 - s / 2).toFixed(0) + "px;width:" + s.toFixed(1) + "px;height:" + s.toFixed(1) + "px"; $(host).appendChild(el);
    const t1 = t + Math.floor(R() * 5) * FR; tl.set(el, { opacity: 0.5 + R() * 0.5 }, t1); tl.to(el, { opacity: 0, scale: 0.3, duration: (3 + Math.floor(R() * 5)) * FR, ease: "power1.in" }, t1 + FR); } }

  // ---------- scene changes: no cuts at all ----------
  // The old scene keeps pushing in and going soft for OUT seconds, the new one dissolves in over it for XD (8 frames)
  // while the old one is still moving, then the new one settles out of blur. Both sides always move the same way.
  const XD = 8 * FR, OUT = 0.42;
  function openIn(sel, d) { tl.fromTo(sel, { scale: 1.42, filter: "blur(30px)" }, { scale: 1, filter: "blur(0px)", duration: d || 0.75, ease: "power3.out" }, 0); }
  function xfade(n, t) { tl.fromTo("#s" + n, { opacity: 0 }, { opacity: 1, duration: XD, ease: "sine.inOut" }, t); }
  function sOut(sel, t) { tl.fromTo(sel, { filter: "blur(0px)", scale: 1 }, { filter: "blur(30px)", scale: 1.16, duration: OUT + XD, ease: "power2.in", immediateRender: false }, t - OUT); }
  function sIn(sel, t) { tl.fromTo(sel, { filter: "blur(30px)" }, { filter: "blur(0px)", duration: 0.85, ease: "power2.out" }, t); }
  // object match: push into one small thing (from = its centre) so it travels to where the next scene's object sits (to)
  function pushInto(sel, t, from, to, o) { o = o || {}; const d = o.out == null ? OUT : o.out; gsap.set(sel, { transformOrigin: from[0] + "px " + from[1] + "px" });
    tl.fromTo(sel, { scale: 1, x: 0, y: 0, filter: "blur(0px)" }, { scale: o.scale || 3, x: to[0] - from[0], y: to[1] - from[1], filter: "blur(" + (o.blur || 28) + "px)", duration: d + XD, ease: "power2.in", immediateRender: false }, t - d); }
  // ...and the next scene's object grows out of blur to meet it
  function meet(sel, t, o) { o = o || {}; tl.fromTo(sel, { scale: o.from || 0.62, filter: "blur(24px)" }, { scale: 1, filter: "blur(0px)", duration: o.d || 0.9, ease: "power3.out" }, t); }
  function tail(id, a, b) { tl.to(id, { opacity: 0, duration: b - a, ease: "none" }, a); }   // the burn's red wash fades instead of dropping off
  // a jump cut of the clip's own inside a studio scene: half a second of push on the speaker with the cut in the middle of it.
  // sel wraps the speaker's block and has its transform-origin on the face; alternate 1 -> 1.08 and 1.08 -> 1 down a film.
  function punch(sel, t, a, b) { tl.fromTo(sel, { scale: a }, { scale: b, duration: 16 * FR, ease: "power2.inOut", immediateRender: false }, t - 8 * FR); }
  // words that make way for the next ones in the same scene
  function gone(sel, t, d) { tl.to(sel, { opacity: 0, filter: "blur(10px)", duration: d || 0.16, ease: "power1.in" }, t); }
