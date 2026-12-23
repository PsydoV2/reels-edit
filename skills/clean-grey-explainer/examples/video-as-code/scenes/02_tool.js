        /* ===== words 16-28: "The tool behind it is called HyperFrames, and it's free and open source." =====
           The HyperFrames mark, a connector down to its name pill, then two branches: $0 and GitHub. */
        {
          const t0 = W[16] - 0.14, tp = W[29] - 0.14, s = scene("tool", t0, tp + 0.8), g = grp(s);
          const hf = circ(g, CX, 380, 250, img(LG("hyperframes.svg"), 150));
          pop(hf, W[16] - 0.06);
          wire(g, `M${CX} 507 V 640`, W[20] - 0.05, 0.3);
          const pill = bx(g, CX, 706, 660, 132, `background:#fff;border-radius:66px;box-shadow:${SH};${flexc};gap:22px;font-weight:800;font-size:60px;letter-spacing:-0.03em;color:#1f1f1f`, `${img(LG("hyperframes.svg"), 74)}<span>HYPERFRAMES</span>`);
          pop(pill, W[22] - 0.1, { from: 0.5 });
          say([[16, 17, 18, 19, 20, 21], [[22, "B"]]]);
          /* free / open source */
          wire(g, `M${CX} 773 V 840 H 300 V 900`, W[24] - 0.05, 0.4);
          const free = bx(g, 300, 975, 240, 140, `background:#fff;border-radius:28px;box-shadow:${SH};${flexc};font-weight:800;font-size:72px;letter-spacing:-0.03em;color:#1f1f1f`, "$0");
          pop(free, W[25] - 0.08);
          wire(g, `M${CX} 840 H 780 V 900`, W[26] - 0.05, 0.3);
          const gh = circ(g, 780, 980, 160, img(LG("github.svg"), 96));
          pop(gh, W[27] - 0.08);
          const lic = chip(g, 780, 1108, "Apache-2.0", "font-size:30px;padding:9px 20px;color:#555");
          pop(lic, W[28]);
          say([[23, 24, [25, "b"]], [26, [27, "b"], [28, "b"]]]);
          drift(g, t0, tp, 1, 1.03);
          /* "Here's how it works": the camera pans up and away */
          tl.to(g, { y: -1150, duration: 0.6, ease: "power3.in" }, tp);
          tl.to(g, { opacity: 0, filter: "blur(10px)", duration: 0.3, ease: "none" }, tp + 0.3);
        }

        /* ===== words 29-32: "Here's how it works." ===== a turning gear among question marks on a dot grid */
        {
          const t0 = W[29] - 0.14, tq = W[33] - 0.14, s = scene("how", t0, tq + 0.6);
          ground(t0, 1, 0, 0.5);
          const gear = bx(s, CX, 720, 260, 260, "filter:drop-shadow(14px 22px 18px rgba(0,0,0,.22))",
            `<svg width="260" height="260" viewBox="0 0 100 100"><g fill="#2b2b2b">${[0, 45, 90, 135, 180, 225, 270, 315].map((a) => `<rect x="43" y="2" width="14" height="20" rx="3" transform="rotate(${a} 50 50)"/>`).join("")}<circle cx="50" cy="50" r="33"/></g><circle cx="50" cy="50" r="13" fill="#e5e5e5"/></svg>`);
          pop(gear, W[30] - 0.1, { from: 0.2 });
          spin(gear, W[30], tq + 0.4, 160);
          const qs = [[290, 520, -16, 140], [800, 450, 14, 120], [330, 950, 10, 110], [780, 990, -12, 160]].map(([x, y, r, f], k) => {
            const q = bx(s, x, y, f, f * 1.25, `${flexc};font-weight:800;font-size:${f}px;color:#2b2b2b;text-shadow:8px 14px 18px rgba(0,0,0,.18)`, "?");
            gsap.set(q, { rotation: r }); pop(q, W[29] + k * 0.13, { from: 0 }); return q; });
          say([[29, [30, "B"], 31, 32]]);
          [gear, ...qs].forEach((e, k) => out(e, tq + k * 0.025));
          ground(tq, 0, 1, 0.5);
        }
