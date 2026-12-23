# Reel style

Coordinates are CSS px on a 1080x1920 composition. The code is `scripts/reelkit.py`; colours and fonts come from the brand (`brand.md`). These rules are the defaults; the user's own notes (`~/reels/notes.md`) win over them.

## The rules that matter most
1. **Frame 0 is packed and hooks.** The first frame already has the hook title and a figure on it. A scroll-stop never sees a blank or half-built frame.
2. **Show, don't type.** Every point gets a figure of the thing itself: notification banners for "my phone never stops", real logos for the tools named, an odometer for every number, a checklist for steps.
3. **On the speaker's full-frame shot: captions and subtle camera motion only.** Titles, counters and labels go in split or a full-screen scene. A crowded face shot is hard to watch. One small exception: a pair of real logos above the head (zone `top`, y about 330) while the speaker names them.
4. **Never clip a word.** Every cut lands in silence. A clipped ending or a half-word fragment is the most noticeable mistake a reel can have; QA fails on it.
5. **Real logos** whenever the speaker names a tool, a site or a product, and for the best-known examples of a category they only describe ("editing apps": CapCut, Premiere Pro, DaVinci Resolve). Viewers recognise the tools they use.
6. **Cut hard.** Open on the strongest short line, even from the middle of the moment. Drop generic lines and fillers. The reel is one idea with a turn in it.
7. **One set of words at a time.** When big text says what is being said, the captions stop.
8. **Give figures time.** Fast layout switching with short caption chunks reads as choppy. Hold a layout 6-10 s and leave a figure up long enough to read. No shot under about 1 s that holds a single word, and no silent open-mouthed shot before a jump.

## Layouts

| Layout | Speaker | Graphics | Captions |
|---|---|---|---|
| full | fills 1080x1920, face-anchored crop of the source | none (the hook is the only exception) | centre y 1300, on the chest |
| split | band x 24, y 968, 1032x912, radius 44, 1.6x zoom (head and shoulders), 1.5 px light rim | zone `slot`: y 280-840, centre (540, 525), up to 880 wide | centre y 900, just above the accent line at y 952 |
| scene (takeover) | hidden: a frosted dark panel covers the frame, the voice carries on | the whole frame: content in y 290-1220, 880 wide | centre y 1300 (run the layout underneath as `full`) |

- **Behind the slot:** the same footage, blurred 44 px and darkened, plus a faint accent glow from the top. It looks like glass over the room, not a flat wash.
- **When to use each:** the hook line, emotional lines and the payoff go full. Steps, systems, numbers and anything with a figure go split.
- **Scenes** (`scenes.py`): 2-3 per reel of 60 s or more, 7-12 s each, on the most technical stretch: how something works, a list that builds up, a process. Each scene builds piece by piece on the spoken words and ends before the speaker says the next thing to camera. Never on the hook or the payoff.
- **Morph:** 0.62 s, eased, with a whoosh. Switch every 6-10 s, a beat before the line that needs it.
- **Any source shape works.** A 16:9 camera gives the most room to reframe; 9:16 phone footage fills the full layout exactly, and the band crops it to head and shoulders.

## Safe zones

A phone doesn't show the whole 1080x1920 file, and the app covers part of it. The full rule is in `reels-shared/docs/safe-area.md`.

- **Sides:** keep words, logos and card edges inside x 100-980.
- **Top 270 px:** status bar and tabs. No text, no card tops.
- **Bottom 330 px** (y > 1590): handle, caption, audio. No text or figures. In split the speaker's band runs into it, which is fine.
- **Right rail** (x > 890, y 1150-1590): the like, comment and share buttons. A centred line down here is at most 700 px wide.
- `vgrid` draws these in red on every contact sheet. `reels-shared/tools/phoneview.py` shows each frame as a phone shows it.

## Type and size (phone-first)

| Use | Size |
|---|---|
| Hook | sans 700, 74 px, accent at the brand's `accent_scale` |
| Titles | sans 600, 62 px, accent at the brand's `accent_scale` |
| Captions | the brand's caption size (62-70 px) |
| Labels | 32-38 px |
| Card body text | 33-42 px |
| Counter digits | 230-250 px |

- Nothing smaller than 28 px. If it would be, the figure is too dense: cut items.
- **Caption chunks:** 1-3 words, broken at punctuation, at pauses over 0.45 s and at every layout morph. A word is hidden until its onset, then rises 12 px out of a 10 px blur in 0.28 s. Keywords (the `keywords=` list) and numbers get the accent treatment of the caption style.
- **Caption styles** (set in the brand):
  - `soft`: each word is hidden until its onset, then rises out of a blur; keywords in the accent font (studio: italic Instrument Serif). Calm, cinematic.
  - `bold`: caps, each word pops in with an overshoot; keywords in a heavier weight and the accent colour. Loud.
  - `box`: the whole line shows, and the word being spoken sits on an accent box (karaoke). Easy to follow with the sound off.
- No em or en dashes in on-screen text, no chrome gradients, no stamps.

## Motion
- **Entrances rotate** automatically (up, left, pop, right, drop), so no two pieces in a row enter the same way. Each starts 0.1 s before its word.
- **Exits:** fade up with a blur, 0.4 s, before the next big piece lands.
- **One idea in the slot at a time.** A title plus one figure is the normal stack; two big pieces at most.
- **Density:** something new every 2-4 s. Captions and the camera carry the full-frame stretches.
- **Living details** while on screen: data packets on a hub, typing, a live dot, a drifting logo lane. No idle pulsing on big pieces.
- **Camera:**
  - `auto_punch(0.12)` alternates 1.12 / 1.0 at every jump cut. It is a 0.5 s move that starts 0.14 s before the cut, so the motion hides the jump. An instant punch on a tiny trim looks like a glitch.
  - `push()` 1.08-1.10 over 1.3-1.4 s on the payoff.
  - A sideways reframe (`zoom(x=)`) only in full, and only when a cutaway lands beside the speaker.
- **Full-screen one-liners** (`one_liner`): two per reel at most, on a flat background. Each word slams in on the voice (scale 1.55 to 1, out of a blur), with one figure that acts the line out, such as a clock speeding up. It rushes in and leaves by flying into the type, never a hard cut.
- **Shake and flash:** once per reel at most, on the result or the number, graphics layer only, never on the speaker.

## Reaction GIFs (memes)
A real reaction GIF on the joke works better than a text label. They come from Giphy (`fetch_gif.py`) and are placed with `r.gif()`.
- **Where they earn a spot:** a pain line, an exaggeration or flex, a self-own or aside, a rhetorical question.
- **Not on:** the hook frame, a counter while it rolls, a figure while it builds, the payoff line.
- **How many:** 1-3 per reel, each 1-2.5 s, never the same GIF twice in a video.
- **Styles:** `card` (a tilted glass sticker in the split slot; exit whatever was there first) or `cut` (a full-screen cutaway of 0.8-1.8 s in full layout; captions stay on top).
- **Picking:** search 2-3 phrasings and run `--sheet` for each. Look at the frames and choose by the face and the joke, not the title.
- **Reject:** burned-in text that says something different from the line, anything rated above pg-13, real people in a context that mocks them, competitors' mascots, slurs and gore.
- GIF audio is never used.

## Sound
- **Automatic per component:** pop on enter, ding when a logo lands or a counter settles, ticks while typing or counting, whoosh on each layout switch, impact on the flash. Quiet, under the voice.
- `sfx_boost=` lifts every effect together if the reel needs more punch.
- **Mix:** voice high-passed at 90 Hz, compressed, -14 LUFS, limited at -1.5 dBFS. No fade at the end: the reel loops.
- Files come from the sound library (`sound.md`); the free kit in `reels-shared` is the default.

## Ending and loop
End on the payoff line, full-frame, pushed in. No outro card or "follow for more" unless the speaker says it. The last frame should cut back to frame 0 cleanly.
