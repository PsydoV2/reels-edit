        /* ---------- film-wide setup (blank engine) ---------- */
        /* Scene files are pasted into one function in name order, so a const declared at the top level of one
           file can be used in every later file. That is how an element is carried from one scene into the next:
           make it here (or in the earlier scene, outside its braces) and keep moving it. */

        /* Footage, if the film uses any: one entry per clip id in src/plates.json, e.g.
             const P = { sky: plate("sky-a") };   then in a scene:  full(P.sky); tl.to(P.sky, { opacity: 1, duration: 0.6 }, t0);  */
        const P = {};

        /* The caption follows script.txt line by line. Delete this call if the narration is the type itself. */
        caption(LINES);
