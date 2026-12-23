        /* ---------- film-wide setup ---------- */
        /* Captions: one row per clause, [firstWord, lastWord] (script word indexes). A row shows from its first word
           until the next row starts; the spoken word sits in the highlighter box. Leave out stretches where a flood
           or a full-screen word already says the line. Keep a row under about 45 characters so it fits. */
        caption([[0, 9], [10, 19], [20, 26]]);
        /* The comet is on screen whenever it has a job. Hide it only under a flood: cometShow(0, tFlood), cometShow(tAfter, DUR). */
        cometShow(0, DUR);
