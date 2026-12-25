# Worked example: a made-up bakery reel

50 s, ten scenes, three close-ups, ending on "Comment LOAF". The bakery, its lines and its numbers are invented: copy the scene shapes and the timing, never the claims.

| scene | takes | shape |
|---|---|---|
| `#a` | `d1` | cards orbit a tile, fall in and become a wall of 60; one grows into a phone and a number counts up |
| `#b` | `s1` `files` | a chat box, one tab lights up, files travel up wires into it |
| `#c` | `s2` to `hyper` | one map, the camera stops at three tools: words appear, a pause is cut, a chart draws |
| `#d` `#e` | `s3` to `study` | two samples drop into the box; a scan bar crosses a phone and three parts get named |
| `#f` | `mess` | nine takes, the bad ones tint red and leave, the good ones line up |
| `#g` | `s5` | a file is dropped in and sent |
| `#h` | `scene` | voice, footage and graphics feed one phone |
| `#i` | `watch` | a phone plays, a note types itself |
| `#j` | `cta` | a comment and the card it gets you |

Every picture is drawn in `scenes.py` with `pic()` and `short()`. Put your own stills in the project's `assets/img/` and use `<img>` instead.

To try it, start a project with your own clips (`stage new`), copy these files over the starter ones, then set `clips` and `takes` in `reel.json` to your own footage.
The scene times are seconds inside each take, so they only line up with takes of about the same length. `stage cut` rewrites any caption whose word count no longer fits.
