        /* ===== words 0-8: "This whole video was written by Claude as code." =====
           The film's own code scrolls in an editor; two Claude marks turn behind its corners. */
        {
          const s = scene("hook", 0, W[9] + 0.7), g = grp(s);
          const sA = star(g, 160, 300, 260), sB = star(g, 930, 915, 220);
          const cc = codeCard(g, CX, 610, 820, 620, { file: "compositions/film.html", fs: 22 });
          const band = mk(cc.view, "abs", `left:0;right:0;top:${14 + cc.lh * 9}px;height:${cc.lh}px;background:rgba(255,255,255,.06);border-left:4px solid #d97757`);
          gsap.set(cc.el, { scale: 0.9 }); tl.to(cc.el, { scale: 1, duration: 0.8, ease: "expo.out" }, 0);
          gsap.set([sA, sB], { scale: 0.25 }); tl.to([sA, sB], { scale: 1, duration: 0.8, ease: "back.out(1.6)", stagger: 0.08 }, 0); sfx(0.02, "up", -1); sfx(0.1, "pop", -3);
          spin(sA, 0, W[9] + 0.7, 150); spin(sB, 0, W[9] + 0.7, -130);
          tl.fromTo(cc.body, { y: 0 }, { y: -cc.lh * 16, duration: W[9] + 0.4, ease: "none", immediateRender: false }, 0);
          drift(g, 0, W[9] + 0.6, 1, 1.04);
          say([[0, [1, "b"], [2, "b"], 3, 4], [5, [6, "b"], 7, [8, "box"]]]);
          const o = W[9] - 0.14;
          out(cc.el, o, { y: -40 }); tl.to([sA, sB], { scale: 2.4, opacity: 0, duration: 0.34, ease: "power2.in" }, o);
        }

        /* ===== words 9-15: "No After Effects, no editor, no timeline." =====
           Three editor tiles and a timeline arrive and are crossed out one by one; the narration is the ⊗ list. */
        {
          const t0 = W[9] - 0.14, s = scene("noapps", t0, W[16] + 0.7), g = grp(s);
          const ae = tile(g, 290, 440, 200, img(LG("aftereffects.svg"), 132));
          const pr = tile(g, 540, 440, 200, img(LG("premierepro.svg"), 132));
          const dr = tile(g, 790, 440, 200, img(LG("davinciresolve.svg"), 124));
          pop(ae, W[10] - 0.1); pop(pr, W[13] - 0.14); pop(dr, W[13] + 0.02);
          /* a timeline: three tracks of clips and a playhead */
          const tc = card(g, CX, 790, 780, 250);
          mk(tc, "abs", "left:0;right:0;top:0;height:46px;background:#f4f4f4;border-bottom:1px solid #e6e6e6");
          for (let k = 0; k < 20; k++) mk(tc, "abs", `left:${40 + k * 36}px;top:${k % 5 ? 30 : 20}px;width:2px;height:${k % 5 ? 12 : 22}px;background:#c8c8c8`);
          const clips = [[0, 40, 230, "#8b7cf6"], [0, 290, 200, "#8b7cf6"], [0, 510, 220, "#8b7cf6"], [1, 90, 330, "#4aa8ff"], [1, 450, 250, "#4aa8ff"], [2, 40, 680, "#3ccf8e"]];
          clips.forEach(([r, x, w, c]) => mk(tc, "abs", `left:${x}px;top:${68 + r * 60}px;width:${w}px;height:44px;border-radius:9px;background:${c};opacity:.9`));
          const ph = mk(tc, "abs", "left:120px;top:20px;width:4px;height:230px;background:#ff4d4d");
          tl.fromTo(ph, { x: 0 }, { x: 520, duration: W[16] + 0.4 - W[14], ease: "none", immediateRender: false }, W[14]);
          rise(tc, W[14] - 0.12, { y: 90 });
          /* crossed out */
          const xs = [[ae, 365, 365, W[11] + 0.05], [pr, 615, 365, W[13] + 0.22], [dr, 865, 365, W[13] + 0.34], [tc, 905, 690, W[15] + 0.2]];
          xs.forEach(([el, x, y, t]) => { const b = xBadge(g, x, y, 64); pop(b, t, { from: 0, sfx: "marker", gain: -4 }); tl.to(el, { opacity: 0.45, duration: 0.25, ease: "none" }, t + 0.05); });
          drift(g, t0, W[16] + 0.6, 1, 1.03);
          say([[[9, "", "No"], [10, "b"], [11, "b"]], [[12, "", "No"], [13, "b"]], [[14, "", "No"], [15, "b"]]], { x: 300, bullet: "x" });
          const o = W[16] - 0.14;
          [ae, pr, dr, tc].forEach((e, k) => out(e, o + k * 0.03, { y: -30 }));
          tl.to(g.querySelectorAll("svg"), { opacity: 0, duration: 0.2, ease: "none" }, o);
        }
