        /* ---------- feature-news-reel · explainer kit. A white, product-native look. Everything lives on one big
           canvas (WORLD) that the camera flies across. The product's UI is recreated and animated (clicks, typing,
           fields filling in), with diagrams, counters and real "receipts" (headlines, help-center quotes) placed
           on the canvas. The narration is type at the top. The loud engine's ground, comet, HUD and captions are
           switched off. Product-specific UI (a neutral assistant app by default) lives in 00_ui.js. ---------- */

        /* ======== EDIT PER FILM ======== */
        /* SHOW sets how a spoken word is written on screen. {27: "1.2", 28: "", 29: ""} turns "one point two" into "1.2"; "" hides a word. */
        const SHOW = {};
        /* The product's accent colour, taken from its real UI. Sample it from a screenshot;
           don't guess. */
        const BRAND = "#2f80ff", BLUE2 = BRAND;
        /* A soft drifting glow behind everything. Off: drifting glow orbs read as an AI look (motion-kit). */
        const GLOW = false;
        /* The camera's handheld breath in px (motion-toolkit: at most 3). It carries the holds, so landed things can stay still. 0 = off. */
        const CAM_HANDHELD = 2.5;
        /* ================================ */
        /* MOTION: motion-toolkit (window.AE, loaded by build.py) is the motion layer; the kit's helpers below use motion-kit's
           curves (00_motion.js). Rules in references/motion.md. Never a GSAP preset ease or a blur-in. */

        { const st = document.createElement("style"); st.textContent = `
          #root, #f-all { background:#ffffff !important; }
          #c-bg, #c-fx, #f-hud, #f-cap, #f-flash { display:none !important; }
          .blob { position:absolute; border-radius:50%; filter:blur(120px); pointer-events:none; }
          .say { position:absolute; left:100px; top:270px; width:880px; font:600 52px/1.2 Inter, sans-serif; letter-spacing:-0.025em; color:#0d0d0d; }
          .say span { color:#c9c9c9; }
          #world, #world * { box-sizing:border-box; }
          #world { font-family: Inter, sans-serif; color:#0d0d0d; }
          .gw { position:absolute; background:#fff; border-radius:30px; border:1.5px solid #e3e3e3; box-shadow:0 40px 120px rgba(0,0,0,.10), 0 8px 24px rgba(0,0,0,.05); overflow:hidden; }
          .gsb { position:absolute; left:0; top:0; bottom:0; width:360px; background:#f9f9f9; border-right:1.5px solid #ececec; }
          .gi { position:absolute; left:16px; width:328px; height:64px; border-radius:14px; font:500 30px/64px Inter; padding-left:66px; white-space:nowrap; color:#0d0d0d; }
          .gi svg { position:absolute; left:20px; top:16px; }
          .tx { position:absolute; font:500 32px/1.35 Inter; letter-spacing:-0.01em; color:#0d0d0d; }
          .ub { position:absolute; background:#f1f1f1; border-radius:30px; padding:22px 30px; font:500 32px/1.35 Inter; color:#0d0d0d; }
          .btn { position:absolute; border-radius:999px; font:600 30px Inter; display:flex; align-items:center; justify-content:center; white-space:nowrap; }
          .btn.k { background:#0d0d0d; color:#fff; } .btn.o { background:#fff; color:#0d0d0d; border:1.5px solid #d9d9d9; }
          .fld { position:absolute; border:1.5px solid #e1e1e1; border-radius:20px; background:#fff; }
          .lbl { position:absolute; font:600 28px Inter; color:#6b6b6b; white-space:nowrap; }
          .kcard { position:absolute; background:#fff; border:1.5px solid #e6e6e6; border-radius:28px; box-shadow:0 18px 50px rgba(0,0,0,.08); overflow:hidden; }
          .src { position:absolute; font:500 26px Inter; color:#8e8e8e; white-space:nowrap; }
          .mc { position:absolute; border-radius:24px; overflow:hidden; background:#fff; border:1.5px solid #e6e6e6; box-shadow:0 20px 60px rgba(0,0,0,.10); }
          .mc img { position:absolute; left:0; top:0; transform-origin:0 0; max-width:none; }
          .hl { position:absolute; background:#ffe45c; mix-blend-mode:multiply; border-radius:8px; transform-origin:0 50%; }
          .tag { position:absolute; border-radius:12px; font:600 26px Inter; padding:8px 16px; white-space:nowrap; }
        `; document.head.appendChild(st); }
        /* a soft glow in the accent colour drifting behind everything (only when GLOW is true) */
        if (GLOW) { const pl = $("#f-plates"), g1 = mk(pl.parentNode, "blob", `left:520px;top:1300px;width:900px;height:900px;background:${BRAND};opacity:.12`), g2 = mk(pl.parentNode, "blob", `left:-300px;top:-200px;width:800px;height:800px;background:${BRAND};opacity:.07`);
          $("#f-all").insertBefore(g1, pl); $("#f-all").insertBefore(g2, pl);
          tl.fromTo(g1, { x: 0, y: 0 }, { x: -260, y: -180, duration: DUR, ease: EZ.drift }, 0); tl.fromTo(g2, { x: 0, y: 0 }, { x: 200, y: 160, duration: DUR, ease: EZ.drift }, 0); }

        /* ---------- THE CAMERA. WORLD is a 6000 × 6000 canvas. A shot places world point (X, Y) at screen (540, 1100), at scale s.
           At s = 1 the visible world is X ± 540 wide and Y − 500 … Y + 820 tall below the narration. Keep neighbouring areas
           outside that (divided by s) or they peek into the shot. Holds must start after a flight ends. ---------- */
        const VP = mk($("#f-scenes"), "abs", "left:0;top:0;width:1080px;height:1920px;overflow:hidden");
        /* RIG wraps WORLD, so the handheld breath on RIG never fights the camera moves on WORLD */
        const RIG = mk(VP, "abs", "left:0;top:0;width:1080px;height:1920px;transform-origin:540px 1100px");
        const WORLD = mk(RIG, "abs", "left:0;top:0;width:6000px;height:6000px;transform-origin:0 0"); WORLD.id = "world";
        const CX = 540, CY = 1100, CAM = { X: 540, Y: 1100, s: 1 }, CAM0 = { X: 540, Y: 1100, s: 1 };
        const camT = (X, Y, s) => ({ x: CX - X * s, y: CY - Y * s, scale: s });
        /* The camera is built on motion-toolkit. camSet / camTo / camFly / camPush only queue moves; 99_end.js turns them into three AE
           keyframe tracks (X, Y and log zoom, so zooms stay centred and even) driven onto WORLD, plus the handheld breath on RIG.
           Two moves that overlap make the build throw (the runtime check reports it), so a hold starts after the flight ends. */
        const CAMQ = [];
        /* the opening shot (instant). Call it once at the top of the first scene. */
        function camSet(X, Y, s) { Object.assign(CAM0, { X, Y, s }); Object.assign(CAM, { X, Y, s }); gsap.set(WORLD, camT(X, Y, s)); }
        camSet(540, 1100, 1);
        /* how long a camera move takes from how far it goes on screen (heavy weight), when no duration is given */
        const camDur = (a, b) => dur(Math.hypot((b.X - a.X) * b.s, (b.Y - a.Y) * b.s) + Math.abs(Math.log(b.s / a.s)) * 900, 1.35);
        /* glide to a shot nearby (same area): zoom into a sidebar, pan to the next field. Default curve kit.heavy */
        function camTo(t, X, Y, s, d, ease = "kit.heavy") { const a = { ...CAM }, b = { X, Y, s }, D = d ?? camDur(a, b);
          CAMQ.push({ t, d: D, X, Y, s, ease, kind: "move" }); Object.assign(CAM, b); return D; }
        /* fly to a far area: travel on kit.heavy while the lens pulls back to sMid and lands again, so the move reads as travel */
        function camFly(t, X, Y, s, d = 1.0, sMid = 0.42) { CAMQ.push({ t, d, X, Y, s, sMid, kind: "fly" }); Object.assign(CAM, { X, Y, s }); return d; }
        /* a slow push. motion-toolkit: use it early in a hold if at all, never as a creeping push late in a scene; the handheld carries holds */
        const camPush = (t, d, k = 1.05, dx = 0, dy = 0) => camTo(t, CAM.X + dx, CAM.Y + dy, CAM.s * k, d, "kit.drift");
        /* (kept for old scenes) the handheld now runs for the whole film from CAM_HANDHELD; this only acts when that is 0 */
        const camBreathe = (t0, t1, amp = 3, freq = 0.35) => { if (!CAM_HANDHELD) AE.wiggle(tl, RIG, { x: amp, y: amp * 0.7, rotation: amp * 0.03 }, { freq, at: t0, until: t1, seed: 7 }); };
        /* called once by 99_end.js after every scene has queued its moves */
        function camFinish() {
          if (!CAMQ.length) return;   /* a film that builds its own camera skips this */
          const kx = [[0, CAM0.X]], ky = [[0, CAM0.Y]], kl = [[0, Math.log(CAM0.s)]]; let p = CAM0, busy = 0;
          CAMQ.slice().sort((a, b) => a.t - b.t).forEach((c) => {
            if (c.t < busy - 1e-3) throw new Error(`camera moves overlap: one starts at ${c.t.toFixed(2)} s before the last ends at ${busy.toFixed(2)} s`);
            const t0 = Math.max(0.001, c.t), L = Math.log(c.s);
            if (t0 > kx[kx.length - 1][0] + 1e-4) { kx.push([t0, p.X]); ky.push([t0, p.Y]); kl.push([t0, Math.log(p.s)]); }   /* hold until the move starts */
            if (c.kind === "fly") { kx.push([t0 + c.d, c.X, "kit.heavy"]); ky.push([t0 + c.d, c.Y, "kit.heavy"]); kl.push([t0 + c.d * 0.46, Math.log(c.sMid), EZ.flyOut]); kl.push([t0 + c.d, L, EZ.flyIn]); }
            else { kx.push([t0 + c.d, c.X, c.ease]); ky.push([t0 + c.d, c.Y, c.ease]); kl.push([t0 + c.d, L, c.ease]); }
            busy = t0 + c.d; p = c; });
          const fx = AE.track(kx), fy = AE.track(ky), fl = AE.track(kl);
          AE.drive(tl, 0, DUR, (t) => gsap.set(WORLD, camT(fx(t), fy(t), Math.exp(fl(t)))));
          if (CAM_HANDHELD) AE.wiggle(tl, RIG, { x: CAM_HANDHELD, y: CAM_HANDHELD * 0.8, rotation: 0.05 }, { freq: 0.45, at: 0, until: DUR, seed: 11 }); }
        /* a white wash under the narration so the canvas never fights the text */
        mk($("#f-scenes"), "abs", "left:0;top:0;width:1080px;height:640px;background:linear-gradient(180deg,#fff 0%,#fff 78%,rgba(255,255,255,0) 100%)");

        /* ---------- NARRATION AS TYPE: one sentence at a time, each word going from grey to black as it is said.
           The sentence cuts on and cuts off (motion-kit: supporting text cuts; blur-in type is the AI tell). ---------- */
        function say(a, z, tIn, tOut) {
          const b = mk($("#f-scenes"), "say");
          for (let i = a; i <= z; i++) { const tx = SHOW[i] != null ? SHOW[i] : TX[i]; if (!tx) continue; const sp = document.createElement("span"); sp.textContent = tx + " "; b.appendChild(sp); tl.to(sp, { color: "#0d0d0d", duration: FR(5), ease: "none" }, Math.max(0, W[i] - 0.05)); }
          cutOn(b, tIn);
          if (tOut != null) cutOff(b, tOut);
          return b;
        }
        /* script lines are joined into sentences until a line ends in . ? or ! (four lines of type fit, so split long sentences in script.txt) */
        const SENTENCES = (() => { const out = []; let a = null; LINES.forEach(([f, l]) => { if (a == null) a = f; if (/[.?!]["”']?$/.test(TX[l])) { out.push([a, l]); a = null; } }); if (a != null) out.push([a, LINES[LINES.length - 1][1]]); return out; })();
        SENTENCES.forEach(([a, z], k, arr) => { const nx = arr[k + 1]; say(a, z, Math.max(0, W[a] - 0.18), nx ? W[nx[0]] - 0.2 : null); });
        /* the start / end time of sentence k */
        const S0 = (k) => W[SENTENCES[Math.min(k, SENTENCES.length - 1)][0]], S1 = (k) => WE[SENTENCES[Math.min(k, SENTENCES.length - 1)][1]];

        /* ---------- APPEARING, LEAVING, TYPING, COUNTING ---------- */
        /* appear: an object (card, window, tile, chip) arrives: hidden until t, then travels in from `from` (y, x, scale) on
           kit.land. Opacity snaps on in 5 frames instead of fading. Duration comes from the distance unless d is given.
           Supporting TEXT should not use this: cutOn it (or typeOn written text). Always use a helper so nothing shows early. */
        function appear(el, t, d, from = { y: 36 }, weight = 1) { const dist = Math.hypot(from.x || 0, from.y || 0) + (from.scale != null ? Math.abs(1 - from.scale) * 500 : 0);
          const D = d ?? dur(Math.max(dist, 24), weight); gsap.set(el, { opacity: 0 });
          tl.fromTo(el, { opacity: 0 }, { opacity: 1, duration: Math.min(FR(5), D), ease: "none", immediateRender: false }, t);
          tl.fromTo(el, { x: 0, y: 0, scale: 1, ...from }, { x: 0, y: 0, scale: 1, duration: D, ease: EZ.land, immediateRender: false }, t); return el; }
        /* leaving is quicker than arriving and accelerates out (kit.leave). Or just cutOff(el, t), or let the camera carry it off */
        const vanish = (el, t, d = 0.16) => tl.to(el, { opacity: 0, duration: d, ease: EZ.leave }, t);
        /* pop(el, t) is the engine's back.out scale-in: use popIn(el, t) (a spring) instead */
        function pulse(el, t, k = 1.15) { const sp = spring({ response: 0.3, damping: 0.62 });
          tl.fromTo(el, { scale: 1 }, { scale: k, duration: FR(7), ease: EZ.wind, immediateRender: false }, t); tl.fromTo(el, { scale: k }, { scale: 1, duration: sp.duration, ease: sp.ease, immediateRender: false }, t + FR(7)); }
        function press(el, t) { const sp = spring({ response: 0.24, damping: 0.7 });
          tl.fromTo(el, { scale: 1 }, { scale: 0.88, duration: FR(5), ease: EZ.wind, immediateRender: false }, t); tl.fromTo(el, { scale: 0.88 }, { scale: 1, duration: sp.duration, ease: sp.ease, immediateRender: false }, t + FR(5)); }
        /* a label slammed on from big (kit.heavy): "Not claimed", "Approved". Opacity cuts on, no fade */
        function stamp(el, t, from = 1.8) { cutOn(el, t); tl.fromTo(el, { scale: from }, { scale: 1, duration: FR(20), ease: EZ.heavy, immediateRender: false }, t); return el; }
        /* light up a row or field in the accent while it is said, then let it go back */
        function lightUp(el, t, tOff, rest = { borderColor: "#e1e1e1", backgroundColor: "#ffffff" }) { tl.to(el, { borderColor: BRAND, backgroundColor: "#f3f8ff", duration: FR(9), ease: EZ.whip }, t); if (tOff != null) tl.to(el, { ...rest, duration: FR(9), ease: EZ.leave }, tOff); }
        /* type text into an element, wrapping on whole words */
        function typeWrap(el, text, t0, dur) { const n = text.length; let k = 0; const out = [];
          text.split(" ").forEach((wd, wi) => { if (wi) { el.appendChild(document.createTextNode(" ")); k++; } const ws = document.createElement("span"); ws.style.whiteSpace = "nowrap"; el.appendChild(ws);
            for (const ch of wd) { const sp = document.createElement("span"); sp.textContent = ch; sp.style.opacity = "0"; ws.appendChild(sp); tl.set(sp, { opacity: 1 }, t0 + (dur * k) / n); out.push(sp); k++; } });
          return out; }
        /* thrown in with motion-toolkit: cuts on, then travels on kit.land (one track per axis). o: x, y, d, w (weight), rot, scale,
           spring, smear ({ max: 24 } blurs it while it is fast). Use it for the few fast movers; appear() for the rest */
        function landIn(el, t, o = {}) { const y = o.y ?? 40, x = o.x ?? 0, D = o.d ?? dur(Math.hypot(x, y) + 24, o.w || 1), k = {};
          cutOn(el, t); if (y) k.y = [[t, y], [t + D, 0, "kit.land"]]; if (x) k.x = [[t, x], [t + D, 0, "kit.land"]];
          if (o.rot) k.rotation = [[t, o.rot], [t + D * 1.1, 0, "kit.land"]];
          if (o.scale) k.scale = [[t, o.scale], [t + (o.sd || 0.55), 1, o.spring || "spring(0.42,0.75)"]];
          AE.keys(tl, el, k, o.smear ? { smear: o.smear } : undefined); return el; }
        /* a round status mark: a grey ring that fills green on a spring and draws its tick (AE.trim) when you call .done(t) */
        function tickMark(p, x, y, s = 36) { const e = mk(p, "abs", `left:${x}px;top:${y}px;width:${s}px;height:${s}px`,
            `<svg viewBox="0 0 40 40" width="${s}" height="${s}" style="overflow:visible"><circle cx="20" cy="20" r="17" style="fill:none;stroke:#c9c7bf;stroke-width:2.5"/><circle class="tf" cx="20" cy="20" r="19" style="fill:#16a34a;stroke:none;transform-origin:20px 20px"/><path class="tp" d="M11.5 20.5l6 6 11-12.5" style="fill:none;stroke:#fff;stroke-width:4;stroke-linecap:round;stroke-linejoin:round"/></svg>`);
          const f = e.querySelector(".tf"), q = e.querySelector(".tp"); gsap.set([f, q], { autoAlpha: 0 });
          return { el: e, done(t) { cutOn(f, t); AE.keys(tl, f, { scale: [[t, 0.3], [t + 0.42, 1, "spring(0.36,0.7)"]] }); cutOn(q, t + 0.06); AE.trim(tl, q, t + 0.06, 0.26, { end: [0, 1], ease: "kit.land" }); } }; }
        /* text already in the element, typed with a person's uneven rhythm between t0 and t1 (AE.typeOn). o: seed, caret */
        const typeIn = (el, t0, t1, o = {}) => AE.typeOn(tl, el, t0, { cps: el.textContent.length / Math.max(0.25, t1 - t0), jitter: 0.35, seed: o.seed || 3, caret: !!o.caret, caretUntil: t1 + 0.5 });
        /* a number running up from 0 to n between t0 and t1 (kit.land: races, then settles on the number) */
        function countTo(el, n, t0, t1, fmt = (v) => Math.round(v).toLocaleString("en-US"), ease = EZ.land) { el.textContent = fmt(0); ticks.push((T) => { if (T < t0 - 0.5 || T > t1 + 40) return; el.textContent = fmt(n * ease(clamp((T - t0) / (t1 - t0)))); }); }

        /* ---------- LINES AND ARROWS (drawn on). Use inline style: the engine's svg CSS overrides stroke attributes. ---------- */
        function drawPath(p, d, t, dur = 0.5, o = {}) { const s = svg(p, 0, 0, 10, 10, `<path d="${d}" style="fill:none;stroke:${o.col || "#0d0d0d"};stroke-width:${o.w || 4};stroke-linecap:round;stroke-linejoin:round;${o.dash ? `stroke-dasharray:${o.dash};` : ""}"/>`);
          s.style.position = "absolute"; s.style.left = "0px"; s.style.top = "0px"; s.style.overflow = "visible";
          const path = s.querySelector("path"); if (o.dash) { gsap.set(s, { opacity: 0 }); tl.to(s, { opacity: 1, duration: dur, ease: "none" }, t); } else stroke(path, t, dur, o.ease || EZ.draw); return s; }
        /* wire: a path in world coords */
        const wire = (d, t, dur = 0.5, o = {}) => drawPath(WORLD, d, t, dur, o);
        /* an arrow from (x1, y1) to (x2, y2), in world coords (or o.p's coords) */
        function arrow(x1, y1, x2, y2, t, o = {}) { const a = Math.atan2(y2 - y1, x2 - x1), h = o.head || 24, sp = 0.5, dur = o.dur || 0.35, p = o.p || WORLD;
          const p1 = [x2 - h * Math.cos(a - sp), y2 - h * Math.sin(a - sp)], p2 = [x2 - h * Math.cos(a + sp), y2 - h * Math.sin(a + sp)];
          drawPath(p, `M${x1},${y1} L${x2},${y2}`, t, dur, o); return drawPath(p, `M${p1[0]},${p1[1]} L${x2},${y2} L${p2[0]},${p2[1]}`, t + dur - 0.05, 0.15, o); }

        /* ---------- REAL IMAGES (receipts: headlines, help-center quotes, press images) ---------- */
        const R = "assets/real/";
        const img = (p, src, x, y, w, h, css = "") => mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;overflow:hidden;${css}`, `<img src="${src}" style="width:100%;height:100%;object-fit:cover;display:block"/>`);
        /* a rounded card showing region [rx, ry, rw, rh] of an image, in the image's own pixels (keep rw / rh = w / h) */
        function imgCard(p, src, natW, x, y, w, h, reg) {
          const c = mk(p, "mc", `left:${x}px;top:${y}px;width:${w}px;height:${h}px`), im = document.createElement("img"); im.src = src; im.style.width = natW + "px"; c.appendChild(im);
          c.im = im; c.at = (r) => ({ scale: w / r[2], x: -r[0] * (w / r[2]), y: -r[1] * (w / r[2]) }); gsap.set(im, c.at(reg)); return c; }
        const goTo = (c, reg, t, d = 0.9, ease = EZ.heavy) => tl.to(c.im, { ...c.at(reg), duration: d, ease }, t);
        const drift = (c, reg, t, d) => tl.to(c.im, { ...c.at(reg), duration: d, ease: EZ.drift }, t);
        /* a highlighter stroke over a line of an imgCard, in image pixels (follows goTo zooms) */
        function hilite(c, x, y, w, h, t) { const e = mk(c, "hl");
          ticks.push(() => { const s = gsap.getProperty(c.im, "scaleX"), tx = gsap.getProperty(c.im, "x"), ty = gsap.getProperty(c.im, "y"); e.style.left = tx + x * s + "px"; e.style.top = ty + y * s + "px"; e.style.width = w * s + "px"; e.style.height = h * s + "px"; });
          gsap.set(e, { scaleX: 0, opacity: 0.85 }); wipeOn(e, t, { duration: FR(20) }); return e; }
        /* the small grey source line under a receipt, sentence case: "The Daily Byte · 3 March". Supporting text: it cuts on */
        const srcLine = (p, x, y, text, t, css = "") => cutOn(mk(p, "src", `left:${x}px;top:${y}px;${css}`, text), t);
        /* a footage plate (src/plates.json) moved onto the canvas, so it travels with the camera like everything else */
        function vidCard(id, p, x, y, w, h, t) { const v = plate(id); p.appendChild(v); put(v, x, y, w, h, 24); gsap.set(v, { position: "absolute", border: "1.5px solid #e6e6e6", boxShadow: "0 20px 60px rgba(0,0,0,.10)" }); appear(v, t, 0.45, { y: 40 }); return v; }

        /* ---------- ICONS (24-unit line icons) ---------- */
        const ic = (d, s = 32, col = "#0d0d0d", sw = 2) => `<svg viewBox="0 0 24 24" width="${s}" height="${s}" fill="none" stroke="${col}" stroke-width="${sw}" stroke-linecap="round" stroke-linejoin="round" style="stroke:${col};stroke-width:${sw}">${d}</svg>`;
        const I = {
          pen: '<path d="M4 20h4L19 9l-4-4L4 16z"/>', search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>', book: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2z"/><path d="M4 19V5"/>',
          code: '<path d="M8 8l-4 4 4 4M16 8l4 4-4 4"/>', grid: '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><rect x="14" y="14" width="6" height="6" rx="1"/>',
          store: '<path d="M4 9l1.5-5h13L20 9"/><path d="M4 9h16v11H4z"/><path d="M9 20v-6h6v6"/>', phone: '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
          mail: '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 6.5l8.5 6.5 8.5-6.5"/>', globe: '<circle cx="12" cy="12" r="9.5"/><path d="M2.5 12h19M12 2.5c3 3.2 3 15.8 0 19M12 2.5c-3 3.2-3 15.8 0 19"/>',
          up: '<path d="M12 19V5M5.5 11.5L12 5l6.5 6.5"/>', plus: '<path d="M12 5v14M5 12h14"/>', file: '<path d="M6 3h8l4 4v14H6z"/><path d="M14 3v4h4"/>', upload: '<path d="M12 16V4M7 9l5-5 5 5"/><path d="M4 16v4h16v-4"/>',
          user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>', page: '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M8 8h8M8 12h8M8 16h5"/>',
          check: '<path d="M5 12.5l4.5 4.5L19 7.5"/>', x: '<path d="M6 6l12 12M18 6L6 18"/>', bot: '<rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 8V4M9 13h.01M15 13h.01"/>',
          id: '<rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="9" cy="11" r="2.5"/><path d="M5.5 16.5c.8-1.8 2-2.5 3.5-2.5s2.7.7 3.5 2.5M14.5 10h4M14.5 13h3"/>',
          chat: '<path d="M4 5h16v11H9l-5 4z"/>', cart: '<path d="M3 4h2.5l2.2 11h10.6L20 8H6.4"/><circle cx="9" cy="19.5" r="1.3"/><circle cx="17" cy="19.5" r="1.3"/>',
          star: '<path d="M12 3.5l2.6 5.3 5.9.9-4.3 4.1 1 5.8-5.2-2.7-5.2 2.7 1-5.8L3.5 9.7l5.9-.9z"/>', lock: '<rect x="5" y="11" width="14" height="10" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3"/>',
          link: '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
          bolt: '<path d="M13 2.5L5 13.5h6l-1 8 8-11h-6z"/>', cal: '<rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/>',
          chart: '<path d="M4 20V4M4 20h16"/><path d="M8 16l4-5 3 3 5-7"/>', clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>', gear: '<circle cx="12" cy="12" r="3"/><path d="M12 2.5v3M12 18.5v3M2.5 12h3M18.5 12h3M5.3 5.3l2.1 2.1M16.6 16.6l2.1 2.1M5.3 18.7l2.1-2.1M16.6 7.4l2.1-2.1"/>',
        };
        const BADGE = (s, col = BRAND) => `<svg viewBox="0 0 100 100" width="${s}" height="${s}"><path style="fill:${col};stroke:none" d="M50 4l11 8 13-2 5 12 12 6-2 13 7 11-7 11 2 13-12 6-5 12-13-2-11 8-11-8-13 2-5-12-12-6 2-13-7-11 7-11-2-13 12-6 5-12 13 2z"/><path d="M31 51l13 13 26-28" style="fill:none;stroke:#fff;stroke-width:9;stroke-linecap:round;stroke-linejoin:round"/></svg>`;
        const TICK = (s, col = "#16a34a") => `<svg viewBox="0 0 40 40" width="${s}" height="${s}"><circle cx="20" cy="20" r="19" style="fill:${col};stroke:none"/><path d="M11 20.5l6 6 12-13" style="fill:none;stroke:#fff;stroke-width:4.2;stroke-linecap:round;stroke-linejoin:round"/></svg>`;
        const CROSS = (s, col = "#ef4444") => `<svg viewBox="0 0 40 40" width="${s}" height="${s}"><circle cx="20" cy="20" r="19" style="fill:${col};stroke:none"/><path d="M13 13l14 14M27 13L13 27" style="fill:none;stroke:#fff;stroke-width:4.2;stroke-linecap:round"/></svg>`;

        /* ---------- THE CURSOR (a blue pointer), in world coords ---------- */
        const CUR = mk(WORLD, "abs", "left:0;top:0;width:64px;height:64px;z-index:50;transform-origin:8px 6px", `<svg viewBox="0 0 32 32" width="64" height="64"><path d="M6 4l20 9-8.5 2.5L14 24z" style="fill:${BRAND};stroke:#fff;stroke-width:2.4;stroke-linejoin:round"/></svg>`);
        const CP = { X: 0, Y: 0 }; gsap.set(CUR, { x: 0, y: 0, opacity: 0 });
        /* the pointer travels on an arc like a hand: x and y on different curves (motion-kit arc). d from distance if not given */
        const CURY = MK.bez(0.3, 0, 0.2, 1);
        function curTo(t, X, Y, d) { const D = d ?? dur(Math.hypot(X - CP.X, Y - CP.Y), 0.8);
          tl.fromTo(CUR, { x: CP.X }, { x: X, duration: D, ease: EZ.land, immediateRender: false }, t); tl.fromTo(CUR, { y: CP.Y }, { y: Y, duration: D, ease: CURY, immediateRender: false }, t); Object.assign(CP, { X, Y }); return D; }
        const curShow = (t, X, Y) => { tl.set(CUR, { x: X, y: Y }, t - 0.01); tl.to(CUR, { opacity: 1, duration: FR(5), ease: "none" }, t); Object.assign(CP, { X, Y }); };
        const curHide = (t) => tl.to(CUR, { opacity: 0, duration: FR(6), ease: EZ.leave }, t);
        /* a click: the pointer dips, a ring spreads (kit.reveal), the target presses in and springs back */
        function click(t, target) { const sp = spring({ response: 0.22, damping: 0.75 });
          tl.fromTo(CUR, { scale: 1 }, { scale: 0.82, duration: FR(4), ease: EZ.wind, immediateRender: false }, t); tl.fromTo(CUR, { scale: 0.82 }, { scale: 1, duration: sp.duration, ease: sp.ease, immediateRender: false }, t + FR(4));
          const r = mk(WORLD, "abs", `left:${CP.X - 30}px;top:${CP.Y - 30}px;width:60px;height:60px;border-radius:50%;border:4px solid ${BRAND};z-index:49`); gsap.set(r, { opacity: 0 });
          tl.fromTo(r, { scale: 0.3 }, { scale: 1.6, duration: FR(30), ease: EZ.reveal, immediateRender: false }, t); tl.fromTo(r, { opacity: 0.9 }, { opacity: 0, duration: FR(30), ease: EZ.drift, immediateRender: false }, t);
          if (target) press(target, t); }

        /* ---------- BASIC UI PIECES (any product) ---------- */
        const cardEl = (p, x, y, w, h, css = "") => mk(p, "kcard", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;${css}`);
        const txt = (p, x, y, s, html, css = "") => mk(p, "tx", `left:${x}px;top:${y}px;font-size:${s}px;${css}`, html);
        const btn = (p, x, y, w, h, label, kind = "k", css = "") => mk(p, "btn " + kind, `left:${x}px;top:${y}px;width:${w}px;height:${h}px;${css}`, label);
        const fld = (p, x, y, w, h, css = "") => mk(p, "fld", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;${css}`);
        const lbl = (p, x, y, text, css = "") => mk(p, "lbl", `left:${x}px;top:${y}px;${css}`, text);
        const tag = (p, x, y, text, css = "") => mk(p, "tag", `left:${x}px;top:${y}px;background:#f1f1f1;color:#6b6b6b;${css}`, text);
        /* a dimmed backdrop + a modal card inside parent p; returns {md, dim}; close with closeModal(m, t) */
        function modal(p, x, y, w, h, t, dimRect = [0, 0, 1200, 1300]) { const [dx, dy, dw, dh] = dimRect;
          const dim = mk(p, "abs", `left:${dx}px;top:${dy}px;width:${dw}px;height:${dh}px;background:rgba(0,0,0,.18)`); gsap.set(dim, { opacity: 0 }); tl.to(dim, { opacity: 1, duration: FR(14), ease: EZ.ui }, t - 0.05);
          const md = cardEl(p, x, y, w, h, "border-radius:36px;box-shadow:0 40px 120px rgba(0,0,0,.25)"); gsap.set(md, { opacity: 0 });
          tl.to(md, { opacity: 1, duration: FR(5), ease: "none" }, t); tl.fromTo(md, { y: 70, scale: 0.96 }, { y: 0, scale: 1, duration: dur(70, 1.15), ease: EZ.ui, immediateRender: false }, t); return { md, dim }; }
        /* the modal leaves faster than it came, accelerating (m3 emphasized accelerate) */
        const closeModal = (m, t) => { tl.to(m.md, { y: 40, opacity: 0, duration: FR(12), ease: EZ.uiOut }, t); tl.to(m.dim, { opacity: 0, duration: FR(12), ease: EZ.uiOut }, t); };
        /* a phone frame; put the app's screen inside the returned element (500 × 900 by default) */
        const phone = (p, x, y, w = 500, h = 900) => mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border-radius:60px;background:#fff;border:1.5px solid #dcdcdc;box-shadow:0 40px 100px rgba(0,0,0,.14);overflow:hidden`);

        /* ---------- EXPLAINER COMPONENTS ---------- */
        /* a step rail: numbered circles on a line that fill in as each step is done. rail(...).done(k, t) */
        function rail(p, x, y, w, names) { const g = mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:110px`), n = names.length, gap = (w - 48) / (n - 1), nodes = [];
          mk(g, "abs", `left:24px;top:22px;width:${w - 48}px;height:4px;background:#e6e6e6;border-radius:2px`);
          const fill = mk(g, "abs", `left:24px;top:22px;width:${w - 48}px;height:4px;background:${BRAND};border-radius:2px;transform-origin:0 50%`); gsap.set(fill, { scaleX: 0 });
          names.forEach((nm, k) => { const cx = k * gap; const c = mk(g, "abs", `left:${cx}px;top:0;width:48px;height:48px;border-radius:50%;border:3px solid #d0d0d0;background:#fff;font:600 24px/42px Inter;color:#8e8e8e;text-align:center`, String(k + 1));
            const l = lbl(g, cx - 40, 62, nm, "width:128px;text-align:center;font-size:24px"); nodes.push({ c, l }); });
          const sp = spring({ response: 0.3, damping: 0.7 });
          return { el: g, done(k, t) { const { c, l } = nodes[k]; tl.to(c, { backgroundColor: BRAND, borderColor: BRAND, color: "#fff", duration: FR(8), ease: EZ.whip }, t); tl.set(c, { innerHTML: ic(I.check, 30, "#fff", 3), paddingTop: "6px" }, t);
            tl.to(l, { color: "#0d0d0d", duration: FR(8), ease: EZ.whip }, t + FR(4)); tl.to(fill, { scaleX: Math.min(1, k / (n - 1)), duration: dur(gap, 1), ease: EZ.heavy }, t - FR(6)); tl.fromTo(c, { scale: 1.3 }, { scale: 1, duration: sp.duration, ease: sp.ease, immediateRender: false }, t); } }; }
        /* a diagram node centred on (x, y) in world coords with a label under it; NODE.* make the inside */
        function node(x, y, html, label, size = 210) { const n = mk(WORLD, "abs", `left:${x - size / 2}px;top:${y - size / 2}px;width:${size}px;height:${size}px`, html); const l = txt(WORLD, x - 160, y + size / 2 + 16, 30, label, "width:320px;text-align:center;font-weight:600"); return { n, l }; }
        const NODE = {
          circle: (icon, s = 210) => `<div style="width:${s}px;height:${s}px;border-radius:50%;background:#f1f1f1;display:flex;align-items:center;justify-content:center">${ic(icon, s * 0.46, "#3a3a3a", 1.8)}</div>`,
          brand: (src, s = 210) => `<div style="width:${s}px;height:${s}px;border-radius:${s / 4}px;background:${BRAND};display:flex;align-items:center;justify-content:center;box-shadow:0 20px 50px rgba(0,0,0,.18)"><img src="${src}" style="width:${s * 0.56}px;height:${s * 0.56}px;border-radius:${s / 7}px"/></div>`,
          list: (items, s = 210) => `<div style="width:${s}px;height:${s}px;border-radius:36px;background:#fff;border:1.5px solid #e3e3e3;box-shadow:0 14px 40px rgba(0,0,0,.08);padding:30px 26px;font:600 26px/${(s - 60) / items.length}px Inter">${items.map((t) => `<div>${t}</div>`).join("")}</div>`,
        };
        /* a stat tile with a label and a number that counts up at t */
        function statTile(p, x, y, w, h, label, n, t, d = 0.75, fmt) { const c = cardEl(p, x, y, w, h, "box-shadow:none"); lbl(c, 26, 24, label, "font-size:26px");
          const v = txt(c, 24, 74, 60, "0", "font-weight:700;letter-spacing:-0.03em"); countTo(v, n, t - 0.05, t + d, fmt); tl.fromTo(c, { borderColor: "#e6e6e6" }, { borderColor: BRAND, duration: 0.15, yoyo: true, repeat: 1, immediateRender: false }, t); return c; }
        /* a line chart drawn left to right over t0 → t1; vals are any numbers, scaled to the box */
        function lineChart(p, x, y, w, h, vals, t0, t1, col = BRAND) { const lo = Math.min(...vals), hi = Math.max(...vals), k = vals.length - 1;
          const d = "M" + vals.map((v, i) => `${x + (w * i) / k},${y + h - ((v - lo) / (hi - lo || 1)) * h}`).join(" L"); return drawPath(p, d, t0, t1 - t0, { col, w: 5 }); }
        /* a donut filling segment by segment: segs = [[fraction, colour], ...] */
        function donut(p, x, y, size, segs, t, spread = 2) { const r = size * 0.35, C = 2 * Math.PI * r, sw = size * 0.22, c0 = size / 2; let acc = 0;
          const ds = svg(p, x, y, size, size, ""); ds.style.position = "absolute";
          segs.forEach(([f, col], k) => { const c = document.createElementNS("http://www.w3.org/2000/svg", "circle"); c.setAttribute("cx", c0); c.setAttribute("cy", c0); c.setAttribute("r", r); c.setAttribute("transform", `rotate(-90 ${c0} ${c0})`);
            const st = (len) => `fill:none;stroke:${col};stroke-width:${sw};stroke-linecap:butt;stroke-dasharray:${len} ${C};stroke-dashoffset:${-acc * C}`;
            c.setAttribute("style", st(0)); ds.appendChild(c); tl.to(c, { attr: { style: st(Math.max(0, f * C - 3)) }, duration: dur(f * C, 0.9), ease: EZ.heavy }, t + react(k, spread)); acc += f; });
          return ds; }
        /* a grid of dots filling in diagonally (a crowd, a share of people); every nth dot in the accent */
        function dots(p, x, y, cols, rows, t, gap = 56, every = 5, size = 30) { for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
          const d = mk(p, "abs", `left:${x + c * gap}px;top:${y + r * gap}px;width:${size}px;height:${size}px;border-radius:50%;background:#e6e6e6`);
          tl.to(d, { backgroundColor: (r * cols + c) % every === 0 ? BRAND : "#0d0d0d", duration: FR(8), ease: EZ.whip }, t + (c + r) * FR(3)); } }   /* a fast wave across many small items is fine (not a stagger) */
        /* a calendar tile: dateTile(p, x, y, "NOV", "10", "2026", t) */
        function dateTile(p, x, y, mon, day, year, t) { const dt = cardEl(p, x, y, 400, 420, "border-radius:36px");
          mk(dt, "abs", "left:0;top:0;width:400px;height:110px;background:#ef4444;font:700 54px/110px Inter;color:#fff;text-align:center;letter-spacing:.04em", mon);
          txt(dt, 0, 120, 210, day, "width:400px;text-align:center;font-weight:700;letter-spacing:-0.04em;line-height:1.1"); txt(dt, 0, 356, 34, year, "width:400px;text-align:center;color:#6b6b6b");
          popIn(dt, t, 0.42, 0.5, 0.8); return dt; }
        /* a checklist card: rows [[label, value], ...] ticking at times[k] */
        function checklist(p, x, y, w, rows, times, rowH = 94) { const g = mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${rows.length * rowH}px`);
          rows.forEach(([a, b], k) => { const r = mk(g, "abs", `left:0;top:${k * rowH}px;width:${w}px;height:${rowH - 10}px;border-top:1.5px solid #eeeeee`);
            txt(r, 0, 22, 32, a, "font-weight:600"); if (b) txt(r, Math.round(w * 0.3), 22, 30, b, "color:#6b6b6b;white-space:nowrap"); const tk = mk(r, "abs", "right:0;top:16px", TICK(50)); popIn(tk, times[k] - 0.05, 0.3); });
          return g; }
