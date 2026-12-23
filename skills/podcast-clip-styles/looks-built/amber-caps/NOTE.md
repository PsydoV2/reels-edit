# Amber caps

16:9, 25 fps, 18.96 s. Four scenes, three soft changes. The words are an invented music teacher.
`python3 clip.py template amber-caps [--src your.mp4 --from S]`.

| time | on screen |
|---|---|
| 0 to 3.56 | speaker right. Lead "I think [nervous]" (amber box), tall REHEARSAL, caps line, gold TOO MUCH. |
| 3.56 to 9.22 | speaker centred. Tall TENSE behind the hair on the left, gold HUM IT. on the right; the set dissolves and BLUE / HUM IT. arrive in the same places. The room behind is dimmed about 40%. |
| 9.22 to 13.67 | chalkboard, all CSS and SVG: the question written word by word, two chalk faces, then an underline, arrows and a question mark in the pause |
| 13.67 to 18.96 | speaker right. Tall SING OUT, dims to 30% and STAYS PUT. is lettered under it and circled by hand. The frame leaves out of focus from 18.22 s. |

- **Changes** last 0.66 to 0.72 s: the picture pushes about 6% and goes 14 to 18 px out of focus while the next scene
  dissolves in from the same blur. Inside a scene nothing swaps faster than a 0.38 s dissolve.
- **Type**: Six Caps 350 to 500 px (line-height .86), Syne 600 at 44 to 46 px, Inter Tight 650 and 850, Caveat 700 for
  chalk, Rock Salt and Permanent Marker for the lettering. Amber `#EF8B2C`. Gold is a five-stop gradient
  `#FFF3BC #F6CF5E #C28A1F #8E5E10 #F3D06E`.
- **Behind the head**: the tall words sit in `f.under(...)` with `cut.webm` (3.2 to 9.76 s) above them. Short words only: they
  have to read either side of the head.
- **Sound**: a bed and three quiet soft whooshes, one under each change.
- `clip.py check` cannot read this film's own word classes, so check the word times by eye.
