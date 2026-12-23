        /* ============ 13 · But getting from an idea to a finished animation with one page is pretty neat. ============ */
        {
          const t0 = W[133] - 0.2, tw = W[145] - 0.14, tE = W[147] + 1.3, s = scene(13, t0, null);
          label(t0, "13 · THE POINT"); label(tE, "END · YOUR MOVE");
          const dia = mk(s, "abs", "inset:0");
          /* idea → finished animation, along one arc */
          const dot = mk(dia, "abs", `left:306px;top:766px;width:48px;height:48px;border-radius:50%;background:#fff;box-shadow:0 0 0 8px ${ACC}, 0 0 50px ${ACC}`); pop(dot, t0 + 0.12, 0.3); splat(t0 + 0.14, 330, 790, 22, 0.9); ring(W[137] - 0.05, 330, 790, 240, 0.5); ring(W[137] + 0.2, 330, 790, 160, 0.5);
          line(dia, 250, 834, 110, [{ t: "IDEA", c: "w", at: W[137] - 0.03 }]);
          const arc = svg(dia, 0, 0, 1920, 1080, '<path d="M330,790 Q800,-70 1270,600" style="stroke:rgba(255,255,255,.55);stroke-width:6;stroke-dasharray:2 20"/><path class="o" d="M330,790 Q800,-70 1270,600" style="stroke-width:9"/>');
          tl.fromTo(arc.children[0], { clipPath: "inset(0 100% 0 0)" }, { clipPath: "inset(0 0% 0 0)", duration: 0.7, ease: "power2.out" }, t0 + 0.2);
          const box = mk(dia, "abs", "left:1270px;top:450px;width:490px;height:300px;border-radius:30px;border:4px dashed rgba(255,255,255,.6);background:#000"); pop(box, W[134] - 0.1, 0.34, 0.5);
          const qq = mk(box, "hero", "left:0;top:54px;width:482px;font-size:190px;color:rgba(255,255,255,.4)", "?");
          const fl = mk(dia, "abs mono", "left:1270px;top:398px;font:700 26px 'JetBrains Mono';letter-spacing:.16em;color:rgba(255,255,255,.8);white-space:nowrap", "FINISHED ANIMATION"); fade(fl, W[140] - 0.05, 0.15);
          const ta = W[138] - 0.05; stroke(arc.children[1], ta, 1.0, "power2.inOut"); cometTo(W[137] + 0.15, 330, 790, 0.2); cometTo(ta, 1270, 600, 1.0, { c: [800, -70] });
          const tb = ta + 1.0; splat(tb, 1270, 600, 44, 1.5); ring(tb, 1515, 600, 520, 0.5); shake(dia, tb + 0.02, 12);
          tl.to(box, { borderColor: ACC, borderStyle: "solid", boxShadow: "0 0 60px rgba(255,95,26,.7), inset 0 0 40px rgba(255,95,26,.14)", duration: 0.12 }, tb); tl.to(qq, { scale: 0, opacity: 0, duration: 0.14 }, tb);
          const mm = hero(box, [{ t: "MOTION", c: "w", at: tb + 0.05 }], { size: 140, x: 241, y: 120 }); mm.lines[0].ls.forEach((l, i) => tl.to(l, { scaleY: 1.7, duration: 0.22, ease: "sine.inOut", yoyo: true, repeat: 9 }, tb + 0.4 + i * 0.06));
          const mb = bar(box, 60, 236, 370, 10); tl.to(mb, { scaleX: 1, duration: tw - tb, ease: "none" }, tb + 0.1);
          /* "with one page" */
          const op = mk(dia, "pill", "left:565px;top:196px;width:470px;height:150px;font-size:104px;line-height:142px;border-radius:36px", "ONE PAGE"); pop(op, W[143] - 0.06, 0.34, 0.2);
          cometTo(W[142] - 0.05, 800, 271, 0.3, { c: [1100, 200] }); splat(W[143] - 0.02, 800, 271, 40, 1.4); shake(dia, W[143], 10); tl.fromTo(op, { scale: 1 }, { scale: 1.06, duration: 0.3, ease: "sine.inOut", yoyo: true, repeat: 3, immediateRender: false }, W[143] + 0.3);
          cometTo(WE[144] + 0.05, 330, 790, 0.4, { c: [420, 240] }); splat(WE[144] + 0.45, 330, 790, 18, 0.8); cometTo(WE[144] + 0.5, 1270, 600, 0.5, { c: [800, -70] }); splat(WE[144] + 1.0, 1270, 600, 26, 1.1); ring(WE[144] + 1.0, 1515, 600, 420, 0.45);
          /* the last line */
          tl.to(dia, { x: -900, scaleX: 1.5, opacity: 0, filter: "blur(26px)", duration: 0.17, ease: "power2.in" }, tw); glitch(tw + 0.1, 0.08);
          const fin = mk(s, "abs", "inset:0");
          const h = hero(fin, [{ t: "PRETTY", c: "w", at: W[146] - 0.03 }, { t: "NEAT.", c: "a", at: W[147] - 0.03, sy: 3.8, stagger: 0.03 }], { maxW: 1400, maxH: 830, y: 540 });
          const tz = W[147] - 0.02; cometTo(tw + 0.1, 1500, 240, 0.2); cometTo(tz - 0.24, 960, 760, 0.24, { ease: EI });
          splat(tz + 0.03, 960, 760, 90, 2.1); splat(tz + 0.09, 700, 700, 40, 1.4); splat(tz + 0.14, 1240, 720, 40, 1.4); ring(tz + 0.03, 960, 720, 1000, 0.7); ring(tz + 0.12, 960, 720, 620, 0.55, "#ffffff"); ring(tz + 0.22, 960, 720, 380, 0.5); flash(tz, 0.3, 0.14); shake(fin, tz + 0.04, 26); lens.push([tz, tE + 0.3, 960, 640, 620]);
          tl.fromTo(h.box, { scale: 1 }, { scale: 1.06, duration: tE - tz - 0.3, ease: "none", immediateRender: false }, tz + 0.3);
          const wl = (meas("NEAT.") * h.size) / 100, uy = 540 + h.size * 0.93 + 4; const ul = bar(fin, 960 - wl / 2, uy, wl, 16); cometTo(tz + 0.45, 960 - wl / 2, uy + 8, 0.16); cometTo(tz + 0.61, 960 + wl / 2, uy + 8, 0.34, { ease: EO }); tl.to(ul, { scaleX: 1, duration: 0.34, ease: "power3.out" }, tz + 0.61);
          /* end card: the ask, as a text box */
          tl.to(h.box, { scale: 0.42, y: -262, duration: 0.5, ease: "power3.inOut", overwrite: "auto" }, tE); tl.to(ul, { opacity: 0, duration: 0.15 }, tE);
          const cta = mk(fin, "abs", "left:0;top:600px;width:1920px;height:400px");
          const cm = mk(cta, "abs", "left:286px;top:26px;font:800 92px Inter;color:#fff;letter-spacing:-0.035em", "Write"); tl.fromTo(cm, { opacity: 0, x: -40, filter: "blur(10px)" }, { opacity: 1, x: 0, filter: "blur(0px)", duration: 0.3, ease: "power3.out" }, tE + 0.3);
          const fld = mk(cta, "cream", "left:740px;top:10px;width:894px;height:140px;border-radius:70px"); tl.fromTo(fld, { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.36, ease: "back.out(2)" }, tE + 0.38);
          const ft = mk(fld, "abs", "left:58px;top:16px;font:800 84px Inter;color:#201d18;letter-spacing:-0.03em;white-space:nowrap"); typeInto(ft, "YOUR IDEA", tE + 0.75, 0.42);
          const fc = mk(ft, "", `display:inline-block;width:7px;height:84px;background:${ACC};vertical-align:-12px;margin-left:8px`); for (let k = 0; k < 12; k++) tl.set(fc, { opacity: k % 2 ? 0 : 1 }, tE + 1.2 + k * 0.24);
          const snd = mk(fld, "abs", `right:18px;top:18px;width:104px;height:104px;border-radius:50%;background:${ACC};box-shadow:0 8px 30px rgba(255,95,26,.5)`, '<svg width="104" height="104" viewBox="0 0 104 104"><path d="M52 74V32M33 50l19-19 19 19" fill="none" stroke="#fff" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></svg>');
          const l2 = mk(cta, "abs", "left:0;top:196px;width:1920px;text-align:center;font:500 54px Inter;color:#cfcbc1;letter-spacing:-0.02em", "and time it to the words."); tl.fromTo(l2, { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, ease: "power3.out" }, tE + 0.95);
          const hn = mk(cta, "abs mono", "left:0;top:300px;width:1920px;text-align:center;font:700 28px 'JetBrains Mono';letter-spacing:.3em;color:#fff", `<span style="color:${ACC}">●</span>&nbsp; ${(HANDLE || "@yourhandle").toUpperCase()}`); fade(hn, tE + 1.15, 0.3);
          cometTo(tE + 0.2, 286, 760, 0.4, { c: [500, 400] }); cometTo(tE + 1.3, 1564, 680, 0.3, { c: [1100, 880], ease: EI });
          tl.fromTo(snd, { scale: 1 }, { scale: 0.76, duration: 0.07, yoyo: true, repeat: 1, immediateRender: false }, tE + 1.58); splat(tE + 1.6, 1564, 680, 40, 1.4); ring(tE + 1.6, 1564, 680, 420, 0.5); tl.to(fld, { boxShadow: "0 0 0 5px #ff6a1f, 0 0 90px rgba(255,95,26,.7)", duration: 0.15 }, tE + 1.6);
          cometTo(tE + 1.75, 1700, 880, 0.5, { c: [1800, 700] });
        }
