        /* ============ EXAMPLE (delete this file): the placeholder script on the blank engine ============
           W[i] = when script word i starts, WE[i] = when it ends, TX[i] = its text, DUR = the film's length.
           Sizes come from the frame (VW x VH) so the same scene works at any size.
           A scene leaves after its last word has been said: time exits from WE[last], never from the next W. */
        {
          /* --- words 0-9: a line of type, then a box that types --- */
          const s = scene("ex1", 0, W[10] + 0.2), out = WE[9] + 0.1;
          label(0, "A · type");
          const a = line(s, "c em", `top:${VH * 0.27}px;font-size:${VW * 0.062}px`, [0, 1, [2, "ac"], 3], { maxW: VW * 0.84 });
          const box = mk(s, "box", `left:${VW * 0.22}px;top:${VH * 0.5}px;width:${VW * 0.56}px;height:${VH * 0.13}px`); arrive(box, W[4] - 0.2);
          const tx = mk(box, "t mono mu", `left:${VW * 0.02}px;top:${VH * 0.043}px;font-size:${VW * 0.019}px`); typeInto(tx, TX.slice(4, 10).join(" "), W[4], WE[9] - W[4]);
          [a, box].forEach((e, k) => leave(e, out + k * 0.04));
        }
        {
          /* --- words 10-19: a line that draws itself with the point on its tip, and a mark on it for each word --- */
          const t0 = W[10] - 0.2, s = scene("ex2", t0, W[20] + 0.2), out = WE[19] + 0.1;
          label(t0, "B · drawing");
          const h = line(s, "c", `top:${VH * 0.24}px;font-size:${VW * 0.04}px`, [10, 11, 12, 13, [14, "em ac"]], { maxW: VW * 0.84 });
          const x0 = VW * 0.2, x1 = VW * 0.8, y = VH * 0.56, ta = W[15] - 0.1, tb = WE[19];
          const g = svg(s, 0, 0, VW, VH, `<path d="M${x0} ${y}H${x1}"/>`);
          stroke(g.firstChild, ta, tb - ta, "none");
          pointShow(ta - 0.3); pointTo(ta - 0.3, x0, y, 0.2); pointTo(ta, x1, y, tb - ta, { ease: "none" }); pointHide(out);
          const marks = [15, 16, 17, 18, 19].map((i) => { const x = x0 + ((x1 - x0) * (W[i] - ta)) / (tb - ta); const m = mk(s, "t mono mu", `left:${x - 40}px;width:80px;text-align:center;top:${y - VH * 0.07}px;font-size:${VW * 0.016}px`, String(i)); arrive(m, W[i], 0.25, { y: 8 }); return m; });
          [h, g, ...marks].forEach((e, k) => leave(e, out + Math.min(k, 3) * 0.03));
        }
        {
          /* --- words 20-26: the closing line holds to the end, drifting so it is never frozen --- */
          const t0 = W[20] - 0.2, s = scene("ex3", t0, null);
          label(t0, "C · close");
          const e = line(s, "c em", `top:${VH * 0.38}px;font-size:${VW * 0.05}px`, [20, 21, 22, 23, 24, 25, [26, "ac"]], { maxW: VW * 0.84 });
          drift(e, W[20], DUR, 1, 1.04);
          if (HANDLE) arrive(mk(s, "lbl", `left:0;width:${VW}px;text-align:center;top:${VH * 0.58}px`, HANDLE), WE[26] + 0.3);
        }
