        /* ===== words 33-71: the web page, then how HyperFrames turns it into a video =====
           One stage: the mascot drops in, a browser rises playing this very film, its word / card / icon get marked,
           a keyframe track runs; then HyperFrames hooks in above, frames peel off into a strip, and the strip
           collapses into an MP4. The camera pans down the chain. */
        {
          const t0 = W[33] - 0.14, tX = W[72] - 0.14, s = scene("page", t0, tX + 0.7), g = grp(s);
          const BW = 560, BH = 62 + 996, BY = 652, K = BW / 1080;     /* the browser shows the 1080 x 1920 film at scale K */
          const b = browser(g, CX, BY, BW, BH, "");
          const page = vid(b.content, "selfA", 0, 0, BW, 996, 0, { at: W[37] - 0.14, from: 5.5 });   /* the draft from 5.5 s: the dashed marks land on its icon, card and words */
          rise(b.el, W[37] - 0.12, { y: 1000, d: 0.8 });
          typeInto(b.urlEl, "index.html", W[40] - 0.04, 0.45);
          const cl = clawd(g, CX, 600, 340);
          pop(cl, W[33] - 0.08, { from: 0.2 });
          tl.to(cl, { x: 250, y: -470, scale: 0.5, duration: 0.6, ease: "power3.inOut" }, W[37] - 0.14);
          say([[[33, "b"], 34], [35, 36, [37, "b"]], [38, 39, [40, "b"], [41, "b"]]]);

          /* every word, every card, every icon: marked on the frame that is playing */
          const marks = [["word", 70, 660, 420, 132, W[43]], ["card", 100, 322, 360, 90, W[45]], ["icon", 205, 120, 150, 150, W[47]]].map(([lab, x, y, w, h, t]) => {
            const m = mk(b.content, "abs", `left:${x}px;top:${y}px;width:${w}px;height:${h}px;border:4px dashed #f26a1b;border-radius:12px`);
            const c = mk(m, "abs", `left:-4px;top:-46px;background:#f26a1b;color:#fff;font:700 26px Inter;padding:6px 14px;border-radius:10px;white-space:nowrap`, lab);
            pop(m, t - 0.08, { from: 0.6, sfx: "scribble", gain: -6 }); return m; });
          say([[[42, "", "Every"], [43, "b"]], [[44, "", "Every"], [45, "b"]], [[46, "", "Every"], [47, "b"]]], { x: 400, bullet: "spark" });
          marks.forEach((m, k) => out(m, W[48] + 0.25 + k * 0.05, { scale: 1.05, blur: 6 }));

          /* "and exactly when it moves": a keyframe track with a playhead */
          const kt = bx(g, CX, 1108, 680, 120, `background:#fff;border-radius:60px;box-shadow:${SH}`);
          mk(kt, "abs", "left:60px;right:60px;top:58px;height:4px;background:#d2d2d2;border-radius:2px");
          const ka = W[48], kb = W[53] - 0.2;
          const kx = [0.08, 0.27, 0.41, 0.6, 0.78, 0.93];
          kx.forEach((u) => { const d = mk(kt, "abs", `left:${60 + u * 560 - 15}px;top:45px;width:30px;height:30px;background:#2b2b2b;transform:rotate(45deg);border-radius:4px`);
            tl.to(d, { backgroundColor: "#f26a1b", duration: 0.08, ease: "none" }, ka + u * (kb - ka)); });
          const ph = mk(kt, "abs", "left:60px;top:22px;width:5px;height:76px;background:#f26a1b;border-radius:3px");
          tl.fromTo(ph, { x: 0 }, { x: 560, duration: kb - ka, ease: "none", immediateRender: false }, ka);
          rise(kt, W[48] - 0.12, { y: 120 });
          say([[48, [49, "i"]], [50, 51, [52, "b"]]]);

          /* "Then HyperFrames opens that page in a browser": the browser shrinks under the HyperFrames mark */
          const tA = W[53] - 0.14;
          out(kt, tA, { y: 40 }); out(cl, tA, { scale: 0.2 });
          tl.to(b.el, { scale: 0.5, y: -62, duration: 0.6, ease: "power3.inOut" }, tA);
          const hf = circ(g, CX, 190, 140, img(LG("hyperframes.svg"), 86));
          pop(hf, W[54] - 0.06);
          wire(g, `M${CX} 262 V 326`, W[55] - 0.05, 0.25);
          const ch = circ(g, 682, 330, 100, img(LG("googlechrome.svg"), 64));
          pop(ch, W[60] - 0.1);
          say([[53, [54, "b"]], [[55, "b"], 56, [57, "b"]], [58, 59, [60, "b"]]]);

          /* "and captures it frame by frame": frames fly out of the browser into a film strip */
          const strip = card(g, CX, 1010, 940, 250, "background:#1c1c1e;border-radius:18px");
          for (let k = 0; k < 22; k++) { mk(strip, "abs", `left:${18 + k * 42}px;top:12px;width:20px;height:13px;border-radius:3px;background:#e5e5e5;opacity:.85`); mk(strip, "abs", `left:${18 + k * 42}px;bottom:12px;width:20px;height:13px;border-radius:3px;background:#e5e5e5;opacity:.85`); }
          rise(strip, W[62] - 0.16, { y: 160 });
          const flash = mk(b.content, "abs", "inset:0;background:#fff;opacity:0");
          const fx = [175, 321, 467, 613, 759, 905];
          const ft = [W[62] + 0.08, ...[0, 1, 2, 3, 4].map((k) => W[64] - 0.08 + (k * (W[67] - W[64])) / 4.6)];
          const frames = fx.map((x, k) => {
            const f = bx(g, x, 1010, 118, 210, `border-radius:8px;overflow:hidden;background:#d6d6d6;box-shadow:0 4px 12px rgba(0,0,0,.35)`, `<img src="${still(k + 1)}" alt="" style="width:100%;height:100%;object-fit:cover;display:block">`);
            gsap.set(f, { x: CX - x, y: 590 - 1010, scale: 0.6, opacity: 0 });
            tl.set(f, { opacity: 1 }, ft[k]); sfx(ft[k], "shutter", -5);
            tl.to(f, { x: 0, y: 0, scale: 1, duration: 0.42, ease: "power3.out" }, ft[k]);
            tl.fromTo(flash, { opacity: 0.75 }, { opacity: 0, duration: 0.18, ease: "none", immediateRender: false }, ft[k]);
            return f; });
          say([[61, [62, "b"], 63], [[64, "b"], 65, [66, "b"]], [67, 68, 69, [70, "b"], [71, "b"]]]);

          /* "into a real video file": pan down; the strip collapses into an MP4 */
          tl.to(g, { y: -420, duration: 0.65, ease: "power3.inOut" }, W[67] - 0.1); sfx(W[67] - 0.1, "whoosh", -4);
          const file = fileIcon(g, CX, 1430, 170, "MP4", "#2b2b2b");
          wire(g, `M${CX} 1135 V 1318`, W[69] - 0.2, 0.25);
          pop(file, W[70] - 0.1);
          frames.forEach((f, k) => tl.to(f, { x: CX - fx[k], y: 1430 - 1010, scale: 0.15, opacity: 0, duration: 0.4, ease: "power3.in" }, W[71] - 0.25 + k * 0.04));
          tl.to(file, { scale: 1.12, duration: 0.14, ease: "power2.out", yoyo: true, repeat: 1 }, W[71] + 0.2);
          drift(g, t0, tX, 1, 1.02);
          out(g, tX, { scale: 0.92 });
        }
