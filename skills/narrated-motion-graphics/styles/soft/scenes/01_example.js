        /* ============ EXAMPLE (delete this file): the placeholder script in the soft style ============
           W[i] = when script word i starts, WE[i] = when it ends. line(parent, classes, css, [word indexes])
           blurs each word in as it is spoken; ["em ac"] on a word makes it the emphasis (heavier, accent colour).
           A scene leaves only after its last word has been said: time exits from WE[last], never from the next W. */
        {
          /* --- words 0-9: a centred statement, then a glass card that types --- */
          const to = WE[9] + 0.15, s = scene("ex1", 0, W[10] + 0.3);
          const a = line(s, "c", "top:300px;font-size:64px", [0, 1, 2, 3]);
          const b = line(s, "c em", "top:384px;font-size:150px", [4, [5, "ac"]], { d: 0.9, y: 22, blur: 18, maxW: 1600 });
          const card = mk(s, "glass", "left:460px;top:640px;width:1000px;height:150px;border-radius:30px"); rise(card, W[6] - 0.2, 0.9, { y: 40 });
          const tx = mk(card, "t mono", "left:44px;top:50px;font-size:38px;color:#3a352f"); typeInto(tx, TX.slice(6, 10).join(" "), W[6], WE[9] - W[6]);
          tl.fromTo([a, b], { scale: 1 }, { scale: 1.03, duration: to, ease: "none", transformOrigin: "960px 440px" }, 0);
          [a, b, card].forEach((e, k) => blurOut(e, to + k * 0.03, 0.4));
          bloom(to + 0.45, 0.9, 0.9);
        }
        {
          /* --- words 10-26: three small cards in a row, then one closing line --- */
          const t0 = W[10] - 0.3, tm = WE[19] + 0.15, s = scene("ex2", t0, null);
          const h = line(s, "c", "top:170px;font-size:66px", [10, 11, 12, 13, [14, "em ac"]]);
          const cards = [15, 17, 19].map((i, k) => { const c = mk(s, "glass", `left:${330 + k * 440}px;top:380px;width:380px;height:230px;border-radius:28px`); rise(c, W[i] - 0.2, 0.8, { y: 50 }); mk(c, "t em c", "left:0;top:54px;width:380px;font-size:96px", String(i)); mk(c, "lbl", "left:0;top:176px;width:380px;text-align:center", "word index"); return c; });
          const sub = line(s, "c", "top:700px;font-size:52px", [15, 16, 17, 18, 19]);
          [h, sub, ...cards].forEach((e, k) => blurOut(e, tm + k * 0.03, 0.4));
          const end = line(s, "c", "top:440px;font-size:84px", [20, 21, 22, 23, 24, 25, [26, "em ac"]], { maxW: 1640 });
          tl.fromTo(end, { scale: 1 }, { scale: 1.04, duration: DUR - W[20], ease: "none", transformOrigin: "960px 480px", immediateRender: false }, W[20]);
        }
