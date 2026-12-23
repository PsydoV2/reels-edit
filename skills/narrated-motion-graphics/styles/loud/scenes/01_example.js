        /* ============ EXAMPLE (delete this file): the placeholder script, to show the pieces working ============
           A scene is a block { } that creates its elements once and puts every movement on `tl` at a time taken
           from the words: W[i] = when script word i starts, WE[i] = when it ends, TX[i] = its text.           */
        {
          /* --- words 0-9: a two-line slam, then a window that types --- */
          const t1 = W[10] - 0.2, s = scene("ex1", 0, t1 + 0.1);
          label(0, "01 · EXAMPLE");
          cometTo(0, VW * 0.22, VH * 0.72, 0.34, { from: [-180, VH * 0.88], c: [120, VH * 0.6], ease: EO });
          const h = hero(s, [{ t: "WRITE THE", c: "w", at: W[0] - 0.03 }, { t: "NARRATION", c: "a", at: W[2] - 0.03 }], { maxW: VW * 0.7, maxH: VH * 0.64 });
          cometTo(W[2] - 0.2, VW / 2, VH * 0.66, 0.2, { ease: EI });            /* the comet dives in as the accent word lands */
          splat(W[2] + 0.02, VW / 2, VH * 0.66, 44, 1.4); ring(W[2] + 0.02, VW / 2, VH * 0.56, VW * 0.36, 0.55); flash(W[2]); shake(s, W[2] + 0.02, 14);
          smearOut(h.box, W[4] - 0.16, -1);                                     /* out: a fast sideways smear */
          const wn = win(s, VW / 2 - 580, VH / 2 - 190, 1160, 380, "script.txt"); flyIn(wn, W[4] - 0.12);
          const tx = mk(wn, "abs mono", "left:46px;top:96px;right:46px;font:500 46px 'JetBrains Mono';color:#fff;line-height:70px");
          for (let i = 4; i <= 9; i++) typeInto(tx, (i > 4 ? " " : "") + TX[i], W[i] - 0.03, Math.min(0.22, (W[i + 1] - W[i]) * 0.7));
          cometTo(W[4] - 0.1, VW / 2 + 580, VH / 2 - 190, 0.3);
          tl.to(wn, { scale: 1.5, opacity: 0, filter: "blur(22px)", duration: 0.18, ease: "power2.in" }, t1 - 0.14); glitch(t1 - 0.02, 0.1);
        }
        {
          /* --- words 10-26: index chips, then a card the comet cuts in two --- */
          const t0 = W[10] - 0.2, tc = W[23] - 0.02, s = scene("ex2", t0, null);
          label(t0, "02 · EXAMPLE");
          const h = line(s, 110, 170, 190, [{ t: "EVERY WORD", c: "w", at: W[10] - 0.03 }, { t: " GETS AN INDEX", c: "a", at: W[12] - 0.03 }], { maxW: VW - 220 });
          for (let i = 10; i <= 19; i++) { const p = mk(s, "pill o", `left:${110 + (i - 10) * 172}px;top:420px;width:150px;height:96px;font-size:60px;line-height:88px`, String(i)); pop(p, W[i] - 0.05, 0.3); cometTo(W[i] - 0.12, 185 + (i - 10) * 172, 530, 0.1); }
          const card = sliceable(s, VW / 2 - 520, 600, 1040, 300, 0.9, 0.12, (c) => { const w = win(c, 0, 0, 1040, 300, "the picture"); mk(w, "hero", "left:0;top:96px;width:1040px;font-size:150px", "TIMED TO WORDS"); });
          tl.fromTo(card.wrap, { y: 500, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "power3.out" }, W[20] - 0.1);
          slash(tc, VW / 2 - 620, 960, VW / 2 + 640, 560); card.cut(tc + 0.07); shake(s, tc + 0.07, 16); flash(tc + 0.05, 0.14);
          card.fall(W[26] + 0.5); smearOut(h.box, W[26] + 0.6, -1);
        }
