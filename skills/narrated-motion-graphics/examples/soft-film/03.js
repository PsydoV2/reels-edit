        /* ============ C · Just a few lines, written before breakfast. ============ */
        {
          const t0 = W[13] - 0.4, t1 = W[20] - 0.45, to = WE[19] + 0.22, s = scene("c", t0, W[20] + 0.4);
          full(P.deskBg); tl.fromTo(P.deskBg, { opacity: 0 }, { opacity: 1, duration: 1.0, ease: "power2.out" }, t0 - 0.35); drift(P.deskBg, t0 - 0.4, t1 + 0.5, 1.02, 1.08);
          const wash = mk(s, "abs", "inset:0;background:rgba(248,242,231,0.34)"); tl.fromTo(wash, { opacity: 0 }, { opacity: 1, duration: 0.8 }, t0 - 0.2);
          const h = line(s, "c", "top:180px;font-size:66px", [13, 14, 15, 16]);
          const card = mk(s, "glass", "left:390px;top:318px;width:1140px;height:316px"); rise(card, t0 + 0.15, 1.1);
          logo(card, 46, 40, 50); mk(card, "t em", "left:112px;top:38px;font-size:38px", "Notes");
          const tx = mk(card, "t", "left:50px;top:136px;font-size:48px"); const req = "Open on the sky. Slowly. Keep it quiet.";
          typeInto(tx, req, W[14] + 0.1, W[19] - W[14] + 0.2);
          const caret = mk(tx, "", `display:inline-block;width:4px;height:58px;background:${ACC};vertical-align:-11px;margin-left:5px;border-radius:2px`); for (let k = 0; k < 16; k++) tl.set(caret, { opacity: k % 2 ? 0 : 1 }, t0 + 0.6 + k * 0.42);
          const send = mk(card, "abs", `right:40px;bottom:36px;width:68px;height:68px;border-radius:50%;background:${ACC};box-shadow:0 10px 26px rgba(242,106,27,0.35)`, '<svg width="68" height="68" viewBox="0 0 68 68"><path d="M34 47V22M22.500 33.5 34 22l11.500 11.500" fill="none" stroke="#fff" stroke-width="4.500" stroke-linecap="round" stroke-linejoin="round"/></svg>');
          mk(card, "lbl", "left:50px;bottom:52px", "one note");
          const sub = line(s, "c em", "top:700px;font-size:84px", [17, 18, [19, "ac"]], { d: 0.8 });
          tl.fromTo(send, { scale: 1 }, { scale: 0.88, duration: 0.14, yoyo: true, repeat: 1, ease: "sine.inOut", immediateRender: false }, WE[19] - 0.05);
          tl.fromTo([h, card, sub], { y: 0 }, { y: -16, duration: t1 - t0, ease: "none", immediateRender: false }, t0 + 1.2);
          [h, sub, card].forEach((e, k) => blurOut(e, to + k * 0.04, 0.4)); tl.to(wash, { opacity: 0, duration: 0.4 }, to + 0.1);
          tl.to(P.deskBg, { opacity: 0, duration: 0.55, ease: "power2.inOut" }, to + 0.1);
        }
