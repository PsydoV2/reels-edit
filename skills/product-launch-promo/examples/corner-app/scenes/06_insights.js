        /* 06 insights: Then you see how often Corner mentions you, and how many people click through.
           One wide dashboard, wider than the frame: the camera starts on its left half and tracks across to the right. */
        {
          const s = scene("insights", W[87] - 0.12, null, { g: "dark" }), g = grp(s);
          say([[87, 88, 89, 90, 91], [92, [93, "H"], 94]]);
          say([[95, 96, 97, 98], [[99, "k"], 100]]);
          const c = card(g, CX, 1110, 1500, 820);                      /* x -210 to 1290, y 700 to 1520 */
          /* left half: mentions */
          txt(c, 60, 50, "Mentions", "font:700 40px Inter;letter-spacing:-0.025em"); sub(c, 62, 104, "In Corner answers, last 28 days", "font-size:26px");
          tag(c, 620, 76, "Example", null, { fs: 22, col: "#2a2b30", ink: "#9d9da4" });
          const m = txt(c, 56, 160, "0", "font:800 120px 'Inter Tight';letter-spacing:-0.045em"); roll(m, 1284, W[89], 1.5);
          const up = mk(c, "abs", `left:390px;top:196px;display:flex;align-items:center;gap:8px;font:700 30px Inter;color:${ORANGE}`, `<svg width="32" height="32" viewBox="0 0 24 24"><path d="M3 17l6-6 4 4 8-8M15 7h6v6" stroke="${ORANGE}" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/></svg>` + "+38%");
          pop(up, W[93] + 0.05, { from: 0.6, sfx: "pop", gain: -8 });
          lineChart(c, 60, 360, 620, 300, [0.08, 0.16, 0.13, 0.28, 0.33, 0.47, 0.45, 0.66, 0.84], W[89], W[94] + 0.25);
          [0, 1, 2, 3].forEach((i) => mk(c, "abs", `left:60px;top:${360 + i * 100}px;width:620px;height:1.5px;background:${TH().line}`));
          sub(c, 60, 690, "Week 1", "font-size:22px"); sub(c, 600, 690, "Week 4", "font-size:22px");
          mk(c, "abs", `left:749px;top:50px;width:2px;height:720px;background:${TH().line}`);
          /* right half: clicks */
          txt(c, 820, 50, "Website clicks", "font:700 40px Inter;letter-spacing:-0.025em"); sub(c, 822, 104, "People who clicked through", "font-size:26px");
          const k = txt(c, 816, 160, "0", "font:800 120px 'Inter Tight';letter-spacing:-0.045em"); roll(k, 312, W[98], 1.0);
          const gz = gauge(c, 1300, 300, 120); gz.to(0.24, W[99] - 0.02, 1.0);
          const pct = txt(c, 1300 - 80, 338, "", "width:160px;text-align:center;font:800 36px 'Inter Tight';display:flex;justify-content:center"); roll(pct, 24, W[99], 0.8, { suffix: "%", sfx: false });
          sub(c, 1300 - 80, 386, "Click rate", "width:160px;text-align:center;font-size:22px");
          barChart(c, 820, 440, 620, 260, [0.3, 0.42, 0.36, 0.5, 0.46, 0.6, 0.55], W[95] - 0.05, { hero: 6, tHero: W[99], heroVal: 0.95, col: ORANGE });
          ["M", "T", "W", "T", "F", "S", "S"].forEach((d, i) => sub(c, 820 + i * (620 / 7) + 18, 714, d, "font-size:22px"));
          /* the track: start framed on mentions, cross to clicks on "and how many people" */
          cam(W[87], { x: 370, y: 40 }, 0.01);
          cam(W[95] - 0.2, { x: -370, y: 40, ry: -3 }, 1.0);
        }
