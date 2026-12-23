// fx/stat_line.js: a big number that counts up while a line chart draws itself rising under it. Clean, for intros
// on a flat background. Tabular figures so the count doesn't jitter; the line ends on a live dot with one ring.
// o: value 1000000, from 0, prefix "$", suffix "", decimals 0, compact false ("1.2M"), label "", accent [] (label
//    words in serif), at_count (t0 + .1), count_dur 1.4, size 230, color "#F4EDE3", accentColor "#FF6A13",
//    points [.08,.12,.1,.22,.2,.38,.34,.6,.72,1] (0-1 heights), out .22.
// Duration: 2-5 s. Box: full frame (number upper left, chart across the bottom half) or any wide area.
FX.stat_line = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { value: 1000000, from: 0, prefix: "$", suffix: "", decimals: 0, compact: false, label: "", accent: [],
    count_dur: 1.4, size: 230, color: B.cream, accentColor: B.or, points: [.08, .12, .1, .22, .2, .38, .34, .6, .72, 1], out: .22 });
  const aC = o.at_count ?? o.t0 + .1;
  FX.css("stat_line", `
.fx-sl{position:absolute;inset:0}
.fx-sl .num{position:absolute;left:7%;top:12%;font-family:${B.sans};font-weight:900;letter-spacing:-.05em;line-height:.9;font-variant-numeric:tabular-nums;overflow:hidden;padding-bottom:.05em}
.fx-sl .num i{display:inline-block;font-style:normal}
.fx-sl .lab{position:absolute;left:7.3%;font-family:${B.sans};font-weight:700;font-size:52px;letter-spacing:-.02em;overflow:hidden}
.fx-sl .lab i{display:inline-block;font-style:normal}
.fx-sl .lab .s{font-family:${B.serif};font-style:italic;font-weight:400;font-size:1.25em}
.fx-sl svg{position:absolute;left:0;bottom:0;width:100%;height:52%;overflow:visible}`);
  const w = FX.el("div", "fx-sl", root);
  const num = FX.el("div", "num", w, `font-size:${o.size}px;color:${o.color}`), ni = FX.el("i", "", num);
  const fmt = (v) => {
    let s;
    if (o.compact) { const u = [[1e9, "B"], [1e6, "M"], [1e3, "K"]].find(([d]) => Math.abs(v) >= d); s = u ? (v / u[0]).toFixed(v / u[0] < 10 ? 1 : 0).replace(/\.0$/, "") + u[1] : Math.round(v).toString(); }
    else s = v.toLocaleString("en-US", { minimumFractionDigits: o.decimals, maximumFractionDigits: o.decimals });
    return o.prefix + s + o.suffix;
  };
  ni.textContent = fmt(o.value); const finalW = ni.textContent;
  if (o.label) {
    const lab = FX.el("div", "lab", w, `top:calc(12% + ${o.size * .98}px);color:${o.color}`), li = FX.el("i", "", lab);
    li.innerHTML = o.label.split(/\s+/).map((x) => FX.isAccent(x, o.accent) ? `<span class="s" style="color:${o.accentColor}">${x}</span>` : x).join(" ");
    tl.fromTo(li, { yPercent: 110 }, { yPercent: 0, duration: .45, ease: "expo.out" }, aC + .25);
  }
  const W = o.w, H = o.h * .52, pts = o.points.map((p, i) => [W * (.07 + .86 * i / (o.points.length - 1)), H * (.92 - .78 * p)]);
  const d = pts.map((p, i) => (i ? "L" : "M") + p[0].toFixed(1) + " " + p[1].toFixed(1)).join(" ");
  const last = pts[pts.length - 1];
  w.insertAdjacentHTML("beforeend", `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none">
    <defs><linearGradient id="slg${o.t0 | 0}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${o.accentColor}" stop-opacity=".28"/><stop offset="1" stop-color="${o.accentColor}" stop-opacity="0"/></linearGradient></defs>
    <path class="ar" d="${d} L${last[0]} ${H} L${pts[0][0]} ${H} Z" fill="url(#slg${o.t0 | 0})" opacity="0"/>
    <path class="ln" d="${d}" fill="none" stroke="${o.accentColor}" stroke-width="7" stroke-linejoin="round" stroke-linecap="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1"/>
    <circle class="rg" cx="${last[0]}" cy="${last[1]}" r="14" fill="none" stroke="${o.accentColor}" stroke-width="3" opacity="0"/>
    <circle class="dt" cx="${last[0]}" cy="${last[1]}" r="13" fill="${o.accentColor}" opacity="0"/></svg>`);
  const svg = w.querySelector("svg");
  tl.fromTo(ni, { yPercent: 110 }, { yPercent: 0, duration: .45, ease: "expo.out" }, aC - .05);
  FX.driver(tl, aC, aC + o.count_dur, (t) => {
    const k = FX.ease.outExpo(FX.clamp((t - aC) / o.count_dur));
    ni.textContent = k >= 1 ? finalW : fmt(o.from + (o.value - o.from) * k);
  });
  tl.to(svg.querySelector(".ln"), { strokeDashoffset: 0, duration: o.count_dur, ease: "power2.inOut" }, aC);
  tl.to(svg.querySelector(".ar"), { opacity: 1, duration: .5 }, aC + o.count_dur * .5);
  tl.fromTo(svg.querySelector(".dt"), { opacity: 0, scale: 0, transformOrigin: "50% 50%" }, { opacity: 1, scale: 1, duration: .3, ease: "back.out(2)" }, aC + o.count_dur - .05);
  tl.fromTo(svg.querySelector(".rg"), { opacity: .9, scale: 1, transformOrigin: "50% 50%" }, { opacity: 0, scale: 3.2, duration: .8, ease: "power2.out" }, aC + o.count_dur);
  gsap.set(w, { opacity: 0 }); tl.set(w, { opacity: 1 }, Math.max(o.t0, .001));   // never two sets at t=0: seeking drops one
  if (o.out > 0) tl.to(w, { opacity: 0, y: -24, duration: o.out, ease: "power3.in" }, o.t1 - o.out);
  tl.set(w, { opacity: 0 }, o.t1);
};
