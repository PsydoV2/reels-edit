        /* ===== words 145-149: "It does have one limit." ===== a warning tile that wobbles */
        {
          const t0 = W[145] - 0.14, tX = W[150] - 0.14, s = scene("limit", t0, tX + 0.7), g = grp(s);
          const wt2 = tile(g, CX, 650, 370, `<svg width="230" height="205" viewBox="0 0 100 90"><path d="M44 8Q50 -1 56 8L96 76Q100 84 91 84H9Q0 84 4 76Z" fill="#f26a1b"/><rect x="45.5" y="28" width="9" height="30" rx="4.5" fill="#fff"/><circle cx="50" cy="69" r="5.2" fill="#fff"/></svg>`);
          pop(wt2, W[145] - 0.06, { from: 0.3 });
          tl.to(wt2, { keyframes: [{ rotation: 9, duration: 0.07 }, { rotation: -8, duration: 0.09 }, { rotation: 5, duration: 0.08 }, { rotation: 0, duration: 0.1 }], ease: "power1.inOut" }, W[148] - 0.04); sfx(W[148] - 0.04, "swish-2", -6);
          say([[145, 146, 147], [[148, "B"], [149, "B"]]]);
          drift(g, t0, tX, 1, 1.04);
          out(wt2, tX);
        }

        /* ===== words 150-162: "Claude can't watch what it made, so you still judge the final cut." =====
           The mascot in a blindfold; then a phone playing this film, and a check on it. */
        {
          const t0 = W[150] - 0.14, tX = W[163] - 0.24, s = scene("judge", t0, tX + 0.7), g = grp(s);
          const ph = phone(g, 700, 720, 360, 740);
          vid(ph.screen, "selfC", 0, 0, 360 - 2 * 360 * 0.032, 740 - 2 * 360 * 0.032, 0, { at: W[156] - 0.14, from: 33.2 });   /* the phone plays the film's turn */
          rise(ph.el, W[156] - 0.12, { y: 1000, d: 0.8 });
          const cl = clawd(g, CX, 620, 400, { eyes: "band" });
          pop(cl, W[150] - 0.08, { from: 0.2 });
          tl.to(cl, { x: 290 - CX, y: 360 - 620, scale: 0.6, duration: 0.6, ease: "power3.inOut" }, W[156] - 0.14);
          const q = bx(g, 490, 290, 130, 160, `${flexc};font-weight:800;font-size:140px;color:#2b2b2b;text-shadow:6px 10px 14px rgba(0,0,0,.18)`, "?");
          gsap.set(q, { rotation: 14 }); pop(q, W[152] - 0.05, { from: 0 });
          const ok = check(g, 872, 380, 112); pop(ok, W[161] - 0.08, { from: 0, sfx: "ding", gain: -3 });
          const you = chip(g, 700, 1150, "you", "font-weight:700;font-size:32px;background:#2b2b2b;color:#fff;padding:10px 24px");
          pop(you, W[157] - 0.06, { from: 0.3 });
          say([[[150, "b"], [151, "b"], [152, "b"]], [153, 154, [155, "b"]]]);
          say([[156, [157, "b"], 158], [[159, "b"], 160, [161, "b"], [162, "b"]]]);
          drift(g, t0, tX, 1, 1.025);
          [cl, q, ph.el, ok, you].forEach((e, k) => out(e, tX + k * 0.025));
        }

        /* ===== words 163-169: "But the hours of keyframing are gone." =====
           A keyframe timeline fills with diamonds; on "gone" they all fall out of it. */
        {
          const t0 = W[163] - 0.14, tX = W[170] - 0.14, s = scene("keys", t0, tX + 0.8), g = grp(s);
          const CL = 90, CT = 380, CWd = 900, CHt = 560;
          const ac = card(g, CX, CT + CHt / 2, CWd, CHt, "background:#23232b;border-radius:20px");
          mk(ac, "abs", "left:0;right:0;top:0;height:56px;background:#2d2d37;border-bottom:1px solid #3a3a46", `<div style="position:absolute;left:150px;top:13px;font:600 24px Inter;color:#b9b9c6">Comp 1</div><div style="position:absolute;right:28px;top:15px;font:500 22px 'JetBrains Mono',monospace;color:#7d7d8c">0;00;12;04</div>`);
          mk(ac, "abs", "left:270px;top:56px;bottom:0;width:1px;background:#3a3a46");
          const names = ["Title", "Card", "Icon", "Shadow", "Line 1", "Line 2", "Camera"];
          names.forEach((n, r) => mk(ac, "abs", `left:0;right:0;top:${76 + r * 66}px;height:58px;background:${r % 2 ? "#26262e" : "#2a2a33"}`, `<div style="position:absolute;left:30px;top:15px;font:500 25px Inter;color:#c9c9d4">${n}</div>`));
          rise(ac, W[163] - 0.12, { y: 140 });
          const aeT = tile(g, CL + 20, CT - 10, 130, img(LG("aftereffects.svg"), 88)); pop(aeT, W[163] + 0.05);
          const dia = [];
          names.forEach((n, r) => { const cnt = 5 + Math.floor(hash(r * 7 + 1) * 5);
            for (let k = 0; k < cnt; k++) { const x = CL + 300 + (k + 0.3 + hash(r * 31 + k) * 0.5) * (560 / cnt), y = CT + 76 + r * 66 + 29;
              const d = bx(g, x, y, 22, 22, `background:${hash(r * 13 + k * 3) > 0.78 ? "#6aa6ff" : "#b9bcc8"};border-radius:3px`);
              gsap.set(d, { rotation: 45, opacity: 0, scale: 0 }); tl.to(d, { opacity: 1, scale: 1, duration: 0.22, ease: "back.out(2)" }, W[164] - 0.1 + r * 0.22 + k * 0.025);
              dia.push(d); } });
          names.forEach((n, r) => sfx(W[164] - 0.1 + r * 0.22, "tick", -2));
          const tg = W[169] - 0.08; sfx(tg, "whoosh-2", 1);
          dia.forEach((d, k) => { const h = hash(k * 17 + 5); tl.to(d, { y: "+=" + (760 + h * 420), rotation: 45 + (h - 0.5) * 520, duration: 0.5 + h * 0.15, ease: "power2.in" }, tg + h * 0.12); tl.to(d, { opacity: 0, duration: 0.18, ease: "none" }, tg + h * 0.12 + 0.36); });
          say([[163, 164, [165, "b"], 166], [[167, "B"], 168, [169, "b"]]]);
          out(ac, tg + 0.28); out(aeT, tg + 0.28);
        }
