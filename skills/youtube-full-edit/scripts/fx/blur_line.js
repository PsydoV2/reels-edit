// fx/blur_line.js: the house text line (and the reference effect for the contract).
// One sentence in Montserrat where each word rises out of a blur on its spoken time; accent words in orange
// Instrument Serif italic. o.words = [[word, t], ...] (absolute seconds) or o.text + even spacing.
// o: text | words, accent [], size 46, align "center", shade true. The line wraps inside the box; keep it to the
//    5-9 words that are the point (a side column is ~680 px wide).
//    pill false: a calm glass pill behind the line (the chest band over a light hoodie needs it), sized to the text.
//    kicker "": small mono label above the line.
FX.blur_line = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { accent: [], size: 46, align: "center", shade: true, pill: false, kicker: "" });
  FX.css("blur_line", `
.fx-bl{position:absolute;inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center}
.fx-bl .sh{position:absolute;inset:-10% -6%;border-radius:50%;background:radial-gradient(closest-side,rgba(0,0,0,.6),rgba(0,0,0,.3) 55%,rgba(0,0,0,0));filter:blur(18px)}
.fx-bl .ln{position:relative;font-family:${B.sans};font-weight:600;letter-spacing:-.015em;line-height:1.12;white-space:normal;max-width:100%;
  text-shadow:0 2px 18px rgba(0,0,0,.55),0 1px 3px rgba(0,0,0,.45)}
.fx-bl .fxw{opacity:0;will-change:transform,filter}
.fx-bl .ac{font-family:${B.serif};font-style:italic;font-weight:400;color:${B.or2};font-size:1.42em;letter-spacing:0}
.fx-bl .kk{position:relative;font-family:${B.mono};font-weight:500;font-size:20px;letter-spacing:.26em;text-transform:uppercase;color:${B.or2};margin-bottom:12px;text-shadow:0 1px 8px rgba(0,0,0,.6);opacity:0}
.fx-bl.pl .ln{padding:.34em .9em .4em;border-radius:999px;isolation:isolate;text-shadow:0 1px 6px rgba(0,0,0,.35);
  background:linear-gradient(165deg,rgba(255,255,255,.1),rgba(255,255,255,.03) 45%,rgba(255,255,255,.05)),rgba(12,12,16,.58);
  backdrop-filter:blur(16px) saturate(150%);-webkit-backdrop-filter:blur(16px) saturate(150%);
  box-shadow:0 14px 36px rgba(0,0,0,.35),inset 0 1px 0 rgba(255,255,255,.22)}
.fx-bl.pl .ac{font-size:1.32em;line-height:.8}`);
  const wrap = FX.el("div", "fx-bl" + (o.pill ? " pl" : ""), root,
    `align-items:${{ left: "flex-start", right: "flex-end" }[o.align] || "center"}`);   // kicker follows the line's alignment
  if (o.shade && !o.pill) FX.el("div", "sh", wrap);
  if (o.kicker) { const k = FX.el("div", "kk", wrap); k.textContent = o.kicker; tl.fromTo(k, { opacity: 0, y: 8 }, { opacity: 1, y: 0, duration: .35, immediateRender: false }, o.t0); }
  const ln = FX.el("div", "ln", wrap, `font-size:${o.size}px;text-align:${o.align}`);
  const words = o.words || String(o.text).split(/\s+/).map((w, i, a) => [w, o.t0 + i * Math.min(.22, (o.t1 - o.t0 - .8) / a.length)]);
  const sp = FX.split(ln, words.map((w) => w[0]).join(" "));
  sp.words.forEach((el, i) => {
    if (FX.isAccent(words[i][0], o.accent)) el.classList.add("ac");
    tl.fromTo(el, { opacity: 0, y: 24, scale: .97, filter: "blur(12px)" },
      { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: .6, ease: "power3.out" }, Math.max(o.t0, words[i][1] - .12));
  });
  if (o.pill) {                                  // the pill itself lands just before the first word
    gsap.set(ln, { opacity: 0 });
    tl.fromTo(ln, { opacity: 0, scale: .92, y: 18 }, { opacity: 1, scale: 1, y: 0, duration: .45, ease: "back.out(1.6)", immediateRender: false }, o.t0);
  }
  gsap.set(wrap, { opacity: 0 }); tl.set(wrap, { opacity: 1 }, Math.max(o.t0, .001));   // shade/pill hidden outside t0..t1
  tl.to(wrap, { opacity: 0, y: -12, filter: "blur(10px)", duration: .4, ease: "power2.in" }, o.t1 - .4);
};
