# The clips on top

## Rights first

Every clip in the top half is somebody's footage. Use what you filmed yourself, what you licensed, what the maker gave you written permission
for, or what is free to reuse (public domain, or Creative Commons with the credit it asks for). Muting a clip or keeping it short does not
make it yours. Never crop out or paint over a maker's name. When in doubt, film your own: a phone clip of a real thing beats stock.

## The library

`~/reels/clips/` (`$REELS_HOME/clips`, or set `REF_LIBRARY`). `refs.py list` prints it, `sheets/<name>.jpg` shows each clip with 40 frames,
`SOURCES.txt` holds the credit of each one.

Vary them: don't build every reel on the same ten clips.

## Adding clips

1. Ask what a viewer would recognise at a glance: a product being made, a hand doing one thing, a finished page, a shop front.
2. Put the files in a folder and run `refs.py look <folder>`. Read every contact sheet. Reject burned-in captions, watermarks, stock-looking
   footage and AI-looking footage (unless that is the point).
3. `refs.py keep <name> <file> --credit "Jo Baker, filmed for us, OK in writing" --from S --dur S` cuts it to 29.97 fps and logs the credit.
4. A clip shows for one to two and a half seconds with its sound off, and gets a line in the reel's `CREDITS.txt`.

For the wall (`WALL`) you need vertical clips: five rows of five, and the same clip may appear at different seconds.

## Framing a clip

`(source x, source y, source width shown)`: that point lands in the middle of the picture. For a 720x1280 clip full screen, `(360, 640, 720)`. For
a 1920x1080 clip in the split, the picture is 1080x960, so show at most about 1215 px of its width. Smaller widths zoom in; under 500 px it gets soft.
