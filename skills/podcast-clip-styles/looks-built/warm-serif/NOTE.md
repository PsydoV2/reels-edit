# Warm serif

16:9, 25 fps, 16.4 s. The bakery words in another look, calmer: four changes. `python3 clip.py template warm-serif [--src your.mp4 --from S]`.

- **Type**: Inter Tight 360 for the lead (tracking -0.045em), Playfair Display Italic 500 for the keyword, cream with a soft glow.
- **Colours**: cream `#F4E8C6`, orange `#E8820E`, bar orange `#C4600E`, rust `#8E3A0A`, brown `#5A2D0C`.
- **Changes**: 1.9, 5.64, 7.6 and 11.64 s. Each is a 0.5 s push out of a blur or a 0.4 to 0.6 s dissolve. No whips.

| time | on screen |
|---|---|
| 0 to 1.9 | footage under a white band, keyword on a brown box |
| 1.9 to 5.6 | brown ground: three glass tiles, each with a glowing orange figure; then two rows of stills sliding opposite ways behind a counter |
| 5.6 to 7.6 | footage, plain type beside the speaker |
| 7.6 to 11.6 | silver ground: a row of old televisions on a rust line showing the footage in black and white, which gives way to a dotted timeline with bars and a glowing line |
| 11.6 to 16.4 | footage; the keyword once sits huge in an orange band that passes behind the head (the cutout); one burn at 13.70 s |

It is one kit scene. The grounds and type blocks are staged by the `stage()` helper at the top of `film.js`. Media it needs
(made by `template`): `cut.webm` 11.96 to 13.36 s, `tv.mp4` (7.0 to 9.6 s in black and white), stills `t0.jpg` to `t15.jpg`.
