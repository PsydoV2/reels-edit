// fx/check_list.js: calm-glass rows that land one by one on their spoken words; each row's ring
// fills orange and draws a check as it lands. For short lists said out loud ("the beans, the water and
// the grinder"). Text is the spoken words; one serif accent per row allowed via [lead, accent] pairs.
// o: rows [[lead, accent, t], ...] (lead in Montserrat, accent in orange Instrument Serif italic), size 44, gap 16, out .3.
// Duration: 1.5-5 s. Box: a side column, about 560 wide.
FX.check_list = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { rows: [], size: 44, gap: 16, out: .3 });
  FX.css("check_list", `
.fx-cl{position:absolute;inset:0;display:flex;flex-direction:column;justify-content:center}
.fx-cl .rw{position:relative;box-sizing:border-box;display:flex;align-items:center;gap:20px;padding:18px 26px 18px 18px;border-radius:22px;opacity:0;isolation:isolate;overflow:hidden;
  background:linear-gradient(165deg,rgba(255,255,255,.1),rgba(255,255,255,.03) 45%,rgba(255,255,255,.05)),rgba(14,14,18,.5);
  backdrop-filter:blur(14px) saturate(150%);-webkit-backdrop-filter:blur(14px) saturate(150%);
  box-shadow:0 14px 34px rgba(0,0,0,.32),inset 0 1px 0 rgba(255,255,255,.22)}
.fx-cl .rw::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;pointer-events:none;
  background:linear-gradient(140deg,rgba(255,255,255,.42),rgba(255,255,255,.06) 35%,rgba(255,255,255,0) 60%,rgba(255,255,255,.12));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.fx-cl .ck{flex:none;width:58px;height:58px}
.fx-cl .tx{font-family:${B.sans};font-weight:700;color:#fff;letter-spacing:-.01em;line-height:1.05;white-space:nowrap}
.fx-cl .tx em{font-family:${B.serif};font-style:italic;font-weight:400;color:${B.or2};letter-spacing:0;margin-left:.22em;font-size:1.18em}`);
  const w = FX.el("div", "fx-cl", root, `gap:${o.gap}px`);
  o.rows.forEach(([lead, acc, t], k) => {
    const r = FX.el("div", "rw", w);
    r.innerHTML = `<svg class="ck" viewBox="0 0 58 58"><circle cx="29" cy="29" r="25" fill="none" stroke="rgba(255,255,255,.35)" stroke-width="3"/>` +
      `<circle class="fl" cx="29" cy="29" r="25" fill="${B.or}"/><path class="pk" d="M17 30 L25.5 38 L41 21" fill="none" stroke="#fff" stroke-width="5" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/></svg>` +
      `<div class="tx" style="font-size:${o.size}px"></div>`;
    const tx = r.querySelector(".tx"); tx.textContent = lead; if (acc) { const e = FX.el("em", "", tx); e.textContent = acc; }
    const fl = r.querySelector(".fl"), pk = r.querySelector(".pk");
    gsap.set(r, { opacity: 0 }); gsap.set(fl, { scale: 0, svgOrigin: "29 29" });
    tl.fromTo(r, { opacity: 0, x: -40, filter: "blur(10px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: .45, ease: "power3.out", immediateRender: false }, Math.max(o.t0, t - .1));
    tl.fromTo(fl, { scale: 0 }, { scale: 1, svgOrigin: "29 29", duration: .3, ease: "back.out(2.5)", immediateRender: false }, Math.max(o.t0, t + .12));
    tl.fromTo(pk, { strokeDashoffset: 1 }, { strokeDashoffset: 0, duration: .28, ease: "power2.out", immediateRender: false }, Math.max(o.t0, t + .22));
  });
  if (o.out > 0) tl.to(w, { opacity: 0, filter: "blur(8px)", duration: o.out, ease: "power2.in" }, o.t1 - o.out);
  tl.set(w, { opacity: 0 }, o.t1);
};
