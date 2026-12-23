# Stacked word captions: the look in numbers

Sizes are for a 1080 x 1920 frame. Frames are at 30 fps.

## In one paragraph

Every spoken word is on screen, one at a time, in plain white Inter Bold just above the head. Once or twice a shot the words stop swapping and pile up instead: big lines slide in one by one with their leading squeezed until they touch, and the pile settles for two seconds. The camera is always moving and always from the middle of the frame, words included. Nothing else: no cards, icons, colour, music or sound effects.

## Shots

A four-shot reel that shows the four camera moves:

| # | Length | Picture | Camera | Type |
|---|---|---|---|---|
| 1 | 3.2 s | talking | pull | single words, then a two-line stack behind the head |
| 2 | 2.1 s | b-roll, overhead | drift | five-line centred stack, drops from above, strobes out |
| 3 | 2.7 s | b-roll, desk | punch | single words in mid-frame, then the hero word, strobes out |
| 4 | 4.1 s | talking | push | single words, then a four-line staggered stack |

About 4.4 words a second. Cuts land in speech with no gap.

## Camera

Pure scale around 540, 960. Footage and words scale together. Curves are cubic beziers.

| Name | Move | Length | Curve |
|---|---|---|---|
| pull | 1.387 to 1.0, starts on frame 1 | 2.89 s | .113, .508, 0, 1 |
| drift | 1.0 upward at about 1% a second | whole shot | straight |
| punch | creeps .7% a second, then 1.0 to 1.19 starting .5 s before the hero word | 4.0 s, cut off by the shot's end | .317, .038, 0, 1 |
| push | still for .8 s, then 1.0 to 1.15 | 2.7 s | .331, .06, .086, 1 |

## Type

- Inter 4, optical size 32, weight 700, `cv05` (the l with a tail), round dots, tracking about -.004 em. Pure white, the brightest thing on screen (footage stops near 210).
- Single words 100 px. Stack lines 120 px (100 px in the five-line pile). Hero word 155 px.
- **Single words**: one word, now and then two or three short ones. Hard swap, no fade, no move. Over the speaker: just above the head, about 1 to 2 px soft with a dark halo. Over b-roll: crisp, middle of the frame.
- **Stacks**: a line arrives on its word. It slides up from 280 px below (or drops from 150 px above) on bezier .08, .85, .25, 1 for 2 s, fading in over 7 frames. The leading keeps closing until lines overlap: .52 em for two lines behind the head, .60 em centred, .70 em staggered. Later lines lie on top and throw a soft shadow on the line before.
- **Stagger**: line centres shift 0, -205, -90, +70 px from the middle.
- **Hero word**: hard swap from the 100 px word before it, inside the punch.
- **Strobe out**: the last 10 frames before a cut, opacity .82 .72 1 1 .28 .62 .95 .8 .92 .85, then gone on the cut. Twice in 12 s is plenty.
- **Sheen**: each line is white down to about a third of the letter, then falls to rgb 153, 155, 158 at the baseline, and the tails of g and y hold that grey. One fall per line, the same height on every word, so words side by side read as one. It also parts squeezed lines, since the grey foot of one meets the white top of the next. `diff` words get .6 of it. The letters (`.l`) sit on a separate shadow layer (`.w::before`): on one element the shadow paints over the fall, and with the letters in a pseudo-element the renderer check calls them invisible.
- **Difference ink**: white type in difference blend, so it goes near black over a light surface and stays white over a dark one. Once a video.

## Framing

Top of the head at about y 500, head to chin about .30 of the frame height, face centred. The tool does this from the face, the same size on every shot of a clip. On b-roll with a person in it the words go on clear wall (`"y": 440`), otherwise in the middle of the frame.

## Picture

Natural colour, with highlights held under the white type. `"grade": "film"` gives dark teal-black walls and warm skin. No visible grain or vignette: only a trace of noise, enough to stop banding on a dark wall.
Camera shutter is 180 degrees, so the moving lines are blurred like real footage.

## Sound

Voice only. No music and no effects. -14 LUFS: dry, compressed, cut tight, with pauses of about .15 to .3 s.

## Choices worth keeping

| Choice | Why |
|---|---|
| a .2 s defocus into each cut and .42 s out, words stay sharp (`"join": "cut"` gives a hard cut) | a hard cut under moving type reads as a jump |
| white falling to a soft grey at the baseline (`"sheen": 0.4`, `0` for flat) | the letters get depth, and squeezed lines stay apart |
| words stay off the face and chest: above the head, or on b-roll | the face carries the reel |
| `diff` ink only over a light b-roll surface, leading at least .76 em | it has no shadow to part the lines |
| only the lowest edge of a last line tucks behind the head | the word must be readable |
| a line that comes late settles faster (1.5 times what is left of the shot) | or the cut comes before the line has landed |

## What breaks

- Dark `diff` type on a white surface shot at mid grey comes out pale. The surface must sit near white: `"grade": "light"`.
- Lines at .6 em with small words run into each other. .67 em fixes it.
- A monitor in the background becomes readable once the shot is framed tighter. Blur it with `hide`, and stop the shape short of the head.
- The transcriber stretches words over pauses and misspells names. `listen` trims to the sound, and `fix` holds the names.
- iPhone video is "full range" and most cameras' is not. Joined without a new encode, the cuts beside an iPhone shot come 1 to 2 frames early and the cutout sits on the wrong shot. The plate is one encode in one format, and `verify` tests every cut for it.
- The Apple video encoder can stall while other renders run. The cutout helper does not use it, and is retried if it stalls.
- An iPhone clip can carry its rotation tag after other data. `size()` reads all of it; if a clip still comes out sideways, turn it upright first.
- Generic b-roll weakens the whole reel. The picking rules are in SKILL.md.

## Stays the same in every video

1. Inter Bold, white with the grey fall at the baseline, these sizes. No second font, no colour, no underline, box, emoji or icon.
2. Every word on screen, on its own frame. Single words swap hard.
3. Tight leading on stacks, lines arriving one by one, the long settle.
4. The camera never stops, always from the middle, words included.
5. Voice only.

## Changes from video to video

- The words, footage and order of shots. Do not repeat pull, drift, punch, push in the same order every time: open on pull, and pick the rest by what is said.
- Which words get a stack: the claim, a list, the turn. One a shot at most, about half the shots.
- Stack layout, number of lines and direction. Difference ink and strobe: two of them a video at most.
- One hero word a video: the one that carries the point.
