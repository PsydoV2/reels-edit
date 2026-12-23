        /* ---------- PRODUCT UI KIT: a neutral assistant app called "Marlo" (invented). For the product you cover, rebuild
           these from its own screenshots or launch film frames: the window and sidebar, the input box, and the answer or result cards.
           Measure its colours, corner radii, spacing and type, and keep these function names where they fit so the
           scenes read the same. Put the product's logo in assets/ (simple-icons, see references/assets.md). ---------- */

        const PRODUCT = "Marlo";   /* the product's name, as its UI writes it */

        /* a bare app window on the canvas */
        const gw = (x, y, w, h) => mk(WORLD, "gw", `left:${x}px;top:${y}px;width:${w}px;height:${h}px`);

        /* The app window, with a sidebar of items and a main area that holds pages.
           Returns {win, sb, main, M, item, itemAt, page}:
             M(x, y)            main-area coords → world coords (for the cursor)
             item(label, icon, note)  adds a sidebar item under the others (e.g. the new feature) and returns it;
                                      note = "New" adds the small tag after the label (el.note, to pop it)
             itemAt(el)         world point at the middle of a sidebar item (for the cursor)
             page()             a full main-area page; the first is visible, the rest start hidden */
        function appWindow(x = 0, y = 0, w = 1560, h = 1300, o = {}) {
          const win = gw(x, y, w, h), sb = mk(win, "gsb"), main = mk(win, "abs", `left:360px;top:0;width:${w - 360}px;height:${h}px`);
          img(sb, o.logo || "assets/app-k.svg", 32, 32, 48, 48);
          let n = 0;
          const item = (label, icon, note) => { const top = 110 + n * 70 + (n >= 5 ? 20 : 0);
            const el = mk(sb, "gi", `top:${top}px`, ic(I[icon], 32) + label + (note ? `<span class="tag" style="position:relative;display:inline-block;margin-left:12px;top:-3px;padding:2px 10px;font-size:22px;line-height:30px;background:#e8f1ff;color:${BRAND}">${note}</span>` : ""));
            el._top = top; el.note = note ? el.querySelector(".tag") : null; n++; return el; };
          (o.items || ["New chat|pen", "Search chats|search", "Library|book", "Projects|file", "Apps|grid"]).forEach((s) => { const [t, i] = s.split("|"); item(t, i); });
          const chatsTop = 110 + 7 * 70;
          lbl(sb, 36, chatsTop, "Chats", "font-size:26px;color:#8e8e8e");
          (o.chats || ["Easy hikes near town", "Pottery class ideas", "Plants for a shady porch", "Weeknight dinner plan"]).forEach((t, k) => txt(sb, 36, chatsTop + 50 + k * 58, 28, t, "white-space:nowrap;color:#3a3a3a"));
          const M = (mx, my) => [x + 360 + mx, y + my];
          const itemAt = (el) => [x + 190, y + el._top + 32];
          let pages = 0;
          const page = (title = PRODUCT + " <span style='color:#9b9b9b'>⌄</span>") => { const pg = mk(main, "abs", "inset:0"); if (title) txt(pg, 40, 34, 34, title, "font-weight:600"); if (pages++) gsap.set(pg, { opacity: 0 }); return pg; };
          return { win, sb, main, M, item, itemAt, page };
        }
        /* swap pages: hide a, show b */
        const swapPage = (a, b, t) => { cutOff(a, t); appear(b, t, FR(16), { y: 18 }); };

        /* the centred "What can I help with?" heading of an empty chat */
        const appHello = (pg, text = "What can I help with?") => txt(pg, 0, 470, 52, text, "width:1200px;text-align:center;font-weight:600;letter-spacing:-0.02em");
        /* the composer pill; returns {el, q (typing target), send, ph (placeholder)} */
        function composer(p, x, y, w) { const el = mk(p, "abs", `left:${x}px;top:${y}px;width:${w}px;height:110px;border-radius:55px;border:1.5px solid #e1e1e1;background:#fff;box-shadow:0 6px 22px rgba(0,0,0,.06)`);
          mk(el, "abs", "left:30px;top:33px", ic(I.plus, 44, "#5d5d5d")); const ph = txt(el, 96, 34, 34, "Ask anything", "color:#9b9b9b"); const q = txt(el, 96, 34, 34, "", "white-space:nowrap");
          const send = mk(el, "abs", `right:18px;top:17px;width:76px;height:76px;border-radius:50%;background:#0d0d0d;display:flex;align-items:center;justify-content:center`, ic(I.up, 40, "#fff", 2.6)); return { el, q, send, ph }; }
        /* type a question (t0 → t1), send it at tSend: the heading fades, the composer drops to the bottom and the
           question becomes a user bubble at the top of the page. Returns the bubble. */
        function askFlow(pg, c, text, t0, t1, tSend, heading, drop = 580) {
          tl.set(c.ph, { opacity: 0 }, t0 - 0.05); typeWrap(c.q, text, t0 - 0.03, t1 - t0);
          press(c.send, tSend);
          if (heading) vanish(heading, tSend + 0.05, 0.2);
          tl.set(c.q, { opacity: 0 }, tSend + 0.05); tl.set(c.ph, { opacity: 1 }, tSend + 0.2);
          tl.to(c.el, { y: drop, duration: dur(drop, 1.2), ease: EZ.heavy }, tSend + 0.05);
          return appear(mk(pg, "ub", "right:40px;top:120px;max-width:720px", text), tSend + 0.12, 0.35, { y: 30 }); }
        /* the app's answer text, typed in under the question */
        const answer = (pg, text, t, d = 0.4, y = 280) => { const a = txt(pg, 40, y, 34, "", "width:1100px"); typeWrap(a, text, t, d); return a; };
        /* a business / place card as the app shows it in an answer. o = {cover, logo, name, cat, h, badgeX} → {c, nm, badge} */
        function bizCard(p, x, y, w, o) { const c = cardEl(p, x, y, w, o.h || 520);
          if (o.cover) img(c, o.cover, 0, 0, w, 150); else mk(c, "abs", `left:0;top:0;width:${w}px;height:150px;background:#eef0f3`, `<div style="position:absolute;left:${w / 2 - 34}px;top:41px">${ic(I.store, 68, "#a3a9b3", 1.6)}</div>`);
          if (o.logo) img(c, o.logo, 28, 104, 92, 92, "border-radius:22px;border:3px solid #fff;box-shadow:0 4px 12px rgba(0,0,0,.12)"); else mk(c, "abs", "left:28px;top:104px;width:92px;height:92px;border-radius:22px;background:#c9ced6;border:3px solid #fff;font:700 42px/86px Inter;color:#fff;text-align:center", o.name[0]);
          const nm = txt(c, 28, 210, 38, o.name, "font-weight:700;white-space:nowrap");
          const badge = o.badgeX ? mk(c, "abs", `left:${28 + o.badgeX}px;top:214px`, BADGE(40)) : null;
          txt(c, 28, 262, 28, o.cat, "color:#6b6b6b");
          return { c, nm, badge }; }
