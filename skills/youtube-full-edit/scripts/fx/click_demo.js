// fx/click_demo.js: a pointer crosses a screenshot and presses a button on the word. The page leans in a little towards
// the button first; on the press the button darkens and one ring opens from the pointer; then a line of text can appear
// under the page saying what happened.
//
// o.src, o.url      the screenshot and its address-bar text
// o.capture         the capture's .json, with o.find (button text) or o.select (its selector); or o.rect in image px
// o.size            image size in px when there is no capture (default 2880x1800)
// o.at_click        60 % in    when it presses: put it on "click"
// o.travel          .9         seconds the pointer takes to get there
// o.lean            1.18       how far the page grows towards the button (1 = not at all)
// o.note            ""         the line under the page after the press    o.accent []  words of it in orange serif
// o.bg              a colour behind the page
// Duration: 3-8 s. Box: full frame.
FX.click_demo = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { travel: 0.9, lean: 1.18, note: "", accent: [] });
  if (o.bg) root.style.background = o.bg;
  const press = o.at_click == null ? o.t0 + (o.t1 - o.t0) * 0.6 : o.at_click, set = press - o.travel - 0.12;
  const all = FX.el("div", "", root, "position:absolute;inset:0;opacity:0");
  const pg = FX.page(all, o.src, Object.assign({ room: o.note ? 0.7 : 0.76 }, o)), [x, y, w, h] = pg.spot(o);
  const cx = x + w * 0.62, cy = y + h * 0.6;                      // a hand never lands dead centre
  const shade = FX.el("div", "", pg.view, `position:absolute;left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:${Math.min(14, h / 3)}px;background:#000;opacity:0`);
  const ring = FX.el("div", "", pg.view, `position:absolute;left:${cx - 60}px;top:${cy - 60}px;width:120px;height:120px;border-radius:50%;border:5px solid ${B.or};opacity:0`);
  const hand = FX.el("div", "", pg.view, "position:absolute;left:0;top:0;width:44px;height:56px;opacity:0;transform-origin:4px 4px");
  hand.innerHTML = '<svg width="44" height="56" viewBox="0 0 22 28"><path d="M2 2v19l5-4.6 3.4 8 3.8-1.6-3.4-7.8H18z" fill="#111" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg>';
  tl.fromTo(all, { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.45, ease: "power2.out", immediateRender: false }, o.t0);
  gsap.set(pg.win, { transformOrigin: `${cx}px ${cy + 46}px` });
  tl.to(pg.win, { scale: o.lean, duration: o.travel + 0.3, ease: "sine.inOut" }, set);
  // the way there: along the page first and up or down later, which bends the path without a drawn curve
  const sx = cx + (cx < pg.view.offsetWidth / 2 ? 1 : -1) * pg.view.offsetWidth * 0.42, sy = Math.min(pg.view.offsetHeight - 70, cy + 190);
  tl.set(hand, { x: sx, y: sy }, Math.max(o.t0, set - 0.05));
  tl.to(hand, { opacity: 1, duration: 0.2 }, set);
  tl.to(hand, { x: cx, duration: o.travel, ease: "power2.inOut" }, set);
  tl.to(hand, { y: cy, duration: o.travel, ease: "power3.inOut" }, set);
  tl.to(hand, { scale: 0.82, duration: 0.08, yoyo: true, repeat: 1, ease: "none" }, press - 0.08);
  tl.to(shade, { opacity: 0.24, duration: 0.08, ease: "none" }, press - 0.08);
  tl.to(shade, { opacity: 0, duration: 0.3 }, press + 0.08);
  tl.fromTo(ring, { opacity: 0.9, scale: 0.15 }, { opacity: 0, scale: 1.5, duration: 0.55, ease: "power1.out", immediateRender: false }, press);
  if (o.note) {
    const line = FX.el("div", "", all, `position:absolute;left:0;right:0;bottom:${0.022 * o.h}px;text-align:center`);
    const pill = FX.el("span", "", line, `display:inline-block;padding:14px 34px;border-radius:16px;background:${B.ink};color:#fff;font:700 34px/1.25 ${B.sans}`);
    FX.split(pill, o.note).words.forEach((e) => { if (FX.isAccent(e.textContent, o.accent)) e.style.cssText += `;font:italic 400 1.2em/1 ${B.serif};color:${B.or2}`; });
    tl.fromTo(line, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.35, ease: "power2.out" }, press + 0.35);
  }
  tl.to(all, { opacity: 0, duration: 0.2, ease: "none" }, o.t1 - 0.2);
};
