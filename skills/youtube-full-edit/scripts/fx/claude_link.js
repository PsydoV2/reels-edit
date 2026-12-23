// fx/claude_link.js: a spinning logo (Claude by default) that sends pulses of light along an arc to a target, e.g. the
// edit_timeline on the speaker's other side: each pulse lands as an edit (pass the same arrival times to the timeline's
// clip_times). Put it on the behind layer of a cutout scene and the light passes behind the speaker's head.
// o: logo (project-relative), at [x, y] logo centre (px, composition), size 150, to [x, y] where the light lands,
//    lift 260 (how high the arc rises above the straight line), sends [t, ...] departure times, travel .5,
//    spin 70 (deg per second, plus a kick on every send), color "#FF8A3D", out .25.
// Duration: 1.5-6 s. Box: full frame (the default).
FX.claude_link = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { logo: "", at: [330, 400], size: 150, to: [1300, 420], lift: 260, sends: [], travel: .5, spin: 70,
    color: B.or2, out: .25 });
  FX.css("claude_link", `
.fx-cl{position:absolute;inset:0}
.fx-cl svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.fx-cl .lg{position:absolute;transform:translate(-50%,-50%)}
.fx-cl .halo{position:absolute;left:50%;top:50%;width:260%;height:260%;transform:translate(-50%,-50%);border-radius:50%;
  background:radial-gradient(closest-side,rgba(255,122,26,.55),rgba(255,122,26,.18) 55%,rgba(255,122,26,0))}
.fx-cl .disc{position:absolute;inset:0;border-radius:50%;
  background:radial-gradient(circle at 35% 30%,rgba(255,255,255,.16),rgba(255,255,255,.03) 60%),rgba(14,14,18,.55);
  backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:0 18px 40px rgba(0,0,0,.4),inset 0 1px 0 rgba(255,255,255,.25)}
.fx-cl .lg img{position:absolute;left:18%;top:18%;width:64%;height:64%;filter:drop-shadow(0 0 14px rgba(255,140,60,.7))}`);
  const w = FX.el("div", "fx-cl", root);
  const [ax, ay] = o.at, [bx, by] = o.to, cx = (ax + bx) / 2, cy = Math.min(ay, by) - o.lift;
  const d = `M${ax} ${ay} Q${cx} ${cy} ${bx} ${by}`;
  w.insertAdjacentHTML("beforeend", `<svg viewBox="0 0 ${o.w} ${o.h}">
    <defs><linearGradient id="clg" x1="0" x2="1"><stop offset="0" stop-color="${o.color}" stop-opacity=".7"/><stop offset="1" stop-color="${o.color}" stop-opacity=".35"/></linearGradient>
    <filter id="clb" x="-100%" y="-100%" width="300%" height="300%"><feGaussianBlur stdDeviation="9"/></filter></defs>
    <path class="rail" d="${d}" fill="none" stroke="url(#clg)" stroke-width="3" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
    <path class="flow" d="${d}" fill="none" stroke="${o.color}" stroke-opacity=".55" stroke-width="2" stroke-dasharray="6 22" opacity="0"/>
    <g class="pk"></g></svg>`);
  const svg = w.querySelector("svg"), rail = svg.querySelector(".rail"), flow = svg.querySelector(".flow"), g = svg.querySelector(".pk");
  const lg = FX.el("div", "lg", w, `left:${ax}px;top:${ay}px;width:${o.size}px;height:${o.size}px`);
  lg.innerHTML = `<div class="halo"></div><div class="disc"></div><img src="${o.logo}">`;
  const img = lg.querySelector("img"), halo = lg.querySelector(".halo");
  // packets: a bright head and a short trail of fading dots
  const pk = o.sends.map(() => {
    const grp = document.createElementNS("http://www.w3.org/2000/svg", "g");
    for (let k = 0; k < 5; k++) {
      const c = document.createElementNS("http://www.w3.org/2000/svg", "circle");
      c.setAttribute("r", k ? 11 - k * 1.6 : 18); c.setAttribute("fill", k ? o.color : "#FFD2A8");
      c.setAttribute("opacity", "0"); if (!k) c.setAttribute("filter", "url(#clb)");
      grp.appendChild(c);
      if (!k) { const core = c.cloneNode(); core.removeAttribute("filter"); core.setAttribute("r", 7); core.setAttribute("fill", "#FFF4E8"); grp.appendChild(core); }
    }
    g.appendChild(grp); return grp;
  });
  const len = rail.getTotalLength();
  gsap.set(w, { opacity: 0 }); tl.set(w, { opacity: 1 }, Math.max(o.t0, .001));
  tl.fromTo(lg, { scale: 0, rotate: -90 }, { scale: 1, rotate: 0, duration: .6, ease: "back.out(1.7)", immediateRender: false }, o.t0);
  tl.fromTo(halo, { opacity: 0, scale: .6 }, { opacity: 1, scale: 1, duration: .8, ease: "power2.out", immediateRender: false }, o.t0 + .1);
  tl.to(rail, { strokeDashoffset: 0, duration: .55, ease: "power2.inOut" }, o.t0 + .25);
  tl.to(flow, { opacity: 1, duration: .3 }, o.t0 + .6);
  const sends = o.sends.slice().sort((a, b) => a - b);
  sends.forEach((s) => tl.fromTo(lg, { scale: 1.14 }, { scale: 1, duration: .35, ease: "power2.out", immediateRender: false }, s));
  FX.driver(tl, o.t0, o.t1, (t) => {
    // spin: steady plus a quick kick on every send
    let rot = (t - o.t0) * o.spin;
    sends.forEach((s) => { rot += 50 * FX.ease.outCubic(FX.clamp((t - s) / .35)); });
    img.style.transform = `rotate(${rot}deg)`;
    flow.setAttribute("stroke-dashoffset", String(-(t - o.t0) * 90));
    pk.forEach((grp, i) => {
      const s = sends[i];
      [...grp.children].forEach((c, k) => {
        const lag = (k > 1 ? k - 1 : 0) * .05, p = (t - s - lag) / o.travel;
        if (p < 0 || p > 1.05) { c.setAttribute("opacity", "0"); return; }
        const pt = rail.getPointAtLength(len * FX.ease.inOutCubic(FX.clamp(p)));
        c.setAttribute("cx", pt.x); c.setAttribute("cy", pt.y);
        c.setAttribute("opacity", String((k > 1 ? .6 - k * .1 : 1) * (p > 1 ? 1 - (p - 1) * 20 : 1)));
      });
    });
  });
  if (o.out > 0) tl.to(w, { opacity: 0, duration: o.out, ease: "power2.in" }, o.t1 - o.out);
  tl.set(w, { opacity: 0 }, o.t1);
};
