// fx/soft_blur.js: a calm change of topic. The picture slips out of focus, the footage's own cut happens while it is
// soft, and it comes back sharp. Nothing is drawn; it only blurs o.target.
// Going soft takes a little less time than coming back, so the new shot has time to settle.
//
// o.target  "#cam"      the layer to blur
// o.cut     40 % in     when the footage cuts (same clock as t0/t1)
// o.most    18          blur in px at the cut, for a 1080 px high frame
// Duration: 0.6-1.2 s.
FX.soft_blur = function (tl, root, o) {
  o = FX.opt(o, { target: "#cam", most: 18 });
  const cut = o.cut == null ? o.t0 + (o.t1 - o.t0) * 0.4 : o.cut;
  const move = FX.camera(o.target), high = o.h || 1080, most = (o.most * high) / 1080;
  FX.driver(tl, o.t0, o.t1, (t) => {
    if (t <= o.t0 || t >= o.t1) return move(null);
    const near = t < cut ? (t - o.t0) / (cut - o.t0) : (o.t1 - t) / (o.t1 - cut);   // 0 at the ends, 1 on the cut
    const blur = most * near * near * (3 - 2 * near);
    // a blurred layer goes see-through for about two blur widths at its edges: grow it just enough to push that off screen
    move({ blur, grow: 1 + (4 * blur) / high });
  });
};
