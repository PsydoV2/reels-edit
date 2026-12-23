// fx/comment_card.js: a viewer comment on screen while the speaker reads and answers it (comment-response videos).
// Built in the same calm glass as the figures. A YouTube-style comment (round avatar with an initial,
// @handle, age, text, likes) slides up in the caller's box; o.read highlights the words read aloud.
// o: handle "@viewer", age "2 days ago", text, likes "1.2K", avatar colour (default blue), initial (default from
//    the handle), size 30 (comment text px), read [[word, t], ...] optional (words light up orange as they are said),
//    index "03 / 15" optional counter label, dark true (glass tint for bright backgrounds).
// Duration: 3-20 s. Fits a box about 760x260 (side column) or 1100x300 (lower third).
FX.comment_card = function (tl, root, o) {
  const B = FX.brand;
  o = FX.opt(o, { handle: "@viewer", age: "", text: "", likes: "", avatar: B.blue, size: 30, read: null, index: "", dark: true });
  FX.css("comment_card", `
.fx-cc{position:absolute;left:0;bottom:0;width:100%;display:flex;gap:22px;padding:26px 30px 24px;border-radius:26px;opacity:0;isolation:isolate;overflow:hidden;
  background:linear-gradient(165deg,rgba(255,255,255,.09),rgba(255,255,255,.025) 45%,rgba(255,255,255,.045)),rgba(16,16,20,var(--tint,.45));
  backdrop-filter:blur(14px) saturate(150%);-webkit-backdrop-filter:blur(14px) saturate(150%);
  box-shadow:0 16px 40px rgba(0,0,0,.28),0 2px 6px rgba(0,0,0,.18),inset 0 1px 0 rgba(255,255,255,.22)}
.fx-cc::before{content:"";position:absolute;inset:0;border-radius:inherit;padding:1px;pointer-events:none;
  background:linear-gradient(140deg,rgba(255,255,255,.42),rgba(255,255,255,.06) 35%,rgba(255,255,255,0) 60%,rgba(255,255,255,.12));
  -webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude}
.fx-cc .av{flex:none;width:64px;height:64px;border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-family:${B.sans};font-weight:700;font-size:28px;color:#fff}
.fx-cc .bd{flex:1;min-width:0}
.fx-cc .hd{font-family:${B.sans};font-weight:600;font-size:21px;color:rgba(255,255,255,.92);display:flex;gap:12px;align-items:baseline}
.fx-cc .hd i{font-style:normal;font-weight:500;font-size:18px;color:rgba(255,255,255,.55)}
.fx-cc .hd b{margin-left:auto;font-family:${B.mono};font-weight:500;font-size:16px;letter-spacing:.12em;color:#FFB07A}
.fx-cc .tx{margin-top:10px;font-family:${B.sans};font-weight:500;line-height:1.36;color:rgba(255,255,255,.9)}
.fx-cc .tx .fxw{transition:none}
.fx-cc .ft{margin-top:14px;display:flex;gap:22px;align-items:center;font-family:${B.sans};font-weight:600;font-size:18px;color:rgba(255,255,255,.7)}
.fx-cc .ft svg{width:22px;height:22px;margin-right:8px;vertical-align:-5px}`);
  const card = FX.el("div", "fx-cc", root, o.dark ? "" : "--tint:.3");
  const av = FX.el("div", "av", card, `background:${o.avatar}`);
  av.textContent = (o.initial || o.handle.replace(/^@/, "")[0] || "?").toUpperCase();
  const bd = FX.el("div", "bd", card);
  const hd = FX.el("div", "hd", bd);
  hd.innerHTML = `<span></span><i></i><b></b>`;
  hd.children[0].textContent = o.handle; hd.children[1].textContent = o.age; hd.children[2].textContent = o.index;
  const tx = FX.el("div", "tx", bd, `font-size:${o.size}px`);
  const sp = FX.split(tx, o.text);
  const ft = FX.el("div", "ft", bd);
  const thumb = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M7 11v9H4v-9h3zm0 0l4-8a2 2 0 012 2v4h5.5a2 2 0 012 2.3l-1.2 7A2 2 0 0117.3 20H7"/></svg>';
  ft.innerHTML = `<span>${thumb}</span><span>Reply</span>`;
  ft.children[0].insertAdjacentText("beforeend", o.likes);

  tl.fromTo(card, { opacity: 0, y: 34, scale: .97, filter: "blur(12px)" }, { opacity: 1, y: 0, scale: 1, filter: "blur(0px)", duration: .6, ease: "power3.out" }, o.t0);
  tl.fromTo(av, { scale: .6 }, { scale: 1, duration: .5, ease: "back.out(1.7)" }, o.t0 + .1);
  if (o.read) {                                   // words light up as they are read; dim the rest a touch first
    tl.set(sp.words, { color: "rgba(255,255,255,.62)" }, o.t0);
    const n = Math.min(sp.words.length, o.read.length);
    for (let i = 0; i < n; i++) tl.to(sp.words[i], { color: B.or2, duration: .12 }, o.read[i][1]), tl.to(sp.words[i], { color: "rgba(255,255,255,.95)", duration: .5 }, o.read[i][1] + .35);
  }
  tl.to(card, { opacity: 0, y: -12, filter: "blur(10px)", duration: .4, ease: "power2.in" }, o.t1 - .4);
};
