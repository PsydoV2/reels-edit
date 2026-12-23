        /* ============ H · Code for the type. Footage for the pictures. One page behind all of it. ============ */
        {
          const t0 = W[58] - 0.4, t1 = W[72] - 0.5, to = WE[71] + 0.12, s = scene("h", t0, W[72] + 0.35);
          const shade = mk(s, "abs", "inset:0;background:linear-gradient(270deg, rgba(34,44,66,0.4) 0%, rgba(34,44,66,0.14) 50%, rgba(34,44,66,0) 76%)"); tl.fromTo(shade, { opacity: 0 }, { opacity: 1, duration: 1.0 }, t0);
          const a = line(s, "wh", "right:150px;top:196px;font-size:68px;text-align:right", [58, 59, 60, 61]);
          const b = line(s, "wh", "right:150px;top:288px;font-size:68px;text-align:right", [62, 63, 64, 65]);
          const rule = mk(s, "abs", "right:154px;top:612px;width:560px;height:2px;background:rgba(255,255,255,0.75);transform-origin:100% 50%"); tl.fromTo(rule, { scaleX: 0 }, { scaleX: 1, duration: 1.0, ease: "power2.inOut" }, W[66] - 0.5);
          const c = line(s, "wh em", "right:148px;top:644px;font-size:96px;text-align:right", [66, 67, 68, 69, 70, 71], { d: 0.85, y: 20, blur: 16, maxW: 1600 });
          tl.to([a, b], { opacity: 0.62, duration: 0.9 }, W[66] - 0.2);
          tl.fromTo([a, b, c, rule], { x: 0 }, { x: -24, duration: t1 - t0, ease: "none", immediateRender: false }, t0);
          [a, b, rule, c].forEach((e, k) => blurOut(e, to + k * 0.03, 0.4)); tl.to(shade, { opacity: 0, duration: 0.4 }, to);
          bloom(to + 0.44, 0.95, 0.9); tl.to(P.plane, { opacity: 0, duration: 0.4, ease: "power2.in" }, to + 0.2);
        }
