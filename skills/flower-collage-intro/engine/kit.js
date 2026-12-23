  // ---------- helpers (everything is a pure function of timeline time) ----------
  function drive(t, d, fn, ease, T) {           // setter-driven so it holds on every seek
    const o = { _p: 0 }; Object.defineProperty(o, "p", { get() { return this._p; }, set(v) { this._p = v; fn(v); } });
    fn(0); (T || cur).fromTo(o, { p: 0 }, { p: 1, duration: d, ease: ease || "none" }, t);
  }
  function hsh(n) { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); }
  function stepped(id, a, b, build) {            // a scene whose inside runs on threes (about 10 fps), with paper "boil"
    const sub = gsap.timeline({ paused: true }); cur = sub; build(); cur = tl;
    const B = $$(id + " .boil"), C = $$(id + " .boilc"), P = $(id + " .pstep");
    const jig = (els, n, p, r) => els.forEach((el, j) => {
      el.style.transform = "translate(" + ((hsh(n * 13 + j * 7.3) - .5) * 2 * p).toFixed(2) + "px," + ((hsh(n * 29 + j * 3.1 + 5) - .5) * 2 * p).toFixed(2) + "px) rotate(" + ((hsh(n * 17 + j * 11.7 + 9) - .5) * 2 * r).toFixed(3) + "deg)"; });
    drive(a, b - a, (p) => {
      const n = Math.floor((a + (b - a) * p) / STEP + 1e-4);
      sub.time((n + 0.5) * STEP, false); jig(B, n, 2.4, 0.8); jig(C, n, 1.4, 0.3);
      if (P) P.style.backgroundPosition = Math.round(hsh(n * 3.7) * 512) + "px " + Math.round(hsh(n * 5.3 + 2) * 512) + "px";
    }, "none", tl);
  }
  function chars(sel) {
    const out = [];
    $$(sel).forEach((el) => {
      const walk = (node) => {
        Array.from(node.childNodes).forEach((n) => {
          if (n.nodeType === 3) {
            const frag = document.createDocumentFragment();
            n.textContent.split("").forEach((c) => {
              if (c === " ") { frag.appendChild(document.createTextNode(" ")); return; }
              const s = document.createElement("span"); s.className = "ch"; s.setAttribute("data-layout-allow-occlusion", ""); s.textContent = c; frag.appendChild(s); out.push(s);
            });
            node.replaceChild(frag, n);
          } else if (n.nodeType === 1) walk(n);
        });
      };
      walk(el);
      const g = el.closest(".gT,.gC"); if (g) g.classList.add("nobg");
    });
    return out;
  }
  function land(sel, t, o) { o = o || {}; cur.fromTo(sel, { opacity: 0, y: o.y == null ? 18 : o.y, scale: o.s || 1 }, { opacity: 1, y: 0, scale: 1, duration: o.d || 0.16, ease: "power3.out" }, t); }
  function lands(sel, times, o) { $$(sel + " .w").forEach((el, i) => { if (times[i] != null) land(el, times[i], o); }); }
  function pop(sel, t, o) { o = o || {}; cur.fromTo(sel, { opacity: 0, scale: o.s || 1.28, rotation: o.r == null ? -5 : o.r }, { opacity: 1, scale: 1, rotation: 0, duration: o.d || 0.22, ease: "power2.out" }, t); }
  function write(sel, t, d) { const cs = chars(sel); cur.fromTo(cs, { opacity: 0, x: -12, y: 8 }, { opacity: 1, x: 0, y: 0, duration: 0.12, ease: "power2.out", stagger: (d || 0.26) / cs.length }, t); return cs; }
  function grow(sel, t, o) { o = o || {}; cur.fromTo(sel, { scale: 0, rotation: o.r == null ? -40 : o.r }, { scale: 1, rotation: o.r1 || 0, duration: o.d || 0.5, ease: "back.out(2.1)" }, t); }
  function drift(sel, t0, t1, from, to) { cur.fromTo(sel, from, Object.assign({ duration: t1 - t0, ease: "none" }, to), t0); }
  function draw(sel, t, d) { cur.fromTo(sel, { strokeDasharray: 1, strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: d, ease: "power2.inOut" }, t); }
  function cam(px, py, sx, sy, zoom) { const s = 0.75 * zoom; return { x: sx - px * s, y: sy - py * s, scale: s }; }
  function rng(seed) { let a = seed >>> 0; return () => { a |= 0; a = (a + 0x6d2b79f5) | 0; let x = Math.imul(a ^ (a >>> 15), 1 | a); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; }; }
  function pixelReveal(sel, t, d, o) {           // mosaic build
    const el = $(sel), w = o.w, h = o.h, cell = o.cell || 30, R = rng(o.seed || 7);
    const cols = Math.ceil(w / cell), rows = Math.ceil(h / cell), cells = [];
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) cells.push({ x: c * cell, y: r * cell, k: (c / cols) * 0.72 + R() * 0.28 });
    drive(t, d, (p) => {
      if (p >= 0.999) { el.style.clipPath = "none"; return; }
      let a = ""; for (const q of cells) if (q.k <= p) a += "M" + q.x + " " + q.y + "h" + (cell + 0.6) + "v" + (cell + 0.6) + "h-" + (cell + 0.6) + "z";
      el.style.clipPath = "path('" + (a || "M0 0") + "')";
    });
  }

  // ---------- scene windows and transitions ----------
  function win(i, a, b) { if (a > 0) tl.set("#s" + i, { visibility: "visible" }, a); if (b != null) tl.set("#s" + i, { visibility: "hidden" }, b); }
  function push(o, n, t0, d, axis, dir, ease) {  // both scenes travel together; directional blur follows the real speed
    const E = gsap.parseEase(ease || "power3.inOut"), L = axis === "x" ? 1920 : 1080, so = $("#s" + o), sn = $("#s" + n);
    const g = $(axis === "x" ? "#fbxg" : "#fbyg"), url = "url(#" + (axis === "x" ? "fbx" : "fby") + ")";
    drive(t0, d, (p) => {
      const e = E(p), v = Math.abs(E(Math.min(1, p + 0.02)) - E(Math.max(0, p - 0.02))) / 0.04, on = p > 0.001 && p < 0.999;
      gsap.set(so, { [axis]: -dir * e * L }); gsap.set(sn, { [axis]: dir * (1 - e) * L });
      const sd = Math.min(60, v * L * 0.014);
      g.setAttribute("stdDeviation", axis === "x" ? sd.toFixed(1) + " 0" : "0 " + sd.toFixed(1));
      so.style.filter = on && sd > 0.6 ? url : ""; sn.style.filter = on && sd > 0.6 ? url : "";
    }, "none", tl);
  }
  function burnCut(o, n, t) {                    // hard cut under a film burn's white peak, inside one push-in
    tl.fromTo("#s" + o + "in", { scale: 1 }, { scale: 1.05, duration: 0.16, ease: "power2.in" }, t - 0.16);
    tl.fromTo("#s" + n + "in", { scale: 1.08 }, { scale: 1, duration: 0.55, ease: "expo.out" }, t);
  }
  function tail(id, a, b) { tl.to(id, { opacity: 0, duration: b - a, ease: "none" }, a); }   // the burn's red wash fades instead of dropping off
