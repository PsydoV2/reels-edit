# Clip style principles

What sits under every look in this skill. Use it to invent new looks, not to copy these ones. A "style" here is an edit
of real talking footage: type and animated graphics over the speaker, with graphic-only scenes in between.

## 1. What makes these work

Each film is the speaker's own words, set as type on the frame each word is spoken, so the type is the edit and not
subtitles. Two to four grounds ("worlds") rotate, and the same few parts come back in every world. That repetition makes
it one style instead of a slideshow. Every scene has one idea: one heavy word, one object that pictures what is being said,
one accent colour that means something. Scenes push, swipe, dissolve or burn into each other on long eased curves with
real motion blur, so the film reads as one move. The ground changes every 2 to 4 s while words land every few hundred
milliseconds, so there is always something new while the frame stays calm.

## 2. Composition and colour

**Grounds.**
- Two to four per film, for example the footage, a light paper world and a dark graphic world. Never the same ground
  twice in a row. The footage comes back at least every third scene.
- Give every ground a texture so it never looks like a flat fill. Paper: a faint grid or weave, dust and hair scratches
  that jump every 2 to 3 frames. Dark: ghost dot-matrix patches, a faint grid or a low glow. Everything: film grain
  (overlay at about 0.16) and a soft vignette.
- Do not grade the speaker's footage. Where white words must read over a busy wall, put a soft dark shade behind the
  words only, never across the face.

**Colour.**
- One accent per film. Everything else is black, white, grey or one deep ground colour.
- The accent goes on the one word that matters in each sentence, and on very little else.
- Colour carries meaning: red for the thing that is wrong, green for growth. Do not add a colour for variety.

**How much is on screen.**
- One object per scene, and that object pictures the sentence. At most about 12 words in a scene.
- Decorative props go two or three to a scene, at the edges, never over words.
- Reuse a part that already exists before inventing a new one.

**Graphics tell the story.**
- Plain white text cards look basic. Plan what the viewer sees for every line before any text: an illustration, a real
  product, a real output, a drawn figure. Every graphic gets its own entrance.
- Every noun in a list gets its own graphic. Every tool or site that is named gets its real logo.
- Show only what is said. No invented numbers, names, claims or labels, on props either. Fill cards with grey bars, not
  made-up data.

**What makes a film look machine-made.** Avoid: small tracked all-caps labels over every heading, wide-tracked uppercase
on buttons, an italic serif accent in every line, glowing gradient pill buttons, sparkles and shimmer, icons in circles
on every card, equal card grids, pastel tinted cards, border beams. One characterful typeface set large and tight, real
photos and real logos do more. A glow is fine when it is the look's signature and not sprinkled everywhere.

## 3. Type

**Timing.**
- Every word appears on the frame it starts being said. Up to 2 frames early is fine, never late.
- Speech-to-text times drift 0.1 to 0.35 s, mostly early after a pause. Check the first word after every pause against
  the level of the voice in 20 ms steps.
- Numbers appear as numerals. A word shorter than about 0.15 s rides with the next word ("to a").
- Leave a finished group of words alone for at least 0.7 s before anything leaves.

**Placement, 9:16.** Words go above the head (about y 290 to 880) or across the chest with a soft shade, never on the
face. The one exception is a big word whose edge tucks behind the head with a real cutout over it. Check a pushed-in
frame, because the top of the head rises about 70 px in a push.

**Placement, 16:9.** Words go on the empty side of the speaker, or either side of the head at eye level. Two framings
work: centred with words either side, or the speaker to the left with a text column from about x 1016. Keep every line
inside x 100 to 1820.

**Size.** One plain phrase plus one heavy word per line, and one heavy word per sentence. Three voices at most:

| voice | 9:16 | 16:9 | typical setting |
|---|---|---|---|
| plain line | 48 to 80 px | 50 to 118 px | grotesk 300 to 600, tracking -0.04 to -0.055em |
| heavy word | 150 to 262 px | 190 to 480 px | 700 to 800, tracking -0.06em, line-height about 0.86 |
| accent word (italic or script) | 92 to 300 px | up to 480 px | one per film, or one per group of words |

- The heavy word is the noun or number the sentence is about. Skip weak keywords ("in a business").
- Measure in a snapshot before trusting a size. The baseline sits at about top + 0.78 x size, and descenders reach top + size.

**Motion.**
- Words land out of a soft blur: 12 to 20 px of blur to 0, a 7 to 18 px rise, 0.15 to 0.34 s. The heavy word is slower
  and softer: 34 px of blur and 95% scale over 0.3 to 0.5 s.
- Other entrances: letter by letter (0.05 to 0.07 s each), typed by a caret, or a box the size of the word, then the word.
- Never ease a blur with an overshoot. A negative blur is invalid CSS and the word stays blurred. Split scale from blur
  and opacity. Overshoot on pops stays small: `back.out(1.35)` at most.

## 4. Pacing

- Change the ground about every 3 to 4 s. Under 2 s a scene is too frequent for anything but a dense 10 to 30 s hook.
- Calm films hold four scenes and three changes in 15 to 19 s, each change one soft move of 0.5 to 0.75 s out of a 9 to
  18 px blur. They wear better than films with a change every second.
- A long scene stays alive because its object changes two or three times. Nothing holds dead still for more than half a
  second: every scene drifts 2 to 7% in scale, with different amounts on text, object and person.
- About half the film is the speaker. Give them at least one real stretch, and never make a stretch that is all graphics.
- Frame one is a complete thought on the speaker's face. No title card.
- A clip runs through the whole thought and ends on the last real line plus a 0.6 to 0.9 s quiet hold. If the next
  sentence starts at once, hold the last frame under a blur and fade the voice in the gap.
- Cut only in real silences: 0.20 s after a word, 0.08 s before the next, and listen to both sides.

## 5. Camera and transitions

**No hard cuts.** Every scene change, and every jump cut inside the source, is covered by a push or swipe with motion
blur, an object match (push into a small thing that becomes the next scene), a defocus, a paper sweep or a film burn. Find
the source's own cuts first (`clip.py words` prints them) and put scene changes on them.

**Curves.**
- Moves leave in 0.3 to 0.42 s and arrive in 0.6 to 0.9 s. Short abrupt moves (0.15 s whips, 2-frame flashes, stops that
  snap) read as hard cuts.
- The kit's camera uses a matched-speed exponential seam: it rises on e^(k_out t) before the seam and settles on
  e^(-k_in t) after it, both halves meeting at the same speed. k_out 16 to 23, k_in 9 to 14.

  ```
  X = k_in / (k_in + k_out)
  p(t) = t < c ? X * exp(k_out * (t - c))  :  1 - (1 - X) * exp(-k_in * (t - c))
  ```

**One direction.** On a board camera every scene is a panel, and the camera only ever travels right or down, so moves
never undo each other. In push styles both sides of a change move inward. A pull back after a push reads as a bounce.
Inside a shot, use one slow straight push (scale 1.0 to 1.04 to 1.10).

**Motion blur.** Render at four times the frame rate and blend down (`render` does). Things that spin fast need a narrower
shutter. Every cut sits on a frame edge, or it flickers after the blend.

**Stop motion as contrast.** A paper world can run on threes (about 10 fps) with a small seeded jitter while footage and
dark worlds stay smooth.

**Film burns.** Screen-blended over the picture, about 0.3 s of light, the peak exactly on the change, a red tail that
fades. Over a face run them at 60% opacity or less so they read as a light leak. One or two per film, never the same clip
twice.

**What does not work**: zooms on every cut, words that track a moving head (pin them to one anchor per shot), speed ramps.

## 6. Sound

- The voice comes first. The bed sits 9 to 13 LU under it and fades over the last 0.6 to 1.6 s. A bed that comes up on a
  turn in the story beats a flat one. Consider taking it out before the punchline.
- Effects are small (volume 0.12 to 0.4) and each belongs to something visible: soft whoosh on scene changes, swish on
  words sliding or writing, pop on a landing, tick on counts and typed letters, ding on an arrival, riser into the ending.
- Place each effect by its loudest point (`f.sfx` does this).
- Integrated about -14 LUFS, true peak under -1 dBFS.

## 7. Phone safe area

9:16: everything that matters stays inside x 100 to 980, y 270 to 1590, and left of x 890 below y 1150. The app's header,
buttons and caption cover the rest. Check with `reels-shared/tools/phoneview.py`. 16:9 is not cropped by a phone in a
landscape player: keep words inside x 100 to 1820 and off the face.

## 8. Cutouts and footage

- Use a person cutout when the matte is clean on every frame and the look needs depth. Where it fights back (a shadowed
  ear, a mesh chair, a hand crossing a dark top) use the plain footage with a shade behind the words.
- Check consecutive frames on flat magenta, at a moment when a hand crosses the body. Look for holes, chair pieces taken
  for the head and edges that change every frame.
- Pair mattes to footage by frame number. A cutout must start on a frame edge with its media time equal to its start time,
  or the head doubles.
- A microphone against the jaw is not in the matte, so big words behind the head stay clear of it.
- Never let a straight matte edge show: run it off the frame or fade it.
- Never a generated face of a real person. Never another creator's footage, watermark or handle.
- Nothing private on screen: no readable monitors, addresses or keys.

## 9. Before you show a new look

1. The clip runs through the whole thought and ends on its last line with a short hold.
2. Every on-screen word lands on its frame and is spelled as said. Nothing appears that was not said.
3. One heavy word per sentence, one accent colour, no word on the face.
4. Every scene has one object that pictures the sentence, with its own entrance.
5. The ground changes about every 3 to 4 s, never the same twice in a row.
6. No bare cut anywhere, including the source's own. Look at a frame strip across every change.
7. The board camera travels one way, and no neighbouring panel shows.
8. The phone view passes (9:16).
9. The voice is clear, every effect sits on something visible, about -14 LUFS.

## 10. Inventing a new look

**Free to change**: the grounds and their textures, the palette, the type pair, the signature object (a glass phone, a
torn photograph, a gold pen), the transition motif, the framing of the speaker.

**Stays**: words on the spoken frame, one heavy word, one accent, objects that picture the sentence, no hard cuts, long
matched curves, sparse burns, voice-first sound, the phone box, real faces only.

**How.** Start from the footage and the transcript, not from an effect. Write one sentence that names the idea. Pick the
grounds, type pair, accent, signature object and transition. Show two or three stills at real positions on a real frame
before building anything, then build one full thought. After that, change only what is asked for.

A gimmick prop bolted onto the shot is not a look, and literal clip-art metaphors read cheap: picture the real thing that
is named. A good look passes this test: with the sound off, someone can tell what is being said, where the turn is, and
which single word matters, and every frame still looks like a poster.
