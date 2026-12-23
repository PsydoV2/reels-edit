        /* ============ 1 · Would it surprise you that this clip is just text? ============ */
        {
          const t1 = W[10] - 0.14, s = scene(1, 0, t1 + 0.1);
          label(0, "01 · THE CLAIM");
          cometShow(0, W[47] - 0.14);
          cometTo(0, 430, 760, 0.34, { from: [-180, 940], c: [120, 640], ease: EO });
          const h = hero(s, [{ t: "WOULD IT", c: "w", at: 0.03 }, { t: "SURPRISE YOU", c: "a", at: W[2] - 0.03 }], { maxW: 1280, maxH: 720, y: 530 });
          const w2 = (meas("SURPRISE YOU") * h.size) / 100, uy = 530 + h.size * 0.93 + 12, ux = 960 - w2 / 2;
          const ul = bar(s, ux, uy, w2, 16); cometTo(W[3], ux, uy + 8, 0.16); cometTo(W[3] + 0.16, ux + w2, uy + 8, 0.3, { ease: EO }); tl.to(ul, { scaleX: 1, duration: 0.3, ease: "power3.out" }, W[3] + 0.16);
          splat(W[3] + 0.46, ux + w2, uy + 8, 16, 0.7);
          tl.fromTo(h.box, { scale: 1 }, { scale: 1.06, duration: W[5], ease: "none" }, 0);
          /* "this clip": the comet draws a frame around the screen, and the film plays inside it */
          const ta = W[5] - 0.14;
          smearOut(h.box, ta, -1); smearOut(ul, ta, -1);
          const FX0 = 300, FY0 = 196, FW = 1320, FH = 690;
          const fr = svg(s, 0, 0, 1920, 1080, `<rect x="${FX0}" y="${FY0}" width="${FW}" height="${FH}" rx="44" style="stroke-width:5;filter:drop-shadow(0 0 14px rgba(255,255,255,.55))"/>`);
          stroke(fr.firstChild, ta + 0.06, 0.6, "none");
          cometTo(ta, FX0 + 44, FY0, 0.06);
          [[FX0 + FW, FY0, 0.196], [FX0 + FW, FY0 + FH, 0.104], [FX0, FY0 + FH, 0.196], [FX0, FY0, 0.104]].forEach(([x, y, d], k, a) => cometTo(ta + 0.06 + a.slice(0, k).reduce((q, v) => q + v[2], 0), x, y, d, { ease: LIN }));
          const chip = mk(s, "abs mono", `left:${FX0 + 44}px;top:${FY0 + 34}px;font:700 24px 'JetBrains Mono';letter-spacing:.16em;color:#fff`, `<span style="color:${ACC}">▶</span>&nbsp; THIS CLIP`); fade(chip, W[6] - 0.05, 0.12);
          const tc = mk(s, "abs mono", `left:${FX0 + FW - 300}px;top:${FY0 + 34}px;width:256px;text-align:right;font:500 24px 'JetBrains Mono';letter-spacing:.1em;color:rgba(255,255,255,.7)`, ""); fade(tc, W[6], 0.12);
          ticks.push((T) => { if (T < t1 + 0.2) tc.textContent = "00:" + T.toFixed(2).padStart(5, "0") + " / 01:03"; });
          const sb = mk(s, "abs", `left:${FX0 + 44}px;top:${FY0 + FH - 46}px;width:${FW - 88}px;height:6px;border-radius:6px;background:rgba(255,255,255,.22)`); fade(sb, W[6], 0.12);
          const sp = bar(sb, 0, 0, FW - 88, 6); tl.fromTo(sp, { scaleX: W[6] / 63 }, { scaleX: (t1 + 0.1) / 63 + 0.05, duration: t1 - W[6], ease: "none" }, W[6]);
          cometTo(ta + 0.68, FX0 + 44 + (FW - 88) * 0.06, FY0 + FH - 43, 0.22);
          const h2 = hero(s, [{ t: "JUST", c: "w", at: W[8] - 0.03 }, { t: "TEXT?", c: "a", at: W[9] - 0.03 }], { maxW: 1080, maxH: 520, y: 536 });
          cometTo(W[9] - 0.12, 1500, 760, 0.14, { ease: EI });
          splat(W[9] + 0.02, 1500, 760, 44, 1.5); ring(W[9] + 0.02, 960, 560, 760, 0.55); flash(W[9], 0.2); shake(s, W[9] + 0.02, 16);
          tl.to(fr.firstChild, { stroke: ACC, duration: 0.12 }, W[9]); tl.to(fr.firstChild, { stroke: "#fff", duration: 0.5 }, W[9] + 0.2);
          tl.fromTo(h2.box, { scale: 1 }, { scale: 1.07, duration: t1 - W[8], ease: "none", immediateRender: false }, W[8]);
          /* out: everything rushes at the lens */
          tl.to([fr, chip, tc, sb, h2.box], { scale: 1.5, opacity: 0, filter: "blur(22px)", duration: 0.18, ease: "power2.in", transformOrigin: "960px 540px" }, t1 - 0.14);
          glitch(t1 - 0.02, 0.1);
        }
