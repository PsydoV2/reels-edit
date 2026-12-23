/* Shared helpers for the teaser scenes (saas-product-demo skill). Everything here builds GSAP tweens at absolute
   times or renders from a time value, so every frame is a pure function of the timeline. */
window.VF = (() => {
  const INK = "#f4f4f5", SOFT = "#a9a9b2", DARK = "#17171c";

  const ic = (n, s = 18) =>
    `<svg class="ico" viewBox="0 0 24 24" width="${s}" height="${s}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${(window.VF_ICONS || {})[n] || ""}</svg>`;

  /* <i data-ic="mic" data-s="18"></i> → inline lucide icon */
  function icons(root) {
    root.querySelectorAll("[data-ic]").forEach(e => { e.innerHTML = ic(e.dataset.ic, +e.dataset.s || 18); });
  }

  /* Wrap each word of el's text nodes in <span class="w">; child elements marked .w stay as one word. */
  function split(el) {
    if (el.__split) return el.__split;
    const out = [];
    [...el.childNodes].forEach(n => {
      if (n.nodeType === 3) {
        const parts = n.textContent.split(/(\s+)/);
        const frag = document.createDocumentFragment();
        parts.forEach(p => {
          if (!p) return;
          if (/^\s+$/.test(p)) { frag.appendChild(document.createTextNode(" ")); return; }
          const s = document.createElement("span"); s.className = "w"; s.textContent = p; frag.appendChild(s); out.push(s);
        });
        el.replaceChild(frag, n);
      } else if (n.nodeType === 1) {
        if (n.classList.contains("w")) out.push(n);
        else out.push(...split(n));
      }
    });
    el.__split = out;
    return out;
  }

  /* v3 motion (motion-toolkit): claims rise word by word out of their own masks on an AE curve, timed to the voiceover,
     and leave up through the same masks, faster than they came. No blur-in: blur comes from speed (render blur). */
  const C = (window.AE && AE.C) || {};
  const LAND = C.land || "expo.out", LEAVE = C.leave || "power3.in";
  function mask(w) {
    if (w.parentNode && w.parentNode.classList && w.parentNode.classList.contains("vf-mask")) return w.parentNode;
    const m = document.createElement("span");
    m.className = "vf-mask";
    m.style.cssText = "display:inline-block;overflow:hidden;vertical-align:top;padding:.08em .06em .18em;margin:-.08em -.06em -.18em";
    w.parentNode.insertBefore(m, w); m.appendChild(w); w.style.display = "inline-block";
    return m;
  }
  const rise = (tl, w, t, dur = 0.42) =>
    tl.fromTo(w, { yPercent: 112, rotation: 4, transformOrigin: "0% 100%" }, { yPercent: 0, rotation: 0, duration: dur, ease: LAND }, t);

  /* Word-by-word arrival. mode "rise" (claims): masked rise at even steps (use say() when a VO line exists).
     mode "transcript": the app's live transcript, a word appears soft grey and turns ink two words later. Returns the end time. */
  function words(tl, el, at, { step = 0.07, dur = 0.42, mode = "rise", ink = INK, soft = SOFT, lag = 2 } = {}) {
    const ws = split(el);
    ws.forEach((w, i) => {
      const t = at + i * step;
      if (mode === "transcript") {
        tl.fromTo(w, { opacity: 0, filter: "blur(5px)", color: soft }, { opacity: 1, filter: "blur(0px)", duration: 0.14, ease: "power2.out" }, t);
        tl.to(w, { color: ink, duration: 0.25, ease: "power1.out" }, t + lag * step);
      } else { mask(w); rise(tl, w, t, dur); }
    });
    return at + (ws.length - 1) * step + (mode === "transcript" ? 0.14 : dur);
  }

  /* A claim spoken by the voiceover: each word rises at the moment it is said (window.VO from tools/vo_place.py).
     line = VO line id, t0 = this scene's start on the film. Words the VO doesn't say get times between their
     neighbours. minAt holds every word until a local time (e.g. after a cut). Returns { start, end, voEnd } local. */
  const norm = x => String(x).toLowerCase().replace(/[^a-z0-9']/g, "");
  const same = (a, b) => a === b || (a.length >= 3 && b.startsWith(a)) || (b.length >= 3 && a.startsWith(b));
  function say(tl, el, line, t0, { minAt = -Infinity, dur = 0.42, lead = 0.04, fallbackAt = 0.4 } = {}) {
    const L = window.VO && window.VO.lines && window.VO.lines[line];
    const ws = split(el);
    // no voice yet (scaffold, or the line was cut): the words rise at even steps from fallbackAt, so the scene still plays
    if (!L || !L.words || !L.words.length) {
      const at = Math.max(minAt, fallbackAt);
      tl.set(el, { autoAlpha: 0 }, 0); tl.set(el, { autoAlpha: 1 }, at);
      return { start: at, end: words(tl, el, at, { step: 0.16, dur }), voEnd: at + ws.length * 0.16 };
    }
    const vo = L.words.map(w => ({ n: norm(w[0]), t: w[1] - t0 - lead }));
    let j = 0;
    const T = ws.map(w => {
      const n = norm(w.textContent);
      for (let k = j; k < vo.length; k++) if (same(n, vo[k].n)) { j = k + 1; return vo[k].t; }
      return null;
    });
    const known = T.map((t, i) => (t == null ? null : i)).filter(i => i != null);
    if (!known.length) T.forEach((_, i) => (T[i] = vo[0].t + i * 0.12));
    else T.forEach((t, i) => {
      if (t != null) return;
      const a = known.filter(k => k < i).pop(), b = known.find(k => k > i);
      if (a == null) T[i] = T[b] - (b - i) * 0.12;
      else if (b == null) T[i] = T[a] + (i - a) * 0.14;
      else T[i] = T[a] + ((T[b] - T[a]) * (i - a)) / (b - a);
    });
    ws.forEach((w, i) => { mask(w); rise(tl, w, Math.max(minAt, T[i]), dur); });
    const ts = T.map(t => Math.max(minAt, t));
    // the block itself is off until its first word (so nothing reads it as text while it waits in its masks)
    tl.set(el, { autoAlpha: 0 }, 0);
    tl.set(el, { autoAlpha: 1 }, Math.max(0, Math.min(...ts)));
    return { start: Math.min(...ts), end: Math.max(...ts) + dur, voEnd: L.end - t0 };
  }

  /* Exit: the words leave up through their masks, quicker than they came, accelerating. */
  function wordsOut(tl, el, at, { step = 0.022, dur = 0.24, hide = true } = {}) {
    const ws = split(el);
    ws.forEach((w, i) => { mask(w); tl.to(w, { yPercent: -112, duration: dur, ease: LEAVE }, at + i * step); });
    // once its words have left, the block is switched off too (so nothing reads it as text sitting over the next shot)
    if (hide) tl.set(el, { autoAlpha: 0 }, at + (ws.length - 1) * step + dur + 0.02);
  }

  /* Letters of a name: an AE range selector sweeps them up out of their masks (motion-toolkit textRange). */
  function letters(tl, el, at, { dur = 0.9, width = 0.55 } = {}) {
    if (window.AE) return AE.textRange(tl, el, at, dur, { by: "chars", from: { yPercent: 115, rotation: 8 }, origin: "0% 100%", width, shape: "kit.land" });
    const txt = el.textContent; el.textContent = "";
    return [...txt].map((ch, i) => { const s = document.createElement("span"); s.style.display = "inline-block"; s.textContent = ch; el.appendChild(s);
      tl.fromTo(s, { opacity: 0 }, { opacity: 1, duration: 0.2 }, at + i * 0.06); return s; });
  }

  /* Typing into a field: characters appear at cps, with an optional caret element following. */
  function typeOn(tl, el, str, at, cps = 30) {
    const proxy = { n: 0 };
    el.textContent = "";
    tl.to(proxy, { n: str.length, duration: str.length / cps, ease: "none",
      onUpdate: () => { el.textContent = str.slice(0, Math.round(proxy.n)); } }, at);
    return at + str.length / cps;
  }

  /* A render(t) driven by the timeline (deterministic on any seek). */
  function drive(tl, dur, render) {
    const p = { t: 0 };
    tl.fromTo(p, { t: 0 }, { t: dur, duration: dur, ease: "none", onUpdate: () => render(p.t) }, 0);
    render(0);
  }

  /* The app's waveform: 20 bars, level 0..1 from a function of t. */
  const AMP = [.35, .6, .9, .5, .75, 1, .55, .8, .4, .95, .6, .7, .45, .85, .5, .65, .9, .4, .7, .55];
  function wave(bars, t, lv) {
    bars.forEach((b, i) => {
      const osc = .35 + .65 * Math.abs(Math.sin(t * (5.2 + (i % 5) * .9) + i * 1.7));
      const h = 12 + (Math.max(12, AMP[i % AMP.length] * 100) * osc - 12) * lv;
      b.style.height = h.toFixed(1) + "%"; b.style.opacity = (.35 + .55 * lv).toFixed(3);
    });
  }

  const mmss = s => `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(Math.floor(s % 60)).padStart(2, "0")}`;
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const ramp = (t, a, d) => clamp((t - a) / d);
  const eout = x => 1 - Math.pow(1 - clamp(x), 3);

  /* The cursor: a plain macOS-style arrow. */
  const CURSOR = `<svg viewBox="0 0 24 24" width="64" height="64"><path d="M5 2.5v18.2l4.6-4.4 3.1 6.9 3.1-1.4-3-6.8h6.4z" fill="#fff" stroke="#111" stroke-width="1.3" stroke-linejoin="round"/></svg>`;

  return { INK, SOFT, DARK, ic, icons, split, mask, words, say, wordsOut, letters, typeOn, drive, wave, mmss, clamp, ramp, eout, CURSOR };
})();
