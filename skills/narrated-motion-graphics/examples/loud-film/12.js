        /* ============ 12 · Does this retire every editor? Not quite. ============ */
        {
          const t0 = W[126] - 0.2, t1 = W[133] - 0.2, tn = W[131] - 0.03, s = scene(12, t0, t1 + 0.1);
          label(t0, "12 · THE HONEST BIT");
          const q = hero(s, [{ t: "DOES THIS RETIRE", c: "w", at: W[126] - 0.03, stagger: 0.014 }, { t: "EVERY EDITOR?", c: "b", at: W[129] - 0.03, stagger: 0.016 }], { maxW: 1500, maxH: 470, y: 400 });
          const qm = q.lines[1].ls[q.lines[1].ls.length - 1]; tl.to(qm, { y: -50, rotation: 14, duration: 0.18, ease: "power2.out", yoyo: true, repeat: 3 }, W[130] + 0.2);
          /* a dial: it starts in the middle and is honest about where it ends up */
          const sl = mk(s, "abs", "left:0;top:770px;width:1920px;height:120px");
          mk(sl, "hero", "left:300px;top:0;width:140px;font-size:96px;text-align:right", "NO"); mk(sl, "hero", "left:1480px;top:0;font-size:96px;text-align:left", "YES");
          mk(sl, "abs", "left:480px;top:42px;width:960px;height:8px;border-radius:8px;background:rgba(255,255,255,.3)"); for (let k = 0; k <= 10; k++) mk(sl, "abs", `left:${480 + k * 96 - 2}px;top:${k % 5 ? 62 : 58}px;width:4px;height:${k % 5 ? 14 : 26}px;background:rgba(255,255,255,.45)`);
          const knob = mk(sl, "abs", `left:${960 - 37}px;top:9px;width:74px;height:74px;border-radius:50%;background:#fff;box-shadow:0 0 0 9px ${ACC}, 0 0 50px ${ACC}`);
          tl.fromTo(sl, { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, W[127]);
          tl.to(knob, { x: 300, duration: W[130] - W[128], ease: "sine.inOut" }, W[128]); tl.to(knob, { x: -290, duration: 0.42, ease: "back.out(1.6)" }, tn);
          cometTo(t0 + 0.05, 300, 200, 0.3); cometTo(W[127] + 0.1, 960, 816, 0.25); cometTo(W[128], 1260, 816, W[130] - W[128], { ease: (u) => 0.5 - Math.cos(Math.PI * u) / 2 }); cometTo(tn, 670, 816, 0.42, { ease: EO });
          /* "Not quite." lands as the band comes back in */
          tl.to(q.box, { scale: 0.5, y: -235, opacity: 0.6, duration: 0.3, ease: "power3.inOut" }, tn - 0.12);
          const nr = hero(s, [{ t: "NOT QUITE.", c: "a", at: tn, sy: 3.4, stagger: 0.022 }], { maxW: 1500, maxH: 380, y: 520 });
          splat(tn + 0.03, 960, 540, 70, 1.8); ring(tn + 0.03, 960, 540, 900, 0.6); ring(tn + 0.12, 960, 540, 520, 0.5, "#ffffff"); flash(tn + 0.02, 0.24); shake(s, tn + 0.04, 22); lens.push([tn, t1, 960, 520, 540]);
          tl.fromTo(nr.box, { scale: 1 }, { scale: 1.05, duration: t1 - tn - 0.4, ease: "none", immediateRender: false }, tn + 0.35);
          [q.box, nr.box, sl].forEach((e, k) => smearOut(e, t1 - 0.16 + k * 0.015, -1)); cometTo(t1 - 0.2, 330, 790, 0.3);
        }
