        /* ---------- film-wide setup (soft style) ---------- */
        /* Generated or supplied footage: one line per clip id in src/plates.json, e.g.
             const P = { sky: plate("sky-a"), desk: plate("desk-bg") };
           then in a scene:  full(P.sky); tl.fromTo(P.sky, { opacity: 0 }, { opacity: 1, duration: 0.9 }, t0 - 0.3);
           or as a card:     put(P.desk, 710, 356, 540, 304, 26); gsap.set(P.desk, { boxShadow: SHADOW });            */
        const P = {};
        const SHADOW = "0 44px 120px rgba(74,58,40,0.24), 0 8px 24px rgba(74,58,40,0.08)";
        const logo = (parent, x, y, s, src = "assets/mark.svg") => mk(parent, "abs", `left:${x}px;top:${y}px;width:${s}px;height:${s}px`, `<img src="${src}" alt="" style="width:${s}px;height:${s}px" />`);
        /* This style has no separate caption: every spoken sentence is on screen as the type itself (say / line). */
