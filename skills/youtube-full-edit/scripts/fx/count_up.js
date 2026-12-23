// fx/count_up.js: one number on a plain card that counts to its value, with a line under it saying what it is and a bar
// that fills as it counts. For a figure said out loud ("we sold four hundred loaves").
//
// o.value     100          where it stops      o.from  0     where it starts
// o.before    ""           text in front ("$") o.after ""    text behind ("%", " loaves")
// o.decimals  0            digits after the point
// o.label     ""           the line under the number
// o.at_count  t0 + .35     when it starts counting: put it on the first word of the number
// o.count_dur 1.1          how long it counts; it ends on the exact value
// o.size      150          number height in px  o.color  orange  the bar
// Duration: 2-6 s. Box: a side column, or the full frame (the card sits in the middle).
FX.count_up = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { value: 100, from: 0, before: "", after: "", decimals: 0, label: "", count_dur: 1.1, size: 150, color: B.or });
  if (o.bg) root.style.background = o.bg;
  const start = o.at_count == null ? o.t0 + 0.35 : o.at_count;
  const show = (n) => o.before + n.toLocaleString("en-US", { minimumFractionDigits: o.decimals, maximumFractionDigits: o.decimals }) + o.after;
  const mid = FX.el("div", "", root, "position:absolute;inset:0;display:flex;align-items:center;justify-content:center");
  const card = FX.el("div", "", mid, `position:relative;overflow:hidden;background:${B.cream};border-radius:30px;padding:44px 60px 52px;color:${B.ink};` +
    `font-family:${B.sans};text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.35);opacity:0`);
  const big = FX.el("div", "", card, `position:relative;font-weight:800;font-size:${o.size}px;line-height:1;letter-spacing:-.04em;font-variant-numeric:tabular-nums;white-space:nowrap`);
  // the finished number, invisible, holds the width so the card never changes size while the live one counts on top
  FX.el("span", "", big, "visibility:hidden").textContent = show(o.value);
  const live = FX.el("span", "", big, "position:absolute;inset:0");
  if (o.label) FX.el("div", "", card, "margin-top:18px;font-weight:600;font-size:32px;color:#4A4743").textContent = o.label;
  const bar = FX.el("div", "", card, `position:absolute;left:0;bottom:0;width:100%;height:10px;background:${o.color};transform-origin:0 50%;transform:scaleX(0)`);
  tl.fromTo(card, { opacity: 0, y: 46 }, { opacity: 1, y: 0, duration: 0.42, ease: "power2.out", immediateRender: false }, o.t0);
  FX.driver(tl, o.t0, o.t1, (t) => {
    const k = Math.sin(FX.clamp((t - start) / o.count_dur) * Math.PI / 2);
    live.textContent = show(k > 0.9999 ? o.value : o.from + (o.value - o.from) * k);
    bar.style.transform = `scaleX(${k.toFixed(4)})`;
  });
  tl.to(card, { opacity: 0, y: 24, duration: 0.3, ease: "power1.in" }, o.t1 - 0.3);
};
