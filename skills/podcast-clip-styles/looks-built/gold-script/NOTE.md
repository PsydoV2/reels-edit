# Gold script

9:16, 25 fps, 23.64 s. Six soft changes. The words are an invented workshop teacher.
`python3 clip.py template gold-script [--src your.mp4 --from S]`.

| time | on screen |
|---|---|
| 0 to 7.36 | speaker, full frame, slow push. Gold script "home" (4.42), a round badge with a turning dashed ring beside the head, tall gold MESS tucked behind the chin (6.66) |
| 7.36 to 9.34 | the footage shrinks into a white-edged card and the row slides to the night card: tall white MESS |
| 9.34 to 12.04 | the row slides on to the warm card, which opens to full frame: script "home" (10.70), then "not mess." with a drawn line |
| 12.04 to 14.70 | amber page under a burn (peak 12.26): "sail through it", "comfortably.", an engraved sloop riding a drawn swell |
| 14.70 to 18.34 | speaker. Script "tea." and tall gold SHOW side by side, a last line under them |
| 18.34 to 23.64 | the camera pulls back until the clip is on a phone held over a ridge (burn, peak 18.74). Five script words collect in three rows, then the film leaves out of focus |

- **Handwriting**: each letter's outline is traced in order, then fills with gold. The outlines are in `script.json`. For new
  words: `$PY tools/script_paths.py looks-built/gold-script/assets/fonts/NothingYouCouldDo.ttf <project>/script.json word word ...`
  (list every script word in the film). The pen starts 0.1 s before the word (`PEN` in `film.js`).
- **Type**: Inter Tight Italic 300 lead, Nothing You Could Do for the script, League Gothic for the tall caps.
- **Behind the chin**: the cutout (0 to 18.92 s) is masked to an oval round the head that follows `work/face.json`. A four-letter
  word fits; a longer one loses its middle.
- **A camera cut** in your clip can hide inside the pull back at 18.6 to 18.9 s.
- **Pictures**: the two desk illustrations (a faceless figure) and the hand with the phone were made with an image
  generator. The phone's screen is a hole in the picture where the footage shows. To make your own, ask for a plain green
  screen on the phone and key it out. The sloop is a public-domain engraving (Pearson Scott Foresman, Wikimedia Commons).
  The badge, planes, sea and clock hand are drawn in code.
