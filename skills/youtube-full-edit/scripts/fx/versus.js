// fx/versus.js: a two-sided "wrong way / right way" card for intros, on a flat background. The left panel lands on
// its word; the right panel lands on its word, and as it does the left one dims and a line strikes through it.
// o: left "Wrong way", right "Right way", at_left (t0 + .1), at_right (t0 + 45 %), leftNote "", rightNote "",
//    size 120, color "#F4EDE3", accent "#FF6A13", dim .32, icons true (✕ / ✓ drawn as strokes), out .22.
// Duration: 1.5-5 s. Box: full frame or any wide area.
FX.versus = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { left: "Wrong way", right: "Right way", leftNote: "", rightNote: "", size: 120, color: B.cream, accent: B.or,
    dim: .32, icons: true, out: .22 });
  const aL = o.at_left ?? o.t0 + .1, aR = o.at_right ?? o.t0 + (o.t1 - o.t0) * .45;
  FX.css("versus", `
.fx-vs{position:absolute;inset:0;display:grid;grid-template-columns:1fr 1fr;align-items:center;padding:0 6%}
.fx-vs .p{position:relative;display:flex;flex-direction:column;gap:22px;padding:0 6%}
.fx-vs .h{font-family:${B.sans};font-weight:900;letter-spacing:-.045em;line-height:.95;overflow:hidden;padding-bottom:.06em}
.fx-vs .h i{display:inline-block;font-style:normal}
.fx-vs .n{font-family:${B.mono};font-size:22px;letter-spacing:.24em;text-transform:uppercase;opacity:.7}
.fx-vs svg{width:86px;height:86px;overflow:visible}
.fx-vs .st{position:absolute;left:4%;top:50%;height:10px;width:92%;transform-origin:0 50%;transform:scaleX(0)}
.fx-vs .dv{position:absolute;left:50%;top:22%;bottom:22%;width:2px;transform:scaleY(0)}`);
  const w = FX.el("div", "fx-vs", root);
  const dv = FX.el("div", "dv", w, `background:${o.color};opacity:.25`);
  const mk = (txt, note, ok, t) => {
    const p = FX.el("div", "p", w);
    if (o.icons) {
      p.insertAdjacentHTML("beforeend", ok
        ? `<svg viewBox="0 0 24 24" fill="none" stroke="${o.accent}" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12.5l5 5L20 6.5" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>`
        : `<svg viewBox="0 0 24 24" fill="none" stroke="${o.color}" stroke-width="2.6" stroke-linecap="round"><path d="M6 6l12 12M18 6L6 18" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>`);
      tl.to(p.querySelector("path"), { strokeDashoffset: 0, duration: .35, ease: "power2.out" }, t + .1);
    }
    const h = FX.el("div", "h", p, `font-size:${o.size}px;color:${ok ? o.accent : o.color}`);
    const i = FX.el("i", "", h); i.textContent = txt;
    tl.fromTo(i, { yPercent: 110 }, { yPercent: 0, duration: .45, ease: "expo.out" }, t);
    if (note) { const n = FX.el("div", "n", p, `color:${o.color}`); n.textContent = note; tl.fromTo(n, { opacity: 0, y: 10 }, { opacity: .7, y: 0, duration: .35 }, t + .15); }
    return p;
  };
  const L = mk(o.left, o.leftNote, false, aL);
  mk(o.right, o.rightNote, true, aR);
  const st = FX.el("div", "st", L, `background:${o.accent}`);
  tl.fromTo(dv, { scaleY: 0 }, { scaleY: 1, duration: .4, ease: "expo.out" }, aL + .1);
  tl.to(L, { opacity: o.dim, duration: .3 }, aR + .05);
  tl.to(st, { scaleX: 1, duration: .3, ease: "expo.out" }, aR + .08);
  gsap.set(w, { opacity: 0 }); tl.set(w, { opacity: 1 }, Math.max(o.t0, .001));   // never two sets at t=0: seeking drops one
  if (o.out > 0) tl.to(w, { opacity: 0, y: -24, duration: o.out, ease: "power3.in" }, o.t1 - o.out);
  tl.set(w, { opacity: 0 }, o.t1);
};
