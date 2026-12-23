        /* ---------- film-wide setup ---------- */
        const P = { skyA: plate("sky-a"), deskBg: plate("desk-bg"), silk: plate("silk"), skyCard: plate("sky-card"), deskCard: plate("desk-card"), plane: plate("plane"), skyJ: plate("sky-j") };
        const SHADOW = "0 44px 120px rgba(74,58,40,0.24), 0 8px 24px rgba(74,58,40,0.08)";
        const logo = (parent, x, y, s) => mk(parent, "abs", `left:${x}px;top:${y}px;width:${s}px;height:${s}px`, `<img src="assets/mark.svg" alt="" style="width:${s}px;height:${s}px" />`);
