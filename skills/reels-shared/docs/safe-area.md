# Phone safe area for every 9:16 video

The file is 9:16 but an iPhone screen is about 9:19.5. Instagram scales the video up until it nearly fills the
screen, so the left and right sides fall off the glass, and it draws its own header, buttons, handle and caption on
top. TikTok and YouTube Shorts do the same kind of thing.

Measured by lining an iPhone screenshot (1206x2622) up against the reel's file, in 1080x1920 frame pixels:

| What | Where |
|---|---|
| The phone shows | x 52 to 1028 (976 of 1080). 52 px is gone on each side. |
| Header and status bar | covers y 0 to 242 |
| Like, comment, repost, send, save, audio tile | x 920 to 990, y 1195 to 1835 |
| Profile picture and handle | start at y 1610, from x 92 |
| Caption line, "Followed by", progress bar | y 1740, 1810, 1883 |

## The rule

Still render 1080x1920. Backgrounds, footage, glows and decoration fill the whole frame. Everything that carries
meaning stays inside the **safe box**:

- **x 100 to 980** (880 wide)
- **y 270 to 1590** (the header ends at 242; 270 leaves air under it)
- **below y 1150, keep x under 890** (the buttons). A centred line down there can be at most 700 px wide.

"Carries meaning" is every word and number, captions, logos, eyes and mouth, the edges of cards, windows and phones,
labels, arrows and what they point at, the call to action, a watermark you want read.

Fine outside the box: the background, the room, shoulders, soft shadows and decoration.

Centre stays x 540: the crop is even on both sides.

## How to check

```bash
PY=~/.cache/reels-edit/venv/bin/python
$PY ~/.claude/skills/reels-shared/tools/phoneview.py reel.mp4 --n 8 -o qa/phone.jpg     # or frame PNGs, or --at 1,5,9
```

Each frame comes out twice: the file with the box drawn (grey = cut off, red = under the app's UI, green = the safe
box), and the phone's view with a mock of the app's buttons. Look at every tile before you post, and once on
snapshots before a slow render. `--print` prints the numbers.

`npx hyperframes check` has its own `outside_safe_zone` warning. It uses the ad guidelines, which reserve more of the
bottom than an ordinary reel loses. For the top and the sides, fix what it flags. At the bottom, text down to y 1590
is fine.

## What usually breaks it

- **A headline or label at the very top** (y 170 to 270) sits under the header. Start the top block at y 280.
- **Full-width things**: a row of three cards or a left-aligned headline running x 40 to 1040. Make it 880 wide or less.
- **Wide lines in the lower half**: a second caption line wider than 700 px runs under the buttons. Break it in two or
  move it above y 1150.
- **Corner marks** at the bottom are covered. Put a handle at the top inside the box, or leave it off.

## In HTML

```css
/* the safe box, for a 1080x1920 composition */
.safe { position: absolute; left: 100px; top: 270px; width: 880px; height: 1320px; }
.safe-low { position: absolute; left: 100px; top: 1150px; width: 790px; height: 440px; }   /* beside the buttons */
```
