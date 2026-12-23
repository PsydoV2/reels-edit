// fx/kinetic_type.js: clean kinetic typography for intros: fast, on flat backgrounds. Each word rises out of a mask on its spoken time with a hard
// ease; accent words are Instrument Serif italic in the accent colour; "mark" words get a solid highlight bar that
// sweeps in behind them. The block leaves with a fast mask-down. No blur, no glow, no particles.
// o: words [[w, t], ...] | text (evenly spaced), accent [], mark [], size 150, weight 900, align "left"|"center",
//    color "#F4EDE3", accentColor "#FF6A13", markColor "#FF6A13", markText "#0A0A0B", kicker "" (mono label above),
//    upper false, leading .98, out .22 (exit length; 0 = cut), valign "center"|"top"|"bottom",
//    lines null (word counts per line, e.g. [2, 2] -> "edited by" / "Claude Code"; default: wrap to the box).
// Duration: any; words land on their times. Box: whatever area the type may fill (it wraps inside it).
FX.kinetic_type = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { accent: [], mark: [], size: 150, weight: 900, align: "left", color: B.cream, accentColor: B.or,
    markColor: B.or, markText: B.ink, kicker: "", upper: false, leading: .98, out: .22, valign: "center", lines: null });
  FX.css("kinetic_type", `
.fx-kt{position:absolute;inset:0;display:flex;flex-direction:column;gap:18px}
.fx-kt .kk{font-family:${B.mono};font-weight:500;font-size:22px;letter-spacing:.28em;text-transform:uppercase;opacity:0}
.fx-kt .ln{font-family:${B.sans};letter-spacing:-.045em}
.fx-kt .m{display:inline-block;overflow:hidden;vertical-align:top;padding:.04em .02em .12em;margin:-.04em -.02em -.12em;position:relative}
.fx-kt .m > i{display:inline-block;font-style:normal}
.fx-kt .m.ac > i{font-family:${B.serif};font-style:italic;font-weight:400;letter-spacing:-.02em;font-size:1.12em;line-height:.9}
.fx-kt .m .bar{position:absolute;left:0;right:0;top:.14em;bottom:.1em;transform:scaleX(0);transform-origin:0 50%;z-index:-1}
.fx-kt .m.mk{isolation:isolate;padding:.04em .1em .12em;margin:-.04em -.1em -.12em}`);
  const wrap = FX.el("div", "fx-kt", root, `justify-content:${{ top: "flex-start", bottom: "flex-end" }[o.valign] || "center"};text-align:${o.align}`);
  if (o.kicker) { const k = FX.el("div", "kk", wrap, `color:${o.accentColor}`); k.textContent = o.kicker; tl.fromTo(k, { opacity: 0, x: -14 }, { opacity: 1, x: 0, duration: .35, ease: "power3.out" }, o.t0); }
  const ln = FX.el("div", "ln", wrap, `font-size:${o.size}px;font-weight:${o.weight};line-height:${o.leading};color:${o.color}`);
  const words = o.words || String(o.text).split(/\s+/).map((w, i, a) => [w, o.t0 + .05 + i * Math.min(.16, (o.t1 - o.t0 - .6) / a.length)]);
  words.forEach(([w, t], i) => {
    const m = FX.el("span", "m", ln), inner = FX.el("i", "", m);
    inner.textContent = o.upper ? w.toUpperCase() : w;
    const isA = FX.isAccent(w, o.accent), isM = FX.isAccent(w, o.mark);
    if (isA) { m.classList.add("ac"); inner.style.color = o.accentColor; }
    const at = Math.max(o.t0, t - .06);
    tl.fromTo(inner, { yPercent: 112 }, { yPercent: 0, duration: .42, ease: "expo.out" }, at);
    if (isM) {
      m.classList.add("mk"); const bar = FX.el("span", "bar", m, `background:${o.markColor}`); m.insertBefore(bar, inner);
      tl.fromTo(bar, { scaleX: 0 }, { scaleX: 1, duration: .32, ease: "expo.out" }, at + .12);
      tl.to(inner, { color: o.markText, duration: .01 }, at + .2);
    }
    if (i < words.length - 1) {
      let brk = false, acc = 0;
      if (o.lines) for (const n of o.lines) { acc += n; if (acc === i + 1) brk = true; }
      ln.appendChild(brk ? document.createElement("br") : document.createTextNode(" "));
    }
  });
  gsap.set(wrap, { opacity: 0 }); tl.set(wrap, { opacity: 1 }, Math.max(o.t0, .001));   // never two sets at t=0: seeking drops one
  if (o.out > 0) tl.to(wrap.querySelectorAll(".m > i, .kk"), { yPercent: -112, opacity: 0, duration: o.out, ease: "power3.in", stagger: .012 }, o.t1 - o.out);
  tl.set(wrap, { opacity: 0 }, o.t1);
};
