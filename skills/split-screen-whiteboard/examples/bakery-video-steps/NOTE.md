# Worked example: a made-up bakery reel

Four versions on one body. D is the lead, A, B and C are other hooks. All end on "Comment LOAF". The bakery, its lines and its numbers are invented: copy the
scene shapes and the timing, never the claims.

What each block shows:

| takes | scene shape |
|---|---|
| `d1` | raw clip in, finished short out; it shrinks into a wall of 60; one tile grows and a number counts up |
| `d2` | a window of icons goes soft, a lock drops, a price tag lands |
| `a1` `a2` | clips fall into a row over a waveform with a moving playhead; a full calendar with two orange blocks |
| `b1` | a clock and a long grey bar against a short orange one |
| `c1` | one tool wired to five phones, each outlined then ticked |
| `s1` `files` | a terminal types itself; three files wired to a laptop |
| `s2` to `hyper` | three tools light up in turn: words appear, a pause closes, a diagram draws |
| `s3` to `study` | two samples drop in; pace, captions and layout get ticked with an outline on the part named |
| `s4` `mess` | a camera frame with REC; two takes struck out, one ticked |
| `s5` to `watch` | a file dropped into a window; a phone builds its own picture; a note types itself |
| `final` `cta` | full-frame words, then a comment and the card it gets you |

Every picture is drawn in `scenes.py` with `pic()`, so there are no photos to replace before it builds. Put your own stills in the project's `assets/img/`.

To try it, start a project with your own clips (`board new`), copy these files over the starter ones, then set `clips` and `takes` in `reel.json` to your own footage.
The scene times are seconds inside each take, so they only line up with takes of about the same length. `board cut` rewrites any caption whose word count no longer fits.
