# Worked example: 18 s, seven scenes

`index.html` is a full film to read (17.98 s; close, wide, collage, close, wide, board, close), with three swipes and
three burn cuts in turn, a burn in and a burn out. The words are invented (a baker talking about rye bread). It was
written by hand, so:

- its helpers are inline and a little simpler than `engine/kit.js` (the pushes, the stopwatch, the mosaic and the
  streak are written out instead of `push`, `sweep`, `mosaic` and `streak`);
- scenes are numbered s1 to s4 and s6 to s8 (s5 and s9 are second word blocks inside s4 and s8);
- the cutout is placed with `left/top/width/height` instead of by the face (`--fx`, `--fy`, `--fw`) and the tracker box is
  written in px;
- it needs its own baked footage, which is not included, so it does not render as it is.

Read it for a full film's worth of timings: how each block builds on the words, where the text swipes sit, the
whole board from headline to last tick, the sound list.

| Cut | Frame | From, to | Change |
|---|---|---|---|
| C1 | 30 | close to wide | swipe |
| C2 | 58 | wide to collage | burn (burn-33) |
| C3 | 107 | collage to close | swipe |
| C5 | 195 | close to wide | burn (burn-02), over the clip's own jump cut at frame 194 |
| C6 | 246 | wide to board | swipe |
| C7 | 442 | board to close | burn (burn-40) |

The clip's second jump cut (frame 302) falls inside the board and is carried by a 28 px slide (`jumpSlide` in
the kit).
