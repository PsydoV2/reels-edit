// fx/tool_stack.js: a short stack of calm-glass chips, each a real logo plus a name, landing one by one beside the speaker
// ("how I did this" -> the tools the video uses). A thin orange rail on the inner side draws as they land.
// o: items [[logo (project-relative), name, t, sub?], ...], side "right" (chips align to the outer edge; rail on the
//    inner side) | "left", kicker "" (small mono line above), size 30 (name px), gap 16, out .3.
// Duration: 1.5-6 s. Box: a side column, about 520 px wide.
FX.tool_stack = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { items: [], side: "right", kicker: "", size: 30, gap: 16, out: .3 });
  FX.css("tool_stack", `
.fx-ts{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center}
.fx-ts .kk{width:calc(100% - 26px);font-family:${B.mono};font-weight:500;font-size:20px;letter-spacing:.26em;text-transform:uppercase;color:${B.or2};margin-bottom:6px;opacity:0}
.fx-ts .ch{position:relative;width:calc(100% - 26px);box-sizing:border-box;display:flex;align-items:center;gap:16px;padding:14px 22px 14px 14px;border-radius:20px;opacity:0;isolation:isolate;overflow:hidden;
  background:linear-gradient(165deg,rgba(255,255,255,.1),rgba(255,255,255,.03) 45%,rgba(255,255,255,.05)),rgba(14,14,18,.5);
  backdrop-filter:blur(14px) saturate(150%);-webkit-backdrop-filter:blur(14px) saturate(150%);
  box-shadow:0 14px 34px rgba(0,0,0,.32),inset 0 1px 0 rgba(255,255,255,.22)}
.fx-ts .ch::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;pointer-events:none;
  background:linear-gradient(140deg,rgba(255,255,255,.42),rgba(255,255,255,.06) 35%,rgba(255,255,255,0) 60%,rgba(255,255,255,.12));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.fx-ts .tile{flex:none;width:58px;height:58px;border-radius:15px;background:#fff;display:flex;align-items:center;justify-content:center;
  box-shadow:0 4px 12px rgba(0,0,0,.25)}
.fx-ts .tile img{width:36px;height:36px;object-fit:contain}
.fx-ts .nm{font-family:${B.sans};font-weight:700;color:#fff;letter-spacing:-.01em;line-height:1.05}
.fx-ts .nm small{display:block;font-family:${B.mono};font-weight:500;font-size:13px;letter-spacing:.14em;text-transform:uppercase;color:rgba(255,255,255,.55);margin-top:5px}
.fx-ts .rail{position:absolute;top:12%;bottom:12%;width:3px;border-radius:2px;background:linear-gradient(${B.or},${B.or2});transform:scaleY(0);transform-origin:50% 0}`);
  const w = FX.el("div", "fx-ts", root, `align-items:${o.side === "right" ? "flex-end" : "flex-start"};gap:${o.gap}px`);
  const rail = FX.el("div", "rail", w, o.side === "right" ? "left:0" : "right:0");
  if (o.kicker) { const k = FX.el("div", "kk", w); k.textContent = o.kicker; tl.fromTo(k, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: .35, immediateRender: false }, o.t0); gsap.set(k, { opacity: 0 }); }
  const dx = o.side === "right" ? 60 : -60;
  o.items.forEach(([logo, name, t, sub]) => {
    const ch = FX.el("div", "ch", w);
    ch.innerHTML = `<div class="tile"><img src="${logo}"></div><div class="nm" style="font-size:${o.size}px"></div>`;
    const nm = ch.querySelector(".nm"); nm.textContent = name;
    if (sub) { const s = FX.el("small", "", nm); s.textContent = sub; }
    gsap.set(ch, { opacity: 0 });
    tl.fromTo(ch, { opacity: 0, x: dx, scale: .94, filter: "blur(10px)" }, { opacity: 1, x: 0, scale: 1, filter: "blur(0px)", duration: .5, ease: "power3.out", immediateRender: false }, Math.max(o.t0, t - .08));
    tl.fromTo(ch.querySelector(".tile"), { scale: .5, rotate: -12 }, { scale: 1, rotate: 0, duration: .5, ease: "back.out(2)", immediateRender: false }, Math.max(o.t0, t - .02));
  });
  const first = o.items.length ? o.items[0][2] : o.t0, last = o.items.length ? o.items[o.items.length - 1][2] : o.t0;
  tl.fromTo(rail, { scaleY: 0 }, { scaleY: 1, duration: Math.max(.4, last - first + .4), ease: "power2.inOut", immediateRender: false }, first);
  if (o.out > 0) tl.to(w, { opacity: 0, x: dx * .4, filter: "blur(8px)", duration: o.out, ease: "power2.in" }, o.t1 - o.out);
  tl.set(w, { opacity: 0 }, o.t1);
};
