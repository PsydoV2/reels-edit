# Craft: what holds in every style

These are independent of the look.

## The picture is timed to the words

- Every beat comes from the narration's word list: `W[i]` (start), `WE[i]` (end). Never a hand-typed second.
  A new voice take, a different speed or added pauses then move the whole film with no edits.
- Things **arrive on a word's start** (a frame early, `W[i] - 0.03` to `- 0.1`, so they are readable as said).
- A scene **leaves after its last word's end** (`WE[last] + 0.1` or so). Timing an exit from the *next*
  sentence's start works until the pace gets faster; then every scene starts leaving before its
  last word is finished. `tools/lastwords.py` shows exactly this.
- Two tweens on one property of one element must not overlap in time. A fade-in still running when the
  fade-out starts leaves the element wherever the later-finishing tween puts it.

## The frame

- One hero per scene, filling 60-80 % of the width (loud) or holding the centre with room around it (soft).
  If a diagram is small, scale the diagram; don't add things around it.
- Nothing opens empty. If the main element arrives on the fourth word, bring its container or a first piece
  in on the first.
- Text never sits on top of a moving subject. In generated footage, find where the subject is across the
  whole clip before choosing the side for the words.
- Measure, don't guess, when a line might not fit (`hero()` / `line(..., { maxW })`).
- Text inside UI stays at 28 px or more in a 1080-high frame; corner labels may be smaller on purpose.

## Motion

- Study a reference as motion, not stills: 5-10 frames a second in strips (the tools default to 7.5). Do the
  same to your own draft and put the two side by side. Stills make a draft look finished when it isn't. A 2.5 fps sheet of the whole film is an overview for layout and holds; it cannot show an arrival or
  a scene change.
- Each style has its own tempo (see its `style.md`), but in all of them something is always alive: a slow
  push, a drifting pool, grain, a caption box hopping. A frozen frame reads as a fault.
- A scene change is designed, never a plain cut or a default fade. Each style lists its own. Use several
  kinds across a film.
- A carry-over (an element that stays and takes its place in the next scene) is worth more than any effect.
- UI that only appears is a picture of UI. Text types as spoken, a value flips, a bar fills, a button is
  pressed.

## Words and honesty

- The script is the film. Short sentences, one idea each, each one drawable.
- All spoken words are readable on screen, as a caption (loud) or as the type itself (soft), so it works
  with sound off.
- Say only true things about how the video was made, and show real details rather than invented ones (the
  actual request typed into the composer, the actual number of stills).
- An end card that promises something (a reply, a file, a link) needs that thing to exist. Report whether it does.

## Sound

- Voice, music and effects are three tracks mixed by the project scripts; about -14 to -15 LUFS overall,
  music 8-12 dB under the voice.
- Every effect belongs to something visible and uses the same word index as the thing it accompanies.
- The free sounds and music beds in reels-shared are the default. Anything else has to be a recording the user is
  licensed for.

## Reporting

You can measure frames, strips and loudness. You cannot watch the film play or hear it. Say so, every time,
and name pacing feel and the voice/music balance as the user's to judge.

## Taste notes that recur

- More effects don't fix a weak draft. Scale, timing to the words, and continuity do.
- A look described in words converges slowly. Ask for one or two example videos.
- Fashionable touches date fast. A serif italic accent word is overused; weight and
  colour in one sans family do the same job. When in doubt, use the user's brand fonts.
- Don't copy a reference's jokes, wording or specific diagrams. Take its grammar.
