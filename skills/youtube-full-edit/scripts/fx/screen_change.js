// fx/screen_change.js: two screenshots, the old one and then the new one. The old page steps back and to the left and
// goes grey; the new page comes up in front of it on the right. Both stay in view, so the two can be compared.
//
// o.src, o.src2     the two screenshots (stills)     o.url, o.url2  text in each address bar
// o.size, o.size2   their size in px if not 2880x1800
// o.label, o.label2 a short tag under each ("Before", "After"); leave out for none
// o.at_change       45 % in     when the new page starts to come up: put it on "now" or "instead"
// o.bg              a colour behind them (default: whatever is under the effect)
// Duration: 3-9 s. Box: full frame.
FX.screen_change = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { label: "", label2: "" });
  if (o.bg) root.style.background = o.bg;
  const at = o.at_change == null ? o.t0 + (o.t1 - o.t0) * 0.45 : o.at_change;
  const all = FX.el("div", "", root, "position:absolute;inset:0");
  const make = (src, url, size) => {
    const holder = FX.el("div", "", all, "position:absolute;inset:0;opacity:0");
    return Object.assign(FX.page(holder, src, { w: o.w, h: o.h, room: 0.72, url, size }), { holder });
  };
  const old = make(o.src, o.url, o.size), fresh = make(o.src2, o.url2, o.size2);
  const tag = (text, x, color, ink) => {
    const e = FX.el("div", "", all, `position:absolute;left:${x * o.w}px;bottom:${0.045 * o.h}px;transform:translateX(-50%);padding:12px 28px;border-radius:12px;` +
      `background:${color};color:${ink};font:700 30px ${B.sans};opacity:0`);
    e.textContent = text;
    return e;
  };
  tl.fromTo(old.holder, { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.5, ease: "power2.out", immediateRender: false }, o.t0);
  tl.fromTo(old.win, { x: 0, y: 0, scale: 1, filter: "grayscale(0) brightness(1)" }, { x: -0.15 * o.w, y: -0.05 * o.h, scale: 0.74, filter: "grayscale(1) brightness(.84)", duration: 0.75, ease: "power2.inOut", immediateRender: false }, at);
  tl.set(fresh.holder, { opacity: 1 }, at + 0.12);           // solid from the start: it comes up from under the frame
  tl.fromTo(fresh.win, { x: 0.13 * o.w, y: 0.95 * o.h, scale: 0.86 }, { x: 0.13 * o.w, y: 0.015 * o.h, scale: 0.86, duration: 0.8, ease: "power3.out", immediateRender: false }, at + 0.12);
  if (o.label) tl.to(tag(o.label, 0.2, "#D9D5CF", B.ink), { opacity: 1, duration: 0.25 }, at + 0.55);
  if (o.label2) tl.to(tag(o.label2, 0.63, B.or, B.ink), { opacity: 1, duration: 0.25 }, at + 0.75);
  tl.to(all, { opacity: 0, duration: 0.2, ease: "none" }, o.t1 - 0.2);
};
