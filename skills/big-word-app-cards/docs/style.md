# Big word and app cards: the look, piece by piece

The worked example is `examples/pottery-lesson/index.html`: 17 s, four scenes. Read it next
to this file; every part below is in it.

## The two worlds

- **The room.** The real footage, 9:16, full bleed (`<video class="clip full" src="assets/v/full.mp4">`), with a
  dark shade over the top 1100 px (`.shade`) so white words read over the wall. No cutout, no card behind the speaker,
  no navy around them. A cutout in this look costs more than it gives: against a busy wall or a mesh chair, automatic
  mattes lose a shadowed ear and pick up bits of the room.
- **The navy world.** Graphic-only scenes: deep navy radial gradient (`.navy`, it drifts from scale 1.04 to 1 over
  the film), a few breathing stars (`.dot`, finite repeats), cream objects. The speaker is off screen here.

Open on the speaker, go to the navy world for the "what it is" part, come back to the speaker, then end on the speaker.
About half and half.

## Type

- **One big word at a time** above the head: Inter Tight 700, 158 px, tracking -0.055em, white, a faint glow
  (`.bw`). Each word blur-pops in on the frame it is spoken (`word()` / `seq()`: from scale .82, y 18, blur 14 px,
  in 0.15 s or less) and is gone the frame before the next word. Words sit at top 400-640, always clear of the hair.
- **A light line** for a run-on phrase in the navy world: Inter Tight 300, 48 px (`.sl`), words fading in one by one.
- **One italic serif lead-in per film**: Instrument Serif italic 92 px, cream (`.ser`), small, set above-right of
  the big word that carries the promise ("feel like" over "magic."). That big word is 180 px and gets viewfinder
  brackets (`.brk.tr` / `.brk.bl`) sliding in from the corners.
- Only words that are said, spelled as spoken.
- The accent is `--ac: #ff6a1f` at the top of the CSS (the scrub bar), the tile colours are `--cream` and `--coral`.
  Change them there and in the gradients of `.sq`, `.tile` and `.scrub i`.

## Objects

- **The cream tile** (`.sq`, 100 px, radius 26): the object that carries the film. It drops onto the chest on the
  word that introduces the thing ("drop"), then becomes the next scene's object.
- **The app card** (`.tile`): the tile opens through a clip-path to a 900x1600 cream card with the real logo and
  name of the tool being talked about (Claude in the example), then shrinks back to a small hub.
- **The constellation**: dots fly in to a ring round the hub and lines draw out from it on the noun ("skill");
  the hub pulses and the lines warm to peach on the sentence's last word.
- **The 16:9 player** (`#pl`): pops up from a small rounded tile, opens to 840x473, plays `wide.mp4` (the speaker's own
  footage, 16:9) with an orange scrub bar and knob filling as the speaker talks. Use it when a video, a lesson or YouTube is named.
- **App tiles** (`.app`, 136 px, radius 36): dark warm glass, thin cream rim, a top sheen, the platform's real
  logo as a white glyph. They pop in beside the head (never over the face) on the word that names the platform,
  tilted 6 degrees either way, then float a few px. Over the navy world the same tile can sit on the corner of the player.
- Real logos for every tool or platform that is named (`assets/logos`; add new ones from the official source). They are
  trademarks of their owners: use them to name the tool, not to suggest it endorses you.

## How scenes change (no hard cuts)

Each change is an object match or a push, with a film burn on one or two of them:
- **Whip**: the room slides out sideways with motion blur while the tile carries on into the navy world.
- **Tile opens**: the tile's clip-path grows into the next card (`clip()` helper), with a short blur pulse.
- **Dive**: the camera scales 7x into the hub with blur, and the next scene comes in from scale 1.24 and blur 20.
- **Player to room**: the room opens out of the player's rectangle (clip-path from the player's box to full frame).
- **Push out**: the scene scales 1.18 with blur 20 as the next one comes in from blur.
Moves are power3 eases, 0.3-0.7 s. A slow push (1.04-1.1) keeps the room shots alive.

Burns: clips from `assets/burns` in `.burn` (screen blend, opacity .62), peaking on the change and fading
within about 0.3 s. Two in a 17 s film, at most 3-4 in a long one, none twice.

## Finish

- Grain over everything (`grain.mp4`, overlay blend, .16) and a soft vignette (`.vig`).
- Sound: a soft whoosh on each push, a pop when a tile lands, a tick on the player, a ding on the serif word,
  swishes on whips. Music bed at about 0.22 volume under the voice.
- Render at 240 fps and blend to 29.97 for real motion blur (glass-ui-graphics `finish.sh`).

## Things that break

- Basic flat social icons, or one over the face: use the glass tiles beside the head.
- Words held shorter than about 0.15 s flash; `hyperframes check` warns, but one word per spoken word is the look.
- A `<video>` window that runs past the end of the clip shows a frozen or black frame: when you change the film length, change
  every `data-duration`, not only the root's.
