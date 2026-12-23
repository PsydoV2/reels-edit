# Worked example: 18 s, five scenes

Wide, card, close, card, wide, with two film burns. Written by hand, to read for timings: how the lockups build on the
words, where the click sits, the four-row closing lockup, the sound list. The words are invented (a baker talking about
rye bread). It has no footage, so it does not render as it is: start your own with `tools/new_spot.py`.

- The helpers are inline and a little simpler than `engine/kit.js` (`lands`, `slideIn` and `pop` do not hide their element
  themselves, the card motion is written out instead of `cardBody`, the loops instead of `loopsIn`).
- The cutout's position is written into each scene's markup instead of the `/* BAKE */` variables, and the speaker sits
  19 px right of centre in the wide plate (the kit centres them).

| Time | Scene | On screen |
|---|---|---|
| 0-4.54 | wide | "Before I / bake rye on any / weekday." click at 1.95, swap to "I check these / three things / first." |
| 4.54-6.47 | card | "doesn't even have to do with / kneading" |
| 6.47-10.08 | close | "the first thing that I'll look at / speed / to rise." |
| 10.08-12.11 | card | "A / battered / recipe notebook / says that" |
| 12.11-17.98 | wide | "double their own size / within an / hour." click at 14.84, swap to "are / 7 times / more likely / to lift that loaf." |

| Cut | Out (before the cut) | In (after the cut) |
|---|---|---|
| 0.00 open | | defocus pull-back, blur 30 px and 1.42x to sharp, 0.7 s power3.out |
| 4.54 to card | defocus and 6% push, 0.3 s power2.in | card out of blur with a 1.1x pull-back (0.6 s), words slide in from the left (0.7 s power3.out) |
| 6.47 to close | defocus and push, 0.3 s, film burn rising | burn peak on the cut, then a pull-back from 1.34x, 0.7 s (the clip's own jump cut sits on this frame) |
| 10.08 to card | defocus and push, 0.24 s | card out of blur, words slide in from the right (the clip's second jump cut sits here) |
| 12.11 to wide | defocus and push, 0.3 s, film burn rising | burn peak on the cut, then a pull-back from 1.42x, 0.7 s |
