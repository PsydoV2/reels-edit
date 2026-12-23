// fx/cover_title.js: a magazine-cover title BEHIND the speaker (youtube-hook-intro cutout scenes).
// Rather than splitting the line around their head, it runs behind them like a magazine cover.
// One or two huge words fill the width of the frame at head height; the speaker (the cutout layer above) overlaps the
// middle and the word still reads. Each word rises out of a mask on its spoken time, the block drifts slowly larger
// for depth against the camera push, and an optional soft glow sits behind them.
// o: words [[w, t], ...] | text, lines (split into lines: list of word counts, e.g. [1, 1]; default one line),
//    y .30 (vertical centre, fraction of the box), fill .92 (fraction of the box width the longest line fills),
//    color "#F4EDE3", accent [] (words in orange), outline false (accent words as outline instead),
//    drift .06 (scale grows by this over the window), glow true (orange glow behind the head), glowX .5, glowY .42,
//    font "anton" (tall condensed display, best behind a person) | "sans" (Montserrat 900)
//    | "serif" (Instrument Serif italic), out .3 (fade out at the end; 0 = cut).
//    (kicker exists, but tiny mono eyebrow labels read as filler: leave it empty.)
// Duration: 1.5-8 s. Box: full frame (default).
FX.cover_title = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { lines: null, y: .3, fill: .92, color: B.cream, accent: [], outline: false, drift: .06, glow: true,
    glowX: .5, glowY: .42, kicker: "", font: "anton", out: .3 });
  // per-face: family, weight, letter-spacing, line-height, average cap width in em (for fitting), cap max (of box h)
  const F = { anton: ['"Anton", sans-serif', 400, "-.01em", .9, .47, .5], sans: [B.sans, 900, "-.05em", .84, .74, .42],
    serif: [B.serif, 400, "-.02em", .86, .5, .5] }[o.font] || [B.sans, 900, "-.05em", .84, .74, .42];
  FX.css("cover_title", `
.fx-ct{position:absolute;inset:0}
.fx-ct .gl{position:absolute;width:62%;height:90%;border-radius:50%;transform:translate(-50%,-50%);opacity:0;
  background:radial-gradient(closest-side,rgba(255,106,19,.55),rgba(255,106,19,.18) 55%,rgba(255,106,19,0));filter:blur(30px)}
.fx-ct .blk{position:absolute;left:0;right:0;transform-origin:50% 60%;text-align:center}
.fx-ct .kk{font-family:${B.mono};font-weight:500;font-size:26px;letter-spacing:.32em;text-transform:uppercase;margin-bottom:14px;opacity:0;text-shadow:0 1px 10px rgba(0,0,0,.6)}
.fx-ct .ln{display:block;white-space:nowrap;text-transform:uppercase}
.fx-ct .m{display:inline-block;overflow:hidden;vertical-align:top;padding:.02em .015em .06em}
.fx-ct .m > i{display:inline-block;font-style:normal}
.fx-ct .m.ol > i{color:transparent !important;-webkit-text-stroke:.022em currentColor}`);
  const w = FX.el("div", "fx-ct", root);
  let glow = null;
  if (o.glow) glow = FX.el("div", "gl", w, `left:${o.glowX * 100}%;top:${o.glowY * 100}%`);
  const blk = FX.el("div", "blk", w);
  if (o.kicker) { const k = FX.el("div", "kk", blk, `color:${B.or2}`); k.textContent = o.kicker; tl.fromTo(k, { opacity: 0, y: 10 }, { opacity: 1, y: 0, duration: .4, ease: "power3.out" }, o.t0); }
  const words = o.words || String(o.text).split(/\s+/).map((x, i) => [x, o.t0 + .05 + i * .18]);
  const counts = o.lines || [words.length];
  // size each line so the longest fills `fill` of the width (Montserrat 900 caps run ~.74em a character at -.05em)
  let k = 0;
  const lineWords = counts.map((n) => { const ws = words.slice(k, k + n); k += n; return ws; });
  const longest = Math.max(...lineWords.map((ws) => ws.map((x) => x[0]).join(" ").length));
  const size = Math.min(o.h * F[5], (o.w * o.fill) / (longest * F[4]));
  lineWords.forEach((ws) => {
    const ln = FX.el("div", "ln", blk, `font-size:${size}px;color:${o.color};font-family:${F[0]};font-weight:${F[1]};` +
      `letter-spacing:${F[2]};line-height:${F[3]}${o.font === "serif" ? ";font-style:italic;text-transform:none" : ""}`);
    ws.forEach(([x, t], i) => {
      const m = FX.el("span", "m", ln), inner = FX.el("i", "", m);
      inner.textContent = x;
      if (o.font === "serif") inner.style.fontStyle = "italic";   // the .m > i rule would set it upright
      if (FX.isAccent(x, o.accent)) { if (o.outline) m.classList.add("ol"); inner.style.color = B.or; m.style.color = B.or; }
      tl.fromTo(inner, { yPercent: 160 }, { yPercent: 0, duration: .55, ease: "expo.out" }, Math.max(o.t0, t - .06));   // tall faces (Anton) overflow their line box: start well below the mask
      if (i < ws.length - 1) ln.appendChild(document.createTextNode(" "));
    });
  });
  const hBlk = lineWords.length * size * F[3] + (o.kicker ? 50 : 0);
  blk.style.top = `${o.h * o.y - hBlk / 2}px`;
  gsap.set(w, { opacity: 0 }); tl.set(w, { opacity: 1 }, Math.max(o.t0, .001));
  tl.fromTo(blk, { scale: 1 }, { scale: 1 + o.drift, duration: o.t1 - o.t0, ease: "none", immediateRender: false }, o.t0);
  if (glow) tl.fromTo(glow, { opacity: 0, scale: .85 }, { opacity: 1, scale: 1, duration: 1.2, ease: "power2.out", immediateRender: false }, o.t0);
  if (o.out > 0) tl.to(w, { opacity: 0, duration: o.out, ease: "power2.in" }, o.t1 - o.out);
  tl.set(w, { opacity: 0 }, o.t1);
};
