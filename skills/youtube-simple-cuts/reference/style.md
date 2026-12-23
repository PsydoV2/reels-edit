# Simple cuts: style rules

Coordinates are CSS px in a 1920x1080 composition, rendered at 4K. Shared rules (face keep-out, fonts, glass, sound levels, voice chain) are in
youtube-full-edit's `reference/style.md`. This file lists what this style does differently.

## Cutting

- Same validator as youtube-full-edit: 0 problems, never a clipped word ending.
- Take false starts out, but keep the thinking pauses that make it feel like a conversation. If a pause carries meaning, leave up to about
  1.2 s. The default shortens pauses over 0.8 s; set `"min_sil": 1.2` in `keep.json` here.
- Leave an "um" in if removing it makes a visible jump in the middle of a word group. This style tolerates a filler.

## Camera

| Move | When |
|---|---|
| Hard punch-in 1.08, punch-out 1.0 | alternate at cuts with a head jump (cutdiff 5.5 or more): `RawEdit.punches()` |
| Slow push-in 1.06 over 1.4 s | at most one per section, on the line that is the point: `RawEdit.push(t)` |
| Nothing else | no reframes, no shake, no flashes |

## Transitions

1. **Hard cut.** Default, everywhere.
2. **`soft_blur`** across one cut at a real topic change (`RawEdit.dissolve(t)`). A 30 minute video has 3 to 6. Never two within 2 minutes.

## Receipts (full-frame captures)

- **When:** something is named that the viewer would want to see: an article or headline, a product's homepage, a pricing page, a post, a repo, a stat, one of the
  speaker's own screens. Not for general topics.
- **How long:** 4 to 10 s. Cut in 0.1 to 0.2 s before the word that names it, out when the talk moves on.
- **Look:** the capture in a browser frame (1500x900) centred over a blurred copy of the footage. It arrives with a slight tilt, levels out and
  floats. One annotation at most: `highlight` the sentence being read, `focus` the part being pointed at, or `circle` one number or button.
- **Sound:** a whoosh on entry (-31) and the annotation's own quiet sound. Nothing on exit.
- **Spacing:** at most one per 1 to 3 minutes on average. If three topics in a row each want a receipt, pick the best.
- **Screen recordings** work the same way; use `frame="window"` or `"none"` for app captures.

## Comment cards

- The comment appears when it starts being read and stays until the answer starts.
- Left column, under the face line (`LEFT` in `raw_kit.py`: 80, 560, 780, 360). If the speaker gestures on that side, pass a right-column box
  instead, x 1140 to 1860.
- `index` counts through the video ("03 / 15") so viewers can track progress; `read=` lights the words being read.
- Use the commenter's real handle and words. Never invent comments. Ask for the list or screenshots if the transcript does not make them clear.
- Sound: a soft pop (-33) on entry.

## Burned-in captions, only when asked

An old-film look that suits a vlog: one line of at most about 42 characters at the bottom, Helvetica Neue Medium at 80 px in a 4K frame, yellow `#FFDF3A` with a soft
dark edge. Each whole line cuts in at once, holds, and cuts to the next. No word-by-word reveal. For noisy car or street audio, clean the voice first ("Noisy audio" in
youtube-full-edit's `reference/pipeline.md`). If the person asks for no effects at all, leave out the dissolves and receipts too.

## Not in this style

Side figures, text beside the speaker, picture-in-picture, music, logos, kinetic type, counters. If a moment seems to need them, it belongs in
youtube-broll-edit. Suggest that instead of sneaking it in.

## Chapters

A chapter at every topic change (the same places a dissolve goes, plus any big question in a Q&A). Keep titles short and literal, in the
speaker's words. The first chapter is at 0:00.
