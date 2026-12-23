        /* ============ EXAMPLE FILM (replace it): the kit working on the placeholder script, one block per sentence.
           Plan the canvas first: each area far enough from the others that it doesn't peek into their shots.
             area A  the product window     world (0, 0) to (1560, 1300)
             area B  a diagram              around (2400, 700)
             area C  a counter and a rail   around (2400, 2300)
           A real film times things to words (W[i]); this example uses fractions of each sentence so it runs on any script.
           Motion is motion-toolkit (window.AE): AE.keys for anything thrown in (with smear), springs written as 'spring(response,damping)',
           AE.trim / AE.typeOn / AE.count for lines, typing and numbers, AE.tx.* for transitions. The camera calls queue moves that
           99_end.js builds into AE tracks, and the handheld breath carries the holds, so landed things stay still.
           The skill's examples/assistant-shop-pages/ is a whole film to learn from. ============ */
        const at = (k, f) => S0(k) + (S1(k) - S0(k)) * f;
        const APP = appWindow(0, 0), P1 = APP.page();
        camSet(780, 650, 0.68);

        /* 1 · the window arrives, the camera zooms into the sidebar, the new feature's item appears and is clicked */
        {
          /* an AE layer: thrown up into place on kit.land with a felt spring on scale, smeared while it moves fast */
          cutOn(APP.win, 0); AE.keys(tl, APP.win, { y: [[0, 160], [0.8, 0, 'kit.land']], scale: [[0, 0.94], [0.8, 1, 'spring(0.45,0.8)']] }, { smear: { max: 24 } });
          const h = appHello(P1), c = composer(P1, 80, 570, 1040);
          const it = APP.item("New feature", "store", "New"), nw = it.note;
          gsap.set(it, { opacity: 0 }); gsap.set(nw, { opacity: 0 });
          camTo(0.6, 300, 470, 1.3, 0.8);
          appear(it, at(0, 0.35), 0.4, { x: -60 }); popIn(nw, at(0, 0.45), 0.3);
          curShow(at(0, 0.5), 700, 780); curTo(at(0, 0.55), ...APP.itemAt(it), 0.45);
          click(at(0, 0.8), it); tl.to(it, { backgroundColor: "#ececec", duration: 0.15 }, at(0, 0.8));
          curHide(S1(0));
        }
        /* 2 · fly to a diagram: who asks, what answers, what it reads */
        {
          camFly(S0(1) - 0.3, 2400, 800, 0.95, 1.0);
          const a = node(2030, 700, NODE.circle(I.user), "Customer"), b = node(2400, 700, NODE.brand("assets/app-w.svg"), PRODUCT), d = node(2770, 700, NODE.list(["Products", "Prices", "Hours"]), "Your info");
          /* a lead and its reactions: the first node lands, the others answer at uneven offsets; labels just cut on */
          chain([a, b, d], at(1, 0.1), (o, t) => { popIn(o.n, t, 0.42); cutOn(o.l, t + 0.08); }, 3);
          arrow(2140, 700, 2290, 700, at(1, 0.55), { col: "#0d0d0d", w: 5 });
          arrow(2655, 700, 2515, 700, at(1, 0.75), { col: BRAND, w: 6 });
          /* no slow push here: the handheld (CAM_HANDHELD) carries the hold, and the next flight can start on time */
        }
        /* 3 · fly to a counter and a step rail */
        {
          camFly(S0(2) - 0.3, 2400, 2300, 1.0, 1.0);
          const n = txt(WORLD, 1900, 1950, 150, "0", "width:1000px;text-align:center;font-weight:800;letter-spacing:-0.045em;line-height:1");
          countTo(n, 1200000, at(2, 0.05), at(2, 0.5)); cutOn(n, at(2, 0) - 0.1);
          const r = rail(WORLD, 1960, 2250, 880, ["Claim", "Verify", "Add info", "Live"]);
          appear(r.el, at(2, 0.2));
          [0, 1, 2, 3].forEach((k) => r.done(k, at(2, 0.35 + k * 0.15)));
          srcLine(WORLD, 1960, 2420, "Source line under any number · 3 March", at(2, 0.4));
        }
