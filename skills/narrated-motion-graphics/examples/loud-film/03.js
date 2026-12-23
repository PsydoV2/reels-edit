        /* ============ 3 · It was built from words. ============ */
        {
          const t0 = W[17] - 0.2, t1 = W[22] - 0.2, th = W[21] - 0.05, s = scene(3, t0, t1 + 0.1);
          label(t0, "03 · WHAT IT IS");
          const lab = mk(s, "abs", "left:0;top:206px;width:1920px;text-align:center;font:700 40px Inter;letter-spacing:.46em;color:#fff;white-space:nowrap");
          [17, 18, 19, 20].forEach((i) => { const sp = document.createElement("span"); sp.textContent = TX[i].toUpperCase() + " "; lab.appendChild(sp); tl.fromTo(sp, { opacity: 0, y: 16 }, { opacity: 1, y: 0, duration: 0.14, ease: "power3.out" }, W[i] - 0.03); });
          const lg = logo(s, 960 - 48, 86, 96); tl.fromTo(lg, { scale: 0, rotation: -220 }, { scale: 1, rotation: 0, duration: 0.5, ease: "back.out(2)" }, W[19]);
          tl.to(lg, { rotation: 360, duration: t1 - th, ease: "none" }, th);
          /* the comet dives in and the name lands on the music's first hit */
          cometTo(th - 0.34, 960, 620, 0.34, { c: [300, 200], ease: EI });
          const h = hero(s, [{ t: "WORDS", c: "a", at: th, stagger: 0.03, sy: 3.4 }], { maxW: 1560, maxH: 600, y: 610 });
          splat(th + 0.02, 960, 620, 70, 1.9); ring(th + 0.02, 960, 620, 900, 0.6); ring(th + 0.1, 960, 620, 560, 0.5, "#ffffff"); flash(th, 0.26); shake(s, th + 0.03, 20);
          lens.push([th, t1, 960, 610, 520]);
          const wC = (meas("WORDS") * h.size) / 100, ly = 610 + h.size * 0.5 + 10;
          const ul = bar(s, 960 - wC / 2, ly, wC, 12); cometTo(th + 0.3, 960 - wC / 2, ly + 6, 0.14); cometTo(th + 0.44, 960 + wC / 2, ly + 6, 0.34, { ease: EO }); tl.to(ul, { scaleX: 1, duration: 0.34, ease: "power3.out" }, th + 0.44);
          const sub = mk(s, "abs mono", `left:0;top:${ly + 40}px;width:1920px;text-align:center;font:500 26px 'JetBrains Mono';letter-spacing:.3em;color:rgba(255,255,255,.75)`); typeInto(sub, "HTML · JAVASCRIPT · RENDERED FRAME BY FRAME", th + 0.5, 0.45);
          tl.fromTo(h.box, { scale: 1 }, { scale: 1.05, duration: t1 - th, ease: "none", immediateRender: false }, th + 0.3);
          tl.to([h.box, lab, lg, ul, sub], { scale: 1.6, opacity: 0, filter: "blur(24px)", duration: 0.17, ease: "power2.in", transformOrigin: "960px 600px" }, t1 - 0.13);
          cometTo(t1 - 0.2, 1500, 300, 0.26);
        }
