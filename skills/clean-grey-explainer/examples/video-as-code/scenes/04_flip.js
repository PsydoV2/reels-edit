        /* ===== words 72-90: "Think of it like a flipbook. Claude draws every page, and HyperFrames flips through thirty of them every second." =====
           A stack of pages (real frames of this film) on a dot grid; Claude draws them in, they flip away, the last page plays. */
        {
          const t0 = W[72] - 0.14, tX = W[91] - 0.14, s = scene("flip", t0, tX + 0.7);
          ground(t0, 1, 0, 0.5);
          const g = grp(s); g.style.perspective = "1900px"; g.style.perspectiveOrigin = "540px 640px";
          const N = 7, PW = 340, PHh = 604, PY = 650;
          const pages = [];
          for (let k = 0; k < N; k++) {                 /* k = 0 is the bottom page (the one that plays), N-1 the top */
            const off = (N - 1 - k) * 7;
            const pg = bx(g, CX - 10 + off, PY - 10 + off, PW, PHh, `background:#fff;border-radius:14px;box-shadow:${k === 0 ? SH : "2px 3px 6px rgba(0,0,0,.12)"};overflow:hidden`);
            const inner = mk(pg, "abs", "left:14px;top:14px;right:14px;bottom:14px;border-radius:8px;overflow:hidden;background:#e5e5e5");
            if (k === 0) vid(inner, "selfB", 0, 0, PW - 28, PHh - 28, 8, { at: W[84] - 0.2, from: 0.4 });   /* the last page plays the opening */
            else mk(inner, "abs", "inset:0", `<img src="${still(N - k)}" alt="" style="width:100%;height:100%;object-fit:cover;display:block">`);
            mk(pg, "abs", "left:0;top:0;bottom:0;width:10px;background:linear-gradient(90deg,rgba(0,0,0,.12),rgba(0,0,0,0))");
            gsap.set(pg, { transformOrigin: "0% 50%" });
            pages.push({ pg, inner });
          }
          pages.forEach(({ pg }, k) => { gsap.set(pg, { opacity: 0, y: -120, rotation: -6 + k }); tl.to(pg, { opacity: 1, y: 0, rotation: 0, duration: 0.45, ease: "back.out(1.4)" }, W[72] + 0.05 + k * 0.05); });
          for (let k = 0; k < 3; k++) sfx(W[72] + 0.05 + k * 0.1, "pop", -6);
          sfx(W[79] - 0.05, "scribble-2", -4);
          /* Claude draws every page: the drawings wipe in, top page first */
          const cm = circ(g, CX - 210, PY - 330, 120, img("assets/claude.svg", 70));
          pop(cm, W[78] - 0.1);
          pages.slice(1).reverse().forEach(({ inner }, k) => { gsap.set(inner, { clipPath: "inset(0% 100% 0% 0%)" }); tl.to(inner, { clipPath: "inset(0% 0% 0% 0%)", duration: k ? 0.2 : 0.7, ease: "power2.inOut" }, k ? W[81] + k * 0.03 : W[79] - 0.05); });
          /* flips: the top pages turn away faster and faster, the last page is playing */
          const fa = W[84] - 0.12, fb = W[86] - 0.06;
          pages.slice(1).reverse().forEach(({ pg }, k) => { const t = fa + (fb - fa) * (1 - Math.pow(1 - k / 6, 1.4));
            tl.to(pg, { rotationY: -168, duration: 0.24, ease: "power2.in" }, t); sfx(t, "swish", -9 - k); tl.to(pg, { opacity: 0, duration: 0.06, ease: "none" }, t + 0.2); });
          tl.to(cm, { x: -40, y: -20, scale: 0.8, duration: 0.4, ease: "power2.out" }, fa);
          /* 30 fps */
          const fps = card(g, 868, 470, 240, 180, `${flexc};flex-direction:column;gap:2px`, `<div style="font-weight:800;font-size:104px;letter-spacing:-0.04em;color:#1f1f1f;line-height:1">30</div><div style="font-weight:600;font-size:30px;color:#888">frames / sec</div>`);
          pop(fps, W[86] - 0.1, { from: 0.4 });
          const fc = chip(g, CX, 1045, "frame <b>1</b> / 30", "font-size:32px;font-weight:500;padding:10px 24px");
          pop(fc, W[86] + 0.05, { from: 0.5 });
          const fcb = fc.querySelector("b"); let lastN = "";
          ticks.push((T) => { if (T < W[86] || T > tX + 0.4) return; const n = String(1 + (Math.floor((T - W[86]) * 30) % 30)); if (n !== lastN) { fcb.textContent = n; lastN = n; } });
          say([[72, 73, 74, 75], [76, [77, "B"]]]);
          say([[[78, "b"], 79, 80, [81, "b"]], [82, [83, "b"]], [[84, "b"], 85]]);
          say([[[86, "B"], 87, 88], [89, [90, "b"]]]);
          [pages[0].pg, fps, fc, cm].forEach((e, k) => out(e, tX + k * 0.03));
          ground(tX, 0, 0, 0.4);
        }

        /* ===== words 91-106: "The voice is AI, and every word you see is timed to the moment it's spoken." =====
           The voice's real waveform; each word appears on it as it is said, under a moving playhead. */
        {
          const t0 = W[91] - 0.14, tX = W[107] - 0.14, s = scene("voice", t0, tX + 0.7), g = grp(s);
          const el = tile(g, CX, 330, 230, img(LG("elevenlabs.svg"), 130));
          pop(el, W[92] - 0.08);
          const ai = chip(g, CX + 122, 228, "AI", "background:#2b2b2b;color:#fff;font-weight:800;font-size:30px;padding:8px 16px;border-radius:12px");
          pop(ai, W[94] - 0.06, { from: 0 });
          const wc = card(g, CX, 730, 940, 380);
          rise(wc, W[95] - 0.14, { y: 140 });
          const AMP = ampBars(W[95] - 0.05, WE[106], 56);   /* the voice's real loudness under these words */
          const X0 = 70, XW = 800, MID = 190, NB = AMP.length, bw = 8, step = XW / NB;
          const light = mk(wc, "abs", `left:0;top:0;width:940px;height:380px`), darkW = mk(wc, "abs", `left:0;top:0;width:${X0}px;height:380px;overflow:hidden`), dark = mk(darkW, "abs", "left:0;top:0;width:940px;height:380px");
          AMP.forEach((a, k) => { const h = 14 + 150 * a, x = X0 + k * step + (step - bw) / 2;
            mk(light, "abs", `left:${x}px;top:${MID - h / 2}px;width:${bw}px;height:${h}px;border-radius:4px;background:#d3d3d3`);
            mk(dark, "abs", `left:${x}px;top:${MID - h / 2}px;width:${bw}px;height:${h}px;border-radius:4px;background:#2b2b2b`); });
          gsap.set([light, dark], { scaleY: 0, transformOrigin: `50% ${MID}px` }); tl.to([light, dark], { scaleY: 1, duration: 0.55, ease: "expo.out" }, W[95] - 0.05);
          const ta = W[95] - 0.05, tb = WE[106];
          tl.fromTo(darkW, { width: X0 }, { width: X0 + XW, duration: tb - ta, ease: "none", immediateRender: false }, ta);
          const ph = mk(wc, "abs", `left:${X0 - 2}px;top:70px;width:5px;height:240px;border-radius:3px;background:#f26a1b`);
          tl.fromTo(ph, { x: 0 }, { x: XW, duration: tb - ta, ease: "none", immediateRender: false }, ta);
          for (let i = 96; i <= 106; i++) { const x = X0 + (XW * (W[i] - ta)) / (tb - ta), up = (i - 96) % 2 === 0;
            const c = mk(wc, "abs", `left:${Math.max(16, x - 6)}px;top:${up ? 26 : 312}px;font-weight:700;font-size:28px;color:#2b2b2b;white-space:nowrap;letter-spacing:-0.01em`, TX[i].replace(/[.,]$/, ""));
            gsap.set(c, { opacity: 0, y: up ? 10 : -10 }); tl.to(c, { opacity: 1, y: 0, duration: 0.2, ease: "power2.out" }, W[i] - 0.04);
            const tick = mk(wc, "abs", `left:${x}px;top:${up ? 66 : 296}px;width:2px;height:18px;background:#f26a1b;opacity:0`); tl.to(tick, { opacity: 1, duration: 0.1, ease: "none" }, W[i] - 0.04); }
          say([[91, [92, "b"], 93, [94, "B"]]]);
          say([[95, 96, [97, "b"], 98, [99, "b"]], [100, [101, "b"], 102, 103, [104, "b"]], [105, [106, "b"]]]);
          drift(g, t0, tX, 1, 1.02);
          [el, ai, wc].forEach((e, k) => out(e, tX + k * 0.03));
        }

        /* ===== words 107-114: "Now here's the part that makes it different." ===== two big Claude marks swing in */
        {
          const t0 = W[107] - 0.14, tX = W[115] - 0.14, s = scene("turn", t0, tX + 0.7), g = grp(s);
          const s1 = star(g, 900, 300, 640), s2 = star(g, 150, 1060, 520);
          gsap.set(s1, { scale: 0, rotation: -140 }); tl.to(s1, { scale: 1, rotation: 0, duration: 0.8, ease: "back.out(1.3)" }, W[107] - 0.1);
          gsap.set(s2, { scale: 0, rotation: 140 }); tl.to(s2, { scale: 1, rotation: 0, duration: 0.8, ease: "back.out(1.3)" }, W[109] - 0.1);
          sfx(W[107] - 0.1, "swish", -2); sfx(W[109] - 0.1, "swish", -3); sfx(W[114] - 0.05, "pop-3", -2);
          tl.to(s1, { rotation: 50, duration: tX - W[107] - 0.7, ease: "none" }, W[107] + 0.7);
          tl.to(s2, { rotation: -40, duration: tX - W[109] - 0.7, ease: "none" }, W[109] + 0.7);
          const cm = circ(g, CX, 680, 270, img("assets/claude.svg", 150));
          pop(cm, W[110] - 0.1);
          tl.to(cm, { scale: 1.12, duration: 0.15, ease: "power2.out", yoyo: true, repeat: 1 }, W[114] - 0.05);
          say([[107, 108, 109, [110, "b"]], [111, 112, 113, [114, "B"]]]);
          tl.to([s1, s2], { scale: 2.6, opacity: 0, duration: 0.36, ease: "power2.in" }, tX);
          out(cm, tX);
        }
