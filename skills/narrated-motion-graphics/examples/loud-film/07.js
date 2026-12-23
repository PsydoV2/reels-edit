        /* ============ 7 + 8 · The kit doesn't film video. It writes the movement as code. Each word, each shape, each camera move is simply arithmetic over time. ============ */
        {
          const te = W[52] - 0.2, t0 = te + 0.2, tA = W[63] - 0.2, t1 = W[75] - 0.2, s = scene(7, t0, t1 + 0.1);
          label(t0, "07 · WHAT IT WRITES"); label(tA, "08 · ARITHMETIC OVER TIME");
          const cam = mk(s, "abs", "inset:0;transform-style:preserve-3d");
          const pill = mk(cam, "pill", "left:200px;top:445px;width:520px;height:190px;font-size:120px;line-height:180px;border-radius:46px", "THE KIT");
          cometShow(t0 + 0.02, 400); cometTo(t0, 720, 540, 0.01, { from: [720, 540] });
          /* → video.mp4 ? no. */
          const wire = svg(cam, 0, 0, 1920, 1080, '<path d="M720,540 H1296" style="stroke-dasharray:4 22;stroke-width:8"/>'); gsap.set(wire, { opacity: 0 });
          tl.set(wire, { opacity: 1 }, W[53] - 0.05); tl.fromTo(wire, { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.45, ease: "power2.inOut" }, W[53] - 0.05);
          cometTo(W[53] - 0.05, 1296, 540, 0.45);
          const tile = mk(cam, "abs", "left:1300px;top:360px;width:360px;height:360px;border-radius:44px;border:5px dashed rgba(255,255,255,.75);background:#0b0b0d");
          tile.innerHTML = '<svg width="350" height="350" viewBox="0 0 272 272" style="position:absolute;left:0;top:0"><path d="M108 86 L188 136 L108 186 Z" fill="none" stroke="#fff" stroke-width="7" stroke-linejoin="round"/></svg>';
          const tlab = mk(cam, "abs mono", "left:1300px;top:744px;width:360px;text-align:center;font:700 34px 'JetBrains Mono';letter-spacing:.12em;color:#fff", "VIDEO.MP4");
          pop(tile, W[52] + 0.25, 0.36, 0.5); fade(tlab, W[52] + 0.35);
          tl.to(tile, { borderColor: "#fff", borderStyle: "solid", boxShadow: "0 0 40px rgba(255,255,255,.4)", duration: 0.12 }, W[54] + 0.1); splat(W[53] + 0.4, 1296, 540, 16, 0.8);
          const nope = mk(cam, "hero b", "left:1226px;top:426px;font-size:200px;border:11px solid #5d8bff;border-radius:22px;padding:8px 32px 0;background:rgba(0,0,0,.82);box-shadow:0 0 50px rgba(75,123,255,.7)", "NOPE"); gsap.set(nope, { rotation: -11, opacity: 0 });
          tl.fromTo(nope, { opacity: 0, scale: 3 }, { opacity: 1, scale: 1, duration: 0.13, ease: "power4.in" }, W[56] - 0.02);
          shake(cam, W[56] + 0.11, 20); splat(W[56] + 0.11, 1480, 540, 46, 1.6, BLUE); ring(W[56] + 0.11, 1480, 540, 520, 0.45, BLUE); flash(W[56] + 0.1, 0.12);
          const tf = W[57] - 0.14;
          [tile, tlab, nope].forEach((e, k) => tl.to(e, { y: 1000, rotation: (k - 1) * 22 - 11, duration: 0.42, ease: "power2.in" }, tf + k * 0.03)); tl.to(wire, { opacity: 0, duration: 0.15 }, tf);
          cometTo(tf, 720, 540, 0.24);
          /* → code */
          const EX = 850, EY = 226, EW = 980, EH = 690;
          const w2 = svg(cam, 0, 0, 1920, 1080, `<path class="o" d="M720,540 H${EX}" style="stroke-width:8"/>`); stroke(w2.firstChild, W[57] + 0.06, 0.26, "power2.out"); cometTo(W[57] + 0.06, EX, 540, 0.26, { ease: EO }); splat(W[57] + 0.32, EX, 540, 20, 0.9);
          const ed = win(cam, EX, EY, EW, EH, "scene.html"); flyIn(ed, W[57] + 0.2, 0.5);
          const K = (t) => `<span style="color:#ff9a5c">${t}</span>`, N = (t) => `<span style="color:#ffd27a">${t}</span>`, F = (t) => `<span style="color:#8fb4ff">${t}</span>`, C = (t) => `<span style="color:#6b6f78">${t}</span>`;
          const code = [`&lt;${K("div")} id=${N('"title"')}&gt;MOTION&lt;/${K("div")}&gt;`, `&lt;${K("script")}&gt;`, `${K("function")} ${F("frame")}(t) {`, `  ${K("const")} e = ${F("ease")}(t / ${N("0.6")});`, `  title.y = ${N("80")} * (${N("1")} - e);`, `  title.stretch = ${N("1")} + ${N("2")} * (${N("1")} - e);`, `  shape.morph = ${F("wave")}(t * ${N("2")});`, `  shape.turn = ${N("90")} * t;`, `  camera.zoom = ${N("1")} + ${N("0.4")} * e;`, `  camera.tilt = ${N("-4")} * e;`, `}`, `&lt;/${K("script")}&gt;`];
          const LH = 46, LY = 78; const hls = {};
          [[4, 2, 64, 66], [6, 2, 66, 68], [8, 2, 68, 70]].forEach(([l, n, a, z]) => { const h = mk(ed, "abs", `left:64px;right:18px;top:${LY + l * LH - 3}px;height:${n * LH}px;border-radius:8px;background:rgba(255,95,26,.3);border-left:7px solid ${ACC};box-shadow:0 0 30px rgba(255,95,26,.35)`); gsap.set(h, { opacity: 0 }); tl.set(h, { opacity: 1 }, W[a] - 0.04); tl.to(h, { opacity: 0, duration: 0.2 }, W[z] - 0.06); });
          code.forEach((h, i) => { mk(ed, "abs mono", `left:18px;top:${LY + i * LH + 4}px;width:30px;text-align:right;font:500 19px 'JetBrains Mono';color:#4a4d55`, String(i + 1)); const r = mk(ed, "abs mono", `left:76px;top:${LY + i * LH}px;font:500 28px 'JetBrains Mono';color:#eceae4;white-space:pre`, h); tl.fromTo(r, { clipPath: "inset(0 100% 0 0)", opacity: 1 }, { clipPath: "inset(0 0% 0 0)", duration: 0.2, ease: "none" }, W[58] + 0.3 + i * 0.1); gsap.set(r, { clipPath: "inset(0 100% 0 0)" }); });
          const codeH = line(cam, 196, 662, 300, [{ t: "CODE.", c: "a", at: W[62] - 0.03, sy: 3.4 }]);
          splat(W[62] + 0.02, 480, 810, 44, 1.5); ring(W[62] + 0.02, 480, 810, 520, 0.5); shake(cam, W[62] + 0.03, 12); cometTo(W[62] - 0.2, 480, 980, 0.2, { ease: EI });
          tl.to(ed, { borderColor: ACC, boxShadow: "0 0 60px rgba(255,95,26,.6), 0 50px 140px rgba(0,0,0,.85)", duration: 0.12 }, W[62]); tl.to(ed, { borderColor: "rgba(255,255,255,.2)", boxShadow: "0 50px 140px rgba(0,0,0,.85)", duration: 0.5 }, W[62] + 0.3);
          /* 8: the editor moves over; the page it describes plays beside it */
          [pill, w2, codeH.box].forEach((e, k) => smearOut(e, tA + k * 0.02, -1));
          tl.to(ed, { left: 70, top: 180, duration: 0.45, ease: "power3.inOut" }, tA + 0.02); tl.to(ed, { scale: 0.92, transformOrigin: "0% 0%", duration: 0.45, ease: "power3.inOut" }, tA + 0.02);
          const PX = 1010, PY = 180, PW = 840, PH = 636;
          const pv = win(cam, PX, PY, PW, PH, "preview · 1920 × 1080"); flyIn(pv, tA + 0.08, 0.5);
          const stg = mk(pv, "abs", "left:0;top:54px;right:0;bottom:0;overflow:hidden"), grp = mk(stg, "abs", "inset:0");
          const dots = mk(grp, "abs", "inset:-200px;background-image:radial-gradient(rgba(255,255,255,.28) 2px,transparent 2.5px);background-size:44px 44px");
          const mo = hero(grp, [{ t: "MOTION", c: "w", at: W[64] - 0.03, sy: 3.2 }], { size: 190, x: PW / 2, y: 150 });
          const shp = mk(grp, "abs", `left:130px;top:306px;width:170px;height:170px;border:8px solid ${ACC};border-radius:50%;box-shadow:0 0 34px rgba(255,95,26,.8), inset 0 0 24px rgba(255,95,26,.35)`); pop(shp, W[66] - 0.04, 0.34);
          tl.to(shp, { borderRadius: "12%", rotation: 90, duration: 0.5, ease: "power2.inOut", yoyo: true, repeat: 7 }, W[66] + 0.1);
          const cir = mk(grp, "abs", "left:560px;top:330px;width:120px;height:120px;border:7px solid #fff;border-radius:50%;box-shadow:0 0 24px rgba(255,255,255,.5)"); pop(cir, W[66] + 0.12, 0.3);
          cometTo(tA + 0.1, PX + PW, PY, 0.4); cometTo(W[64] - 0.16, PX + 150, PY + 150, 0.16); splat(W[64] + 0.05, PX + 150, PY + 210, 18, 0.8); cometTo(W[66] - 0.16, PX + 300, PY + 400, 0.16); splat(W[66], PX + 300, PY + 420, 18, 0.8);
          /* "each camera move": the preview's own camera pushes in, on the music's second hit */
          cometTo(W[68] - 0.16, PX + PW - 60, PY + 120, 0.16);
          tl.to(grp, { scale: 1.55, x: -150, y: -30, rotation: -5, duration: 0.55, ease: "power3.inOut" }, W[68] - 0.04); tl.to(grp, { scale: 1, x: 0, y: 0, rotation: 0, duration: 0.5, ease: "power3.inOut" }, W[70] - 0.1);
          tl.to(pv, { borderColor: ACC, duration: 0.1 }, W[68]); tl.to(pv, { borderColor: "rgba(255,255,255,.2)", duration: 0.5 }, W[68] + 0.4);
          /* "is simply arithmetic over time" */
          const fm = mk(cam, "abs mono", "left:0;top:838px;width:1920px;text-align:center;font:italic 700 62px 'JetBrains Mono';color:#fff;white-space:pre;text-shadow:0 0 30px rgba(255,255,255,.35)"); typeInto(fm, "position = start + (end − start) × ease(", W[72] - 0.06, 0.34);
          const tt = document.createElement("span"); tt.style.cssText = `color:${ACC};text-shadow:0 0 24px ${ACC};display:none`; tt.textContent = "t"; fm.appendChild(tt); tl.set(tt, { display: "inline" }, W[72] + 0.28); typeInto(fm, ")", W[72] + 0.3, 0.02);
          const trk = mk(cam, "abs", "left:400px;top:972px;width:1120px;height:6px;border-radius:6px;background:rgba(255,255,255,.25)"); fade(trk, W[73] - 0.1, 0.15);
          const fill = bar(trk, 0, 0, 1120, 6); const knob = mk(trk, "abs", `left:-17px;top:-14px;width:34px;height:34px;border-radius:50%;background:#fff;box-shadow:0 0 0 6px ${ACC}, 0 0 30px ${ACC}`); const tv = mk(knob, "abs mono", `left:-80px;top:-52px;width:194px;text-align:center;font:700 30px 'JetBrains Mono';color:${ACC};white-space:nowrap`, "t = 0.00");
          const d8 = t1 - 0.2 - W[73]; tl.fromTo(knob, { x: 0 }, { x: 1120, duration: d8, ease: "none" }, W[73]); tl.to(fill, { scaleX: 1, duration: d8, ease: "none" }, W[73]); tl.fromTo(cir, { x: 0 }, { x: -430, duration: d8, ease: "power2.inOut", immediateRender: false }, W[73]);
          ticks.push((T) => { tv.textContent = "t = " + clamp((T - W[73]) / d8).toFixed(2); });
          cometTo(W[72] - 0.2, 380, 880, 0.2); cometTo(W[73] - 0.12, 400, 975, 0.12); cometTo(W[73], 1520, 975, d8, { ease: LIN });
          tl.to([ed, pv, fm, trk], { x: 700, scaleX: 1.5, opacity: 0, filter: "blur(26px)", duration: 0.17, ease: "power2.in", stagger: 0.015 }, t1 - 0.16); glitch(t1 - 0.04, 0.1);
        }
