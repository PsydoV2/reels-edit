// fx/light_hit.js: a brief warm light leak over the frame on a beat: an orange
// bloom with a hot cream core enters from one side, flares with a thin anamorphic streak, drifts a little and
// burns off. The whole layer is screen-blended (root gets mix-blend-mode), so it only ever adds light.
// Overlay only; deterministic (seeded flicker, pure function of time).
//
// Timing: 0.35-1.5 s. 0.4-0.6 s as a hit on a cut or slam; 1-1.5 s as a slow leak across a calm beat.
//
// o.side      "left"         where the light comes from: left | right | top | top-left | top-right
// o.at        (none)         [x, y] start of the hot core as fractions of the box; overrides side
// o.drift     .16            how far the leak travels across the window, share of the width
// o.intensity .9             0-1 peak strength
// o.color     FX.brand.or    main bloom colour
// o.color2    FX.brand.or2   secondary bloom colour
// o.core      "#FFE6C8"      hot core / streak colour (warm cream)
// o.streak    true           thin horizontal anamorphic streak through the core
// o.wash      .28            0-1 overall warm wash from the light's side (lifts the shadows orange)
// o.attack    .18            share of the window spent rising (the rest decays)
// o.blend     "screen"       mix-blend-mode of the layer ("plus-lighter" is harsher, fully additive)
// o.seed      3              flicker pattern
FX.light_hit = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { side: "left", drift: .16, intensity: .9, color: B.or, color2: B.or2, core: "#FFE6C8", streak: true,
    wash: .28, attack: .18, blend: "screen", seed: 3 });
  const D = Math.max(1e-3, o.t1 - o.t0), W = o.w || 1920, H = o.h || 1080;
  const starts = { left: [.06, .3], right: [.94, .3], top: [.5, -.04], "top-left": [.08, .02], "top-right": [.92, .02] };
  const at = o.at || starts[o.side] || starts.left;
  const dx = at[0] > .6 ? -1 : at[0] < .4 ? 1 : 0, dy = dx === 0 ? 1 : .25;   // travel inward from the side
  root.style.mixBlendMode = o.blend;
  const rgba = (c, a) => { let h = String(c).replace("#", ""); if (h.length === 3) h = h.split("").map((x) => x + x).join(""); const n = parseInt(h.slice(0, 6), 16); return `rgba(${(n >> 16) & 255},${(n >> 8) & 255},${n & 255},${a})`; };
  const wrap = FX.el("div", "", root, "position:absolute;inset:0;overflow:hidden;pointer-events:none");
  const ang = Math.round(Math.atan2(dy, dx) * 180 / Math.PI + 90);
  const wash = FX.el("div", "", wrap, `position:absolute;inset:0;opacity:0;background:linear-gradient(${ang}deg, ${rgba(o.color, .85)} 0%, ${rgba(o.color2, .35)} 35%, rgba(0,0,0,0) 75%)`);
  const blob = (size, c, a) => FX.el("div", "", wrap, `position:absolute;left:0;top:0;width:${size}px;height:${size}px;margin:${-size / 2}px 0 0 ${-size / 2}px;` +
    `border-radius:50%;opacity:0;will-change:transform,opacity;background:radial-gradient(closest-side, ${rgba(c, a)} 0%, ${rgba(c, a * .45)} 45%, rgba(0,0,0,0) 100%)`);
  const big = blob(H * 1.5, o.color, 1), mid = blob(H * .85, o.color2, 1), hot = blob(H * .34, o.core, 1);
  let st = null;
  if (o.streak) st = FX.el("div", "", wrap, `position:absolute;left:0;top:0;width:${W * 1.5}px;height:${H * .07}px;margin:${-H * .035}px 0 0 ${-W * .75}px;opacity:0;` +
    `background:radial-gradient(closest-side, ${rgba(o.core, 1)} 0%, ${rgba(o.color2, .55)} 30%, rgba(0,0,0,0) 100%)`);
  const r = FX.rng(o.seed), f1 = 7 + r() * 4, f2 = 15 + r() * 6, p1 = r() * 6.28, p2 = r() * 6.28;
  FX.driver(tl, o.t0, o.t1, (t) => {
    const p = (t - o.t0) / D;
    if (p <= 0 || p >= 1) { [wash, big, mid, hot, st].forEach((e) => e && (e.style.opacity = "0")); return; }
    const env = (p < o.attack ? FX.ease.outCubic(p / o.attack) : Math.pow(1 - (p - o.attack) / (1 - o.attack), 2)) * o.intensity;
    const fl = 1 + .07 * Math.sin(f1 * t * 6.283 + p1) + .04 * Math.sin(f2 * t * 6.283 + p2);   // filament flicker
    const e = FX.clamp(env * fl);
    const m = FX.ease.outCubic(p), x = (at[0] + dx * o.drift * m) * W, y = (at[1] + dy * o.drift * .35 * m) * H;
    const sw = .85 + .3 * FX.ease.outCubic(Math.min(1, p / o.attack));   // the bloom swells as it hits
    wash.style.opacity = (o.wash * e).toFixed(4);
    big.style.opacity = (.75 * e).toFixed(4);
    big.style.transform = `translate(${(x - dx * W * .05).toFixed(1)}px, ${y.toFixed(1)}px) scale(${(sw * 1.05).toFixed(4)})`;
    mid.style.opacity = (.85 * e).toFixed(4);
    mid.style.transform = `translate(${(x + dx * W * .03).toFixed(1)}px, ${(y + H * .04).toFixed(1)}px) scale(${sw.toFixed(4)})`;
    hot.style.opacity = FX.clamp(1.15 * e).toFixed(4);
    hot.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) scale(${(sw * (.8 + .4 * e)).toFixed(4)})`;
    if (st) {
      st.style.opacity = (.8 * Math.pow(e, 1.4)).toFixed(4);
      st.style.transform = `translate(${x.toFixed(1)}px, ${y.toFixed(1)}px) scaleX(${(.7 + .5 * e).toFixed(4)})`;
    }
  });
};
