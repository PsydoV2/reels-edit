        /* ============ 2 · No video editor. No timeline. No keyframes. ============ */
        {
          const t0 = W[10] - 0.1, t1 = W[17] - 0.22, s = scene(2, t0, t1 + 0.1);
          label(t0, "02 · WHAT IT ISN'T");
          /* NO stays; the thing it refuses changes */
          const no = line(s, 96, 300, 470, [{ t: "NO", c: "b", at: W[10] - 0.03, stagger: 0.05 }]);
          [W[13], W[15]].forEach((t) => tl.fromTo(no.box, { scale: 1.22 }, { scale: 1, duration: 0.3, ease: "back.out(3)", immediateRender: false, transformOrigin: "30% 60%" }, t - 0.03));
          const things = [[11, 12, "VIDEO EDITOR."], [14, 14, "TIMELINE."], [16, 16, "KEYFRAMES."]].map(([a, z, txt], k) => {
            const l = line(s, 600, 168, 176, [{ t: txt, c: "w", at: W[a] - 0.03 }]), wpx = (meas(txt) * 176) / 100;
            const st = bar(s, 590, 168 + 84, wpx + 20, 18); const ts = WE[z] + 0.02;
            tl.to(st, { scaleX: 1, duration: 0.16, ease: "power3.out" }, ts); tl.to(l.box, { opacity: 0.4, duration: 0.15 }, ts + 0.05);
            cometTo(ts - 0.1, 590, 168 + 93, 0.1); cometTo(ts, 610 + wpx, 168 + 93, 0.16, { ease: EO });
            const tOut = k < 2 ? W[[13, 15][k]] - 0.1 : t1 - 0.16;
            dropOut(l.box, tOut, k % 2 ? -9 : 8, 0.3); dropOut(st, tOut, k % 2 ? -9 : 8, 0.3);
            return l;
          });
          /* the editor it never opened: a window that gets cut in two */
          const WX = 610, WY = 410, WW = 1190, WH2 = 570;
          const holder = mk(s, "abs", "inset:0;transform-style:preserve-3d");
          const ed = sliceable(holder, WX, WY, WW, WH2, 0.86, 0.1, (c, half) => {
            const w = win(c, 0, 0, WW, WH2, "editor · untitled project");
            w.style.background = "linear-gradient(180deg,#1c1d22,#101114)";
            mk(w, "abs", "left:0;top:54px;width:250px;bottom:0;border-right:1px solid rgba(255,255,255,.1);background:rgba(255,255,255,.025)");
            for (let k = 0; k < 9; k++) mk(w, "abs mono", `left:${286 + k * 98}px;top:70px;font:500 16px 'JetBrains Mono';color:rgba(255,255,255,.4)`, "0:" + String(k * 2).padStart(2, "0"));
            ["Title", "Shape 1", "Shape 2", "Camera", "Null 5", "Adjustment", "Glow"].forEach((nm, i) => {
              const y = 112 + i * 62;
              mk(w, "abs", `left:22px;top:${y + 4}px;width:16px;height:16px;border-radius:4px;background:${["#7f8cff", "#5fd0c0", "#e6b84f", "#d87fd0", "#8d939e", "#7f8cff", "#5fd0c0"][i]}`);
              mk(w, "abs", `left:52px;top:${y - 3}px;font:500 22px Inter;color:rgba(255,255,255,.82)`, nm);
              const x0 = 280 + ((i * 61) % 170), wd = 430 + ((i * 113) % 380);
              const b = mk(w, "abs", `left:${x0}px;top:${y - 2}px;width:${wd}px;height:28px;border-radius:6px;background:rgba(255,255,255,${0.16 + (i % 3) * 0.04});transform-origin:0 50%`);
              tl.fromTo(b, { scaleX: 0 }, { scaleX: 1, duration: 0.35, ease: "power3.out" }, t0 + 0.3 + i * 0.04);
              for (let k = 0; k < 5; k++) { const d = mk(w, "abs", `left:${x0 + 16 + ((k * 137 + i * 53) % (wd - 40))}px;top:${y + 4}px;width:16px;height:16px;background:#fff;transform:rotate(45deg)`); tl.fromTo(d, { opacity: 0 }, { opacity: 1, duration: 0.08 }, t0 + 0.5 + i * 0.03 + k * 0.03); tl.set(d, { opacity: 0 }, W[16] - 0.02); }
            });
            const ph = mk(w, "abs", `left:330px;top:58px;width:3px;height:${WH2 - 62}px;background:${ACC};box-shadow:0 0 14px ${ACC}`); tl.fromTo(ph, { x: 0 }, { x: 330, duration: W[14] - t0, ease: "none" }, t0);
          });
          gsap.set(holder, { transformOrigin: `${WX + WW / 2}px ${WY + WH2 / 2}px`, rotationY: -15, rotationX: 5 });
          tl.fromTo(ed.wrap, { rotationX: 60, y: 520, opacity: 0 }, { rotationX: 0, y: 0, opacity: 1, duration: 0.5, ease: "power3.out" }, t0 + 0.02);
          tl.fromTo(holder, { rotationY: -15 }, { rotationY: -7, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
          /* "No timeline": the comet goes straight through it */
          const tc = W[14] + 0.1;
          slash(tc, 430, 1010, 1900, 330); ed.cut(tc + 0.07); shake(s, tc + 0.07, 18); flash(tc + 0.05, 0.14); splat(tc + 0.08, 1210, 690, 46, 1.5);
          /* "No keyframes": they all jump out and fall */
          const tk = W[16] - 0.02;
          for (let k = 0; k < 22; k++) { const x = 900 + rnd() * 760, y = 500 + rnd() * 380; const d = mk(s, "abs", `left:${x}px;top:${y}px;width:20px;height:20px;background:#fff;box-shadow:0 0 14px rgba(255,255,255,.7)`); gsap.set(d, { rotation: 45, opacity: 0 }); tl.set(d, { opacity: 1 }, tk);
            tl.to(d, { keyframes: [{ x: (rnd() - 0.5) * 520, y: -160 - rnd() * 260, rotation: 45 + rnd() * 300, duration: 0.28, ease: "power2.out" }, { y: 900, rotation: 400 + rnd() * 400, backgroundColor: ACC, duration: 0.5, ease: "power2.in" }] }, tk + rnd() * 0.06); }
          ed.fall(tk + 0.06); splat(tk, 1300, 660, 30, 1.2, "#ffffff");
          cometTo(t1 - 0.3, 960, 560, 0.3);
          smearOut(no.box, t1 - 0.14, -1);
        }
