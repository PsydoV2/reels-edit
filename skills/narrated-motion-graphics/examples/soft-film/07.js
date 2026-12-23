        /* ============ I · It won't make a bad idea good. ============ */
        {
          const t0 = W[72] - 0.5, t1 = W[79] - 0.5, s = scene("i", t0, W[79] + 0.3);
          const l = line(s, "c", "top:470px;font-size:76px", [72, 73, 74, 75, 76, 77, [78, "em ac"]], { maxW: 1640 }); const w = l.words[6]; w.style.position = "relative";
          const u = mk(w, "abs", `left:2px;right:14px;bottom:-6px;height:5px;border-radius:5px;background:${ACC};transform-origin:0 50%`); tl.fromTo(u, { scaleX: 0 }, { scaleX: 1, duration: 0.4, ease: "power2.inOut" }, W[78] + 0.15);
          tl.fromTo(l, { scale: 1 }, { scale: 1.035, duration: t1 - t0, ease: "none", transformOrigin: "960px 500px", immediateRender: false }, t0);
          blurOut(l, WE[78] + 0.22, 0.36);
        }
        /* ============ J · But it turns one page into something people will watch. ============ */
        /* ============ K · Write YOURS, and watch it start to move. ============ */
        {
          const t0 = W[79] - 0.5, tg = W[84] - 0.25, tk = WE[88] + 0.12, s = scene("jk", t0, null), SJ = P.skyJ;
          const a = line(s, "c", "top:140px;font-size:66px", [79, 80, 81, [82, "em"], [83, "em"]]);
          /* the page is a small point of sky; it opens into a frame you can watch */
          put(SJ, 925, 505, 70, 70, 35); gsap.set(SJ, { boxShadow: "0 0 0 10px rgba(255,255,255,0.7), 0 20px 60px rgba(74,58,40,0.25)" });
          tl.fromTo(SJ, { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.9, ease: "back.out(1.6)" }, W[82] - 0.2);
          tl.to(SJ, { left: 400, top: 250, width: 1120, height: 630, borderRadius: 34, boxShadow: SHADOW, duration: 1.25, ease: "power3.inOut" }, tg);
          const b = line(s, "c", "top:916px;font-size:66px", [84, 85, 86, 87, [88, "em ac"]]);
          const bar = mk(s, "abs", "left:452px;top:836px;width:1016px;height:4px;border-radius:4px;background:rgba(255,255,255,0.45)"), fill = mk(bar, "abs", "left:0;top:0;width:100%;height:100%;border-radius:4px;background:#fff;transform-origin:0 50%");
          const play = mk(s, "abs", "left:452px;top:776px;width:44px;height:44px", '<svg width="44" height="44" viewBox="0 0 44 44"><path d="M14 9l20 13-20 13z" fill="#fff"/></svg>');
          [bar, play].forEach((e) => blurIn(e, tg + 1.0, 0.5, { y: 8, blur: 6 })); tl.fromTo(fill, { scaleX: 0 }, { scaleX: 0.42, duration: Math.max(0.3, tk - tg - 1.0), ease: "none" }, tg + 1.0);
          /* K: the ask */
          [a, b, bar, play].forEach((e, k) => blurOut(e, tk + k * 0.02, 0.38));
          tl.to(SJ, { left: 640, top: 96, width: 640, height: 360, borderRadius: 28, duration: 1.0, ease: "power3.inOut" }, tk + 0.05);
          const cm = line(s, "", "left:300px;top:556px;font-size:80px", [89]);
          const fld = mk(s, "glass", "left:800px;top:530px;width:820px;height:136px;border-radius:68px"); rise(fld, W[89] + 0.15, 0.9, { y: 30 });
          const ft = mk(fld, "t em", "left:56px;top:24px;font-size:76px"); typeInto(ft, "YOURS", W[90] - 0.05, 0.55);
          const fc = mk(ft, "", `display:inline-block;width:5px;height:76px;background:${ACC};vertical-align:-12px;margin-left:8px;border-radius:3px`); for (let k = 0; k < 14; k++) tl.set(fc, { opacity: k % 2 ? 0 : 1 }, W[90] + 0.6 + k * 0.42);
          mk(fld, "abs", `right:20px;top:20px;width:96px;height:96px;border-radius:50%;background:${ACC};box-shadow:0 12px 30px rgba(242,106,27,0.35)`, '<svg width="96" height="96" viewBox="0 0 96 96"><path d="M48 66V32M32 47l16-16 16 16" fill="none" stroke="#fff" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>');
          line(s, "c", "top:728px;font-size:58px;font-weight:500", [91, 92, 93, 94, 95, 96], { d: 0.75 });
          const hn = mk(s, "lbl", "left:0;top:872px;width:1920px;text-align:center;font-size:24px;letter-spacing:.3em", HANDLE || "@yourhandle"); blurIn(hn, WE[96] + 0.4, 0.8, { y: 8, blur: 6 });
          const lg = logo(s, 936, 930, 48); blurIn(lg, WE[96] + 0.7, 0.8, { y: 8, blur: 6 });
          drift(SJ, tk + 1.4, DUR, 1, 1.03);
        }
