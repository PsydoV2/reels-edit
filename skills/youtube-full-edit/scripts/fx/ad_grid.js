// fx/ad_grid.js: a calm-glass panel where a spinning logo tile spits out ad creatives: a grid of
// small portrait ad cards pops in left-to-right, top-to-bottom while a big counter climbs to the total, then the grid
// gives one small pulse. For a line like "50 posters in one afternoon".
// o: logo (project-relative), count 50, cols 10, at_fill (t), fill_dur 1.6, unit "ads" (serif accent after the
//    number), size 96 (counter px), out .3.
// Duration: 2-6 s. Box: a side column, about 560 x 520.
FX.ad_grid = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { logo: "", count: 50, cols: 10, at_fill: null, fill_dur: 1.6, unit: "ads", size: 96, out: .3 });
  const t0 = o.at_fill == null ? o.t0 + .3 : o.at_fill;
  FX.css("ad_grid", `
.fx-ag{position:absolute;inset:0;box-sizing:border-box;padding:26px 28px 30px;border-radius:28px;isolation:isolate;overflow:hidden;opacity:0;
  background:linear-gradient(165deg,rgba(255,255,255,.1),rgba(255,255,255,.03) 45%,rgba(255,255,255,.05)),rgba(14,14,18,.52);
  backdrop-filter:blur(16px) saturate(150%);-webkit-backdrop-filter:blur(16px) saturate(150%);
  box-shadow:0 18px 40px rgba(0,0,0,.34),inset 0 1px 0 rgba(255,255,255,.22);display:flex;flex-direction:column;gap:22px}
.fx-ag::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;pointer-events:none;
  background:linear-gradient(140deg,rgba(255,255,255,.42),rgba(255,255,255,.06) 35%,rgba(255,255,255,0) 60%,rgba(255,255,255,.12));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.fx-ag .hd{display:flex;align-items:center;gap:22px}
.fx-ag .tile{flex:none;width:84px;height:84px;border-radius:22px;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 6px 16px rgba(0,0,0,.3)}
.fx-ag .tile img{width:54px;height:54px;object-fit:contain}
.fx-ag .num{font-family:${B.sans};font-weight:800;color:#fff;line-height:1;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.fx-ag .un{font-family:${B.serif};font-style:italic;color:${B.or2};margin-left:12px;letter-spacing:0;font-weight:400}
.fx-ag .grid{flex:1;display:grid;gap:8px}
.fx-ag .ad{border-radius:6px;position:relative;overflow:hidden;opacity:0;box-shadow:0 2px 6px rgba(0,0,0,.25)}
.fx-ag .ad i{position:absolute;left:14%;right:14%;height:7%;border-radius:2px;background:rgba(255,255,255,.85)}
.fx-ag .ad b{position:absolute;left:14%;width:46%;bottom:9%;height:11%;border-radius:3px;background:${B.or}}`);
  const w = FX.el("div", "fx-ag", root);
  const hd = FX.el("div", "hd", w);
  hd.innerHTML = `<div class="tile">${o.logo ? `<img src="${o.logo}">` : ""}</div><div class="num" style="font-size:${o.size}px"><span class="n">0</span><span class="un" style="font-size:${Math.round(o.size * .72)}px">${o.unit}</span></div>`;
  const tile = hd.querySelector(".tile"), nEl = hd.querySelector(".n");
  const grid = FX.el("div", "grid", w, `grid-template-columns:repeat(${o.cols},1fr)`);
  const rng = FX.rng(50), pal = ["#2A2A33", "#3B2A22", "#1F2B3D", "#2E2E2E", "#40291C"];
  const ads = [];
  for (let k = 0; k < o.count; k++) {
    const a = FX.el("div", "ad", grid);
    const c = pal[Math.floor(rng() * pal.length)], hi = rng() < .3 ? B.or : rng() < .5 ? B.blue : "#6b6b78";
    a.style.background = `linear-gradient(160deg,${hi} 0%,${c} 58%)`;
    a.innerHTML = `<i style="top:${18 + Math.round(rng() * 20)}%"></i><i style="top:${34 + Math.round(rng() * 16)}%;right:${30 + Math.round(rng() * 20)}%"></i><b></b>`;
    ads.push(a);
  }
  gsap.set(w, { opacity: 0 });
  tl.fromTo(w, { opacity: 0, y: 30, scale: .96, filter: "blur(12px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: .5, ease: "power3.out", immediateRender: false }, o.t0);
  tl.fromTo(tile, { scale: .5, rotate: -20 }, { scale: 1, rotate: 0, duration: .55, ease: "back.out(2)", immediateRender: false }, o.t0 + .05);
  // the logo keeps turning gently while it works
  tl.fromTo(tile.querySelector("img") || tile, { rotate: 0 }, { rotate: 360, duration: o.fill_dur + .6, ease: "power1.inOut", immediateRender: false }, t0 - .2);
  ads.forEach((a, k) => {
    const t = t0 + o.fill_dur * Math.pow(k / Math.max(1, o.count - 1), .85);
    tl.fromTo(a, { opacity: 0, scale: .3, y: -10 }, { opacity: 1, scale: 1, y: 0, duration: .28, ease: "back.out(2.2)", immediateRender: false }, t);
  });
  FX.driver(tl, t0, t0 + o.fill_dur + .1, (t) => {
    const k = FX.clamp((t - t0) / o.fill_dur);
    nEl.textContent = String(Math.round(o.count * Math.pow(k, 1 / .85) ));
  });
  tl.fromTo(grid, { scale: 1 }, { scale: 1.035, duration: .18, yoyo: true, repeat: 1, ease: "power2.out", immediateRender: false }, t0 + o.fill_dur + .12);
  if (o.out > 0) tl.to(w, { opacity: 0, y: 14, filter: "blur(8px)", duration: o.out, ease: "power2.in" }, o.t1 - o.out);
  tl.set(w, { opacity: 0 }, o.t1);
};
