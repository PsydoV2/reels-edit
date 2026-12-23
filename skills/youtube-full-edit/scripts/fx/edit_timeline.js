// fx/edit_timeline.js: a small video-editor timeline in calm glass, building itself beside the speaker (a side figure for
// a line such as "this video was edited by an agent").
// Header with window dots and a title; a time ruler; three tracks (graphics, camera, voice) whose clips snap in one
// by one; the voice track grows a waveform; an orange playhead sweeps; then a badge "Edited by <logo> Claude Code"
// lands in the footer on its word. Size it to a side column: about 640x400.
// o: title "Untitled edit", tracks [["Graphics", n], ["Camera", n], ["Voice", 0]] (n clips; 0 = waveform),
//    at_clips (t0 + .15; clips stagger from here), stagger .12, at_play (t0 + .8), play_dur (t1 - at_play - .2),
//    clip_times [] (explicit time for each clip, in track order; overrides at_clips/stagger: use it to land clips on
//    the light pulses from claude_link), at_badge (null = none: no footer at all), badge "Edited by", brand
//    "Claude Code", logo "" (project-relative svg/png), meta "" (small header tag; leave empty, tiny labels read
//    as filler), dark true, out .3.
// Duration: 2.5-8 s.
FX.edit_timeline = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { title: "Untitled edit", tracks: [["Graphics", 3], ["Camera", 4], ["Voice", 0]], stagger: .12,
    clip_times: null, at_badge: null, badge: "Edited by", brand: "Claude Code", logo: "", meta: "", dark: true, out: .3 });
  const FT = o.at_badge != null ? 58 : 0;
  const aC = o.at_clips ?? o.t0 + .15, aP = o.at_play ?? o.t0 + .8, pd = o.play_dur ?? Math.max(.8, o.t1 - aP - .2);
  FX.css("edit_timeline", `
.fx-et{position:absolute;inset:0;border-radius:22px;isolation:isolate;overflow:hidden;opacity:0;
  background:linear-gradient(165deg,rgba(255,255,255,.09),rgba(255,255,255,.025) 45%,rgba(255,255,255,.045)),rgba(14,14,18,var(--tint,.55));
  backdrop-filter:blur(16px) saturate(150%);-webkit-backdrop-filter:blur(16px) saturate(150%);
  box-shadow:0 22px 50px rgba(0,0,0,.38),0 2px 6px rgba(0,0,0,.2),inset 0 1px 0 rgba(255,255,255,.22)}
.fx-et::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;pointer-events:none;
  background:linear-gradient(140deg,rgba(255,255,255,.42),rgba(255,255,255,.06) 35%,rgba(255,255,255,0) 60%,rgba(255,255,255,.12));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.fx-et .hd{height:44px;display:flex;align-items:center;gap:8px;padding:0 18px;border-bottom:1px solid rgba(255,255,255,.08)}
.fx-et .hd i{width:10px;height:10px;border-radius:50%;background:rgba(255,255,255,.22)}
.fx-et .hd span{margin-left:10px;font-family:${B.sans};font-weight:600;font-size:15px;color:rgba(255,255,255,.75)}
.fx-et .hd b{margin-left:auto;font-family:${B.mono};font-weight:500;font-size:13px;letter-spacing:.14em;color:${B.or2}}
.fx-et .ru{position:relative;height:26px;margin:0 18px 0 112px;border-bottom:1px solid rgba(255,255,255,.08)}
.fx-et .ru s{position:absolute;bottom:0;width:1px;background:rgba(255,255,255,.25)}
.fx-et .ru em{position:absolute;top:4px;font-style:normal;font-family:${B.mono};font-size:11px;color:rgba(255,255,255,.45);transform:translateX(-50%)}
.fx-et .tr{position:relative;height:var(--th);display:flex;align-items:center;border-bottom:1px solid rgba(255,255,255,.05)}
.fx-et .tr label{width:112px;padding-left:18px;font-family:${B.sans};font-weight:600;font-size:13px;color:rgba(255,255,255,.6)}
.fx-et .lane{position:relative;flex:1;height:70%;margin-right:18px}
.fx-et .cl{position:absolute;top:0;bottom:0;border-radius:7px;opacity:0}
.fx-et .cl.v{background:linear-gradient(180deg,rgba(76,141,255,.75),rgba(76,141,255,.45));box-shadow:inset 0 0 0 1px rgba(255,255,255,.18)}
.fx-et .cl.g{background:linear-gradient(180deg,rgba(255,138,61,.85),rgba(255,106,19,.6));box-shadow:inset 0 0 0 1px rgba(255,255,255,.2)}
.fx-et .wv{position:absolute;inset:0;display:flex;align-items:center;gap:2px}
.fx-et .wv i{flex:1;border-radius:2px;background:rgba(91,208,138,.85);transform:scaleY(0)}
.fx-et .ph{position:absolute;top:44px;bottom:var(--ft);width:2px;background:${B.or};box-shadow:0 0 12px rgba(255,106,19,.8);opacity:0}
.fx-et .ph::before{content:"";position:absolute;top:0;left:-6px;border:7px solid transparent;border-top:9px solid ${B.or}}
.fx-et .ft{position:absolute;left:0;right:0;bottom:0;height:58px;display:flex;align-items:center;justify-content:center;gap:10px;
  border-top:1px solid rgba(255,255,255,.08);font-family:${B.sans};font-weight:600;font-size:20px;color:rgba(255,255,255,.85)}
.fx-et .ft .bd{display:flex;align-items:center;gap:10px;opacity:0}
.fx-et .ft img{width:28px;height:28px}
.fx-et .ft strong{font-weight:800;color:#fff}`);
  const w = FX.el("div", "fx-et", root, (o.dark ? "" : "--tint:.35;") + `--ft:${FT}px`);
  w.innerHTML = `<div class="hd"><i></i><i></i><i></i><span></span><b></b></div><div class="ru"></div>`;
  w.querySelector(".hd b").textContent = o.meta;
  w.querySelector(".hd span").textContent = o.title;
  const ru = w.querySelector(".ru");
  for (let k = 0; k <= 10; k++) {
    const s = FX.el("s", "", ru, `left:${k * 10}%;height:${k % 5 ? 6 : 12}px`);
    if (k % 5 === 0) {             // edge labels align inward so they never spill past the card
      const e = FX.el("em", "", ru, `left:${k * 10}%;transform:translateX(${k === 0 ? 0 : k === 10 ? -100 : -50}%)`);
      e.textContent = `00:${String(k * 2).padStart(2, "0")}`;
    }
  }
  const th = (o.h - 44 - 26 - FT) / o.tracks.length;
  const rng = FX.rng(7);
  const clips = [], bars = [];
  o.tracks.forEach(([name, n], ti) => {
    const tr = FX.el("div", "tr", w, `--th:${th}px`);
    FX.el("label", "", tr).textContent = name;
    const lane = FX.el("div", "lane", tr);
    if (!n) {
      const wv = FX.el("div", "wv", lane);
      for (let b = 0; b < 46; b++) bars.push(FX.el("i", "", wv, `height:${30 + 70 * Math.abs(Math.sin(b * .7) * .6 + (rng() - .5) * .8)}%`));
    } else {
      let x = 0;
      for (let c = 0; c < n; c++) {
        const wd = (100 - n * 1.2) / n * (.7 + rng() * .5), left = Math.min(x, 99 - wd);
        clips.push(FX.el("div", `cl ${ti === 0 ? "g" : "v"}`, lane, `left:${left}%;width:${Math.min(wd, 100 - left)}%`));
        x = left + wd + 1.2;
      }
    }
  });
  const ph = FX.el("div", "ph", w, "left:112px");
  const ft = FX.el("div", "ft", w, FT ? "" : "display:none"); const bd = FX.el("div", "bd", ft);
  bd.innerHTML = `<span></span>${o.logo ? `<img src="${o.logo}">` : ""}<strong></strong>`;
  bd.querySelector("span").textContent = o.badge; bd.querySelector("strong").textContent = o.brand;

  tl.fromTo(w, { opacity: 0, y: 26, scale: .97, filter: "blur(10px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: .55, ease: "power3.out", immediateRender: false }, o.t0);
  gsap.set(w, { opacity: 0 });
  clips.forEach((c, k) => {
    const t = o.clip_times && o.clip_times[k] != null ? o.clip_times[k] : aC + k * o.stagger;
    tl.fromTo(c, { opacity: 0, x: 40, scaleX: .6, transformOrigin: "0 50%" }, { opacity: 1, x: 0, scaleX: 1, duration: .35, ease: "back.out(1.6)" }, t);
    tl.fromTo(c, { boxShadow: "0 0 0 2px rgba(255,180,120,.95), 0 0 26px rgba(255,122,26,.9)" },   // a flash where the light lands
      { boxShadow: "0 0 0 0px rgba(255,180,120,0), 0 0 0px rgba(255,122,26,0)", duration: .5, ease: "power2.out", immediateRender: false }, t);
  });
  bars.forEach((b, k) => tl.fromTo(b, { scaleY: 0 }, { scaleY: 1, duration: .25, ease: "power2.out" }, aC + .2 + k * .012));
  const laneL = 112, laneR = o.w - 18;
  tl.fromTo(ph, { opacity: 0, left: laneL }, { opacity: 1, duration: .2 }, aP);
  tl.to(ph, { left: laneR, duration: pd, ease: "none" }, aP);
  if (o.at_badge != null) tl.fromTo(bd, { opacity: 0, y: 14, scale: .92 }, { opacity: 1, y: 0, scale: 1, duration: .45, ease: "back.out(1.8)" }, o.at_badge);
  if (o.out > 0) tl.to(w, { opacity: 0, y: -14, filter: "blur(8px)", duration: o.out, ease: "power2.in" }, o.t1 - o.out);
  tl.set(w, { opacity: 0 }, o.t1);
};
