// fx/cam_shake.js: a decaying, deterministic camera shake on o.target for impacts,
// stat slams and "wait, what?" beats. Seeded layered sines (no Math.random), a short attack, an exponential
// decay that is tapered to exactly zero at o.t1, and a matching overscale so the frame edge never shows.
// Moves o.target through FX.camera, so it adds to soft_blur or a GSAP punch-in, and lets go of the target outside t0..t1.
//
// Timing: 0.25-1.2 s. 0.3-0.5 s for a single hit; up to 1.2 s with a lower decay for a rumble.
//
// o.target  "#cam"  layer to shake
// o.amp     14      peak offset in px at 1080p
// o.rot     .5      peak roll in degrees (0 = none)
// o.freq    13      main frequency in Hz (8-20 reads as a hit; 4-6 as a handheld wobble)
// o.decay   7       exponential decay rate per second (0 = constant until the end taper)
// o.attack  .03     seconds to reach full strength
// o.axis    "both"  "both" | "x" | "y"
// o.cover   true    overscale with the shake so no black edge shows
// o.seed    7       change it for a different (still deterministic) pattern
FX.cam_shake = function (tl, root, o) {
  o = FX.opt(o, { target: "#cam", amp: 14, rot: .5, freq: 13, decay: 7, attack: .03, axis: "both", cover: true, seed: 7 });
  const D = Math.max(1e-3, o.t1 - o.t0);
  const tg = document.querySelector(o.target), W = (tg && tg.offsetWidth) || 1920, H = (tg && tg.offsetHeight) || 1080;
  const k = Math.min(W, H) / 1080, A = o.amp * k;
  const r = FX.rng(o.seed), ph = () => r() * Math.PI * 2;
  const chan = () => ({ p1: ph(), p2: ph(), p3: ph(), m2: 1.62 + r() * .3, m3: 2.71 + r() * .4 });
  const cx = chan(), cy = chan(), cr = chan();
  const n = (c, t) => .62 * Math.sin(2 * Math.PI * o.freq * t + c.p1) + .28 * Math.sin(2 * Math.PI * o.freq * c.m2 * t + c.p2)
    + .1 * Math.sin(2 * Math.PI * o.freq * c.m3 * t + c.p3);
  // overscale that covers the largest translate plus the corner swing of the roll
  const rr = (o.rot * Math.PI) / 180, coverS = 1 + (2 * A) / Math.min(W, H) + Math.abs(rr) * Math.max(W, H) / Math.min(W, H);
  const cam = FX.camera(o.target);
  FX.driver(tl, o.t0, o.t1, (t) => {
    const d = t - o.t0;
    if (d <= 0 || t >= o.t1) { cam(null); return; }
    const env = Math.min(1, d / Math.max(1e-3, o.attack)) * Math.exp(-o.decay * d) * FX.ease.outCubic(FX.clamp((o.t1 - t) / Math.min(.12, D * .4)));
    cam({
      x: o.axis === "y" ? 0 : A * env * n(cx, d),
      y: o.axis === "x" ? 0 : A * env * n(cy, d),
      turn: o.rot * env * n(cr, d),
      grow: o.cover ? 1 + (coverS - 1) * env : 1,
    });
  });
};
