// fx/white_flash.js: a soft flash of light over a cut. The frame lifts towards one colour in the three frames before the
// cut, stays there for one frame so the cut itself is never seen, then clears. An overlay: it never moves the footage.
//
// o.cut       .1 s in    when the footage cuts (same clock as t0/t1)
// o.color     "#FFF8EE"  the light; keep it warm and pale
// o.strength  .8         how much of the frame it covers at the cut (1 = solid colour)
// Duration: 0.25-0.6 s.
FX.white_flash = function (tl, root, o) {
  o = FX.opt(o, { color: "#FFF8EE", strength: 0.8 });
  const frame = 1001 / 30000, cut = o.cut == null ? o.t0 + 0.1 : o.cut;
  const up = Math.max(o.t0, cut - 3 * frame), clear = Math.min(cut + frame, o.t1 - frame);
  const light = FX.el("div", "", root, `position:absolute;inset:0;background:${o.color};opacity:0`);
  FX.driver(tl, o.t0, o.t1, (t) => {
    let k = 0;
    if (t > up && t < cut) k = (t - up) / (cut - up);
    else if (t >= cut && t <= clear) k = 1;
    else if (t > clear && t < o.t1) k = Math.pow((o.t1 - t) / (o.t1 - clear), 2);
    light.style.opacity = (k * o.strength).toFixed(4);
  });
};
