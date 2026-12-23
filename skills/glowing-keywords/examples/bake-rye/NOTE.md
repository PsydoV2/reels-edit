# Worked example: 18.6 s, 10 keywords, 3 tableaux

A whole film written by hand, to read for timings, lockups and tableaux. The words are invented (a baker talking about
rye bread) and so is everything on screen. It is not a project you can render as it is: it has no footage. Start your own
with `tools/new_film.py` and copy scene shapes from here.

- The helpers are inline and match `engine/kit.js`. The kit adds `fadeOut`, `scriptOut`, `cardsOut`, `tiles`, `camera`,
  `dips`, `opening` and `hold` for the parts this file spells out by hand.
- `assets/img/c1.jpg` to `c3.jpg` are photo cards: 3:4 stills of things in the shot (`tools/card.py` makes them).
- `new_film.py` and `bake.py` write the footage, the end still and the music (`assets/v`, `assets/img/cut_end.png`,
  `assets/audio`).
