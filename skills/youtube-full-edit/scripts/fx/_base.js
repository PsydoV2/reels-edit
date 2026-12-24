// fx/_base.js: shared runtime for the effects (see fx/README.md).
// Every effect registers FX.<name> = function (tl, root, o) and builds its own DOM inside `root`
// (an absolutely positioned box the caller sized). It adds tweens to the composition's single paused
// GSAP timeline `tl` at ABSOLUTE times o.t0..o.t1 (seconds). Deterministic and seek-safe: no clocks,
// no requestAnimationFrame, no unseeded Math.random; per-frame work goes through FX.driver().
(function () {
  const FX = (window.FX = window.FX || {});
  // The house palette and fonts: change them here to put every effect in your own brand (o overrides them per call).
  FX.brand = {
    or: "#FF6A13", or2: "#FF8A3D", blue: "#4C8DFF", ink: "#0A0A0B", white: "#FFFFFF", cream: "#F4EDE3",
    sans: '"Montserrat", sans-serif', serif: '"Helvetica Neue", Helvetica, Arial, sans-serif', mono: '"JetBrains Mono", monospace',
  };
  FX.opt = (o, defaults) => Object.assign({}, defaults, o || {});

  // Runs fn(t) on every frame between t0 and t1 (absolute seconds), and once at t0 so a seek before the
  // window still leaves the first state in place. fn must be a pure function of t.
  FX.driver = function (tl, t0, t1, fn) {
    const p = { v: 0 };
    fn(t0);
    tl.to(p, { v: 1, duration: Math.max(1e-3, t1 - t0), ease: "none", onUpdate: () => fn(t0 + p.v * (t1 - t0)) }, t0);
  };

  // Seeded PRNG (mulberry32): FX.rng(seed)() -> [0,1)
  FX.rng = function (seed) {
    let a = (seed >>> 0) || 1;
    return function () {
      a |= 0; a = (a + 0x6d2b79f5) | 0;
      let t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  };

  FX.clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
  FX.ease = {
    outCubic: (k) => 1 - Math.pow(1 - k, 3),
    inOutCubic: (k) => (k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2),
    outExpo: (k) => (k >= 1 ? 1 : 1 - Math.pow(2, -10 * k)),
  };
  FX.bezier = function (x1, y1, x2, y2) {
    const cx = 3 * x1, bx = 3 * (x2 - x1) - cx, ax = 1 - cx - bx, cy = 3 * y1, by = 3 * (y2 - y1) - cy, ay = 1 - cy - by;
    const sx = (t) => ((ax * t + bx) * t + cx) * t, sy = (t) => ((ay * t + by) * t + cy) * t, dx = (t) => (3 * ax * t + 2 * bx) * t + cx;
    return function (x) {
      let t = x;
      for (let i = 0; i < 8; i++) { const e = sx(t) - x, d = dx(t); if (Math.abs(e) < 1e-6 || Math.abs(d) < 1e-6) break; t -= e / d; }
      return sy(FX.clamp(t));
    };
  };

  FX.el = function (tag, cls, parent, style) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (style) e.style.cssText = style;
    if (parent) parent.appendChild(e);
    return e;
  };
  FX.css = function (id, text) {                      // inject a stylesheet once per effect
    if (document.getElementById("fxcss-" + id)) return;
    const s = document.createElement("style"); s.id = "fxcss-" + id; s.textContent = text; document.head.appendChild(s);
  };
  // Split text into word spans (and optionally char spans). Returns {words:[el], chars:[el]}.
  FX.split = function (parent, text, { chars = false, wordClass = "fxw", charClass = "fxc" } = {}) {
    const words = [], all = [];
    String(text).split(/\s+/).filter(Boolean).forEach((w, i, arr) => {
      const we = FX.el("span", wordClass, parent, "display:inline-block;white-space:pre");
      if (chars) for (const ch of w) { const c = FX.el("span", charClass, we, "display:inline-block"); c.textContent = ch; all.push(c); }
      else we.textContent = w;
      words.push(we);
      if (i < arr.length - 1) parent.appendChild(document.createTextNode(" "));
    });
    return { words, chars: all };
  };
  // Words in o.accent (lower-case, punctuation stripped) get the serif accent treatment.
  FX.isAccent = (w, accent) => (accent || []).map((a) => a.toLowerCase()).includes(String(w).toLowerCase().replace(/[^\w$%'-]/g, ""));

  // FX.camera(selector) -> move(v): lets several effects move the same element without fighting. Each caller gets its own
  // slot; v = {x, y, turn, grow, blur} (px, px, degrees, scale factor, px), or null to let go. Slots add up (grow
  // multiplies). It writes the separate translate / rotate / scale / filter properties, so a GSAP transform on the same
  // element still works, and clears them again once every slot is empty.
  const slots = new Map();
  FX.camera = function (selector) {
    const el = document.querySelector(selector);
    if (!el) return () => {};
    if (!slots.has(el)) slots.set(el, []);
    const list = slots.get(el), mine = list.push(null) - 1;
    return function (v) {
      list[mine] = v;
      const live = list.filter(Boolean), sum = (key) => live.reduce((n, q) => n + (q[key] || 0), 0);
      const grow = live.reduce((n, q) => n * (q.grow || 1), 1), blur = sum("blur");
      el.style.translate = live.length ? `${sum("x").toFixed(2)}px ${sum("y").toFixed(2)}px` : "";
      el.style.rotate = live.length ? `${sum("turn").toFixed(4)}deg` : "";
      el.style.scale = live.length ? grow.toFixed(5) : "";
      el.style.filter = blur > 0.05 ? `blur(${blur.toFixed(2)}px)` : "";
    };
  };

  // FX.page(root, src, o) -> {win, view, spot}: a screenshot in a plain browser window, centred in the box.
  // o: size [W, H] of the image in px (or o.capture.size), url (text in the address bar), room (share of the box it may
  // fill, .8), dark. spot(o) turns a region into window px [x, y, w, h]: o.find (a phrase) or o.select looked up in
  // o.capture (the .json that capture.mjs writes), or o.rect in image px.
  FX.page = function (root, src, o) {
    const [iw, ih] = o.size || (o.capture && o.capture.size) || [2880, 1800];
    const bar = 46, room = o.room || 0.8, k = Math.min((o.w * room) / iw, (o.h * room - bar) / ih);
    const w = Math.round(iw * k), h = Math.round(ih * k), ink = o.dark ? "#1B1C20" : "#F3F1EE";
    const win = FX.el("div", "", root, `position:absolute;left:${(o.w - w) / 2}px;top:${(o.h - h - bar) / 2}px;width:${w}px;height:${h + bar}px;` +
      `border-radius:18px;overflow:hidden;background:${ink};box-shadow:0 30px 70px rgba(0,0,0,.42)`);
    const head = FX.el("div", "", win, `height:${bar}px;display:flex;align-items:center;justify-content:center;font:600 17px ${FX.brand.sans};color:${o.dark ? "#F1F1F4" : "#23211F"}`);
    head.textContent = o.url || "";
    const view = FX.el("div", "", win, `position:relative;width:${w}px;height:${h}px;overflow:hidden`);
    FX.el("img", "", view, "position:absolute;inset:0;width:100%;height:100%;display:block").src = src;
    const spot = function (q) {
      let r = q.rect;
      const cap = o.capture || {};
      if (!r && q.select) r = ((cap.selects || {})[q.select] || [])[0];
      if (!r && q.find) {                              // a phrase may run over several lines: take the box round them
        const L = ((cap.finds || {})[q.find] || [])[0];
        if (L) { const x = Math.min(...L.map((a) => a[0])), y = Math.min(...L.map((a) => a[1])); r = [x, y, Math.max(...L.map((a) => a[0] + a[2])) - x, Math.max(...L.map((a) => a[1] + a[3])) - y]; }
      }
      if (!r) throw new Error("fx: region not in the capture: " + (q.select || q.find || "give find, select or rect"));
      return r.map((n) => n * k);
    };
    return { win, view, spot };
  };
})();
