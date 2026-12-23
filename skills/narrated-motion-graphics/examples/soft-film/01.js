        /* ============ A · This story was told with one page. ============ */
        {
          const t1 = W[7] - 0.35, s = scene("a", 0, W[7] + 0.3);
          full(P.skyA); gsap.set(P.skyA, { opacity: 1 }); drift(P.skyA, 0, t1 + 0.6, 1.0, 1.08);
          const l1 = line(s, "c wh", "top:356px;font-size:58px", [0, 1, 2, 3, 4]);
          const l2 = line(s, "c wh em", "top:432px;font-size:170px", [5, 6], { d: 0.9, y: 22, blur: 18, maxW: 1640 });
          tl.fromTo([l1, l2], { scale: 1 }, { scale: 1.04, duration: t1, ease: "none", transformOrigin: "960px 540px" }, 0);
          /* leave only once the last word has been said */
          const to = WE[6] + 0.1; blurOut(l1, to, 0.4); blurOut(l2, to + 0.04, 0.42);
          bloom(to + 0.42, 0.94, 0.9); tl.to(P.skyA, { opacity: 0, duration: 0.4, ease: "power2.in" }, to + 0.16);
        }
