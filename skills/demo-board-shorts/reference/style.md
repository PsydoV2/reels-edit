# Demo board shorts: the rules, and why

## Story

- **Demos, not decoration.** The speaker explains how to do something. Viewers believe it when they see the screen: a share menu, a phone getting a missed call, a website's call button. The cursor clicks on the word, fields type, numbers count.
- **Picture what is being said.** A plain white text card that only rises in is not a graphic. If the line names three books, show three covers, one after another. If it says "a website, a phone, an app", switch to a new picture on each.
- **Frame one shows the result or the problem.** Not the speaker's own product, unless the line is about it. If the hook is about juggling five tools, open on those tools in use.
- **A thread.** One element comes back and builds through the reel, so the viewer sees one system rather than a list.
- **Design the pieces from the idea.** A reel about a trip can be a trail map with photos; one about time can be a rolling year counter. Keep the board, the camera and the captions, and let the components change from reel to reel.
- **An ending.** Every reel lands on a payoff or a call to action.

## Motion

- **One board, one camera.** Every scene sits on the same board and the camera flies along the line to the next. Cards appearing one by one read as a slideshow.
- **The speaker is on screen about 70% of the time,** full frame or in the band. The board fills the frame only for short stretches.
- **No visible jump cuts.** Every cut is inside a move: the full/split morph, the band sliding, a motion punch or a burn. Not every cut gets an effect. Most of them just hide.
- **Smooth, not snappy.** Even S-curves over 12-20 frames, with motion blur from the real speed. A move that covers the frame in one or two frames looks like a glitch, whatever the curve.
- **One motion at a cut.** A punch and the pieces arriving at the same cut share a start, a length and a curve (`[.45, 0, .2, 1]`, 0.5 s, from 0.14 s before the cut). If they differ, it reads as a zoom and then a slide.
- **Softer ins and outs** are optional: `ui.cine()` and `Board(fl, cine=True)` pull things in and out of focus, and `fl.drift = 0.025` keeps the camera moving slowly on holds.

## The speaker

- **Head breakout.** The band's top edge sits at eye level. Captions sit on the paper above the highest the head goes, and board content stays above the caption line.
- **Don't crop the face tight.** The breakout shows a 4K source at 0.8 scale (`zoom`). At 1.0 a lean cuts the hair flat. The build prints HAIR CUT if the cut-out box is too short.
- **On the full shot** captions go above the head. They never touch the face or the hair.
- **Grade before you cut out.** The cut-outs are made from `base.mp4`, so any colour work goes on that file first.

## Pace and words

- One line per idea, and the most fluent take of each line. About a minute is long.
- **Full words.** Check every cut by ear or with `slice.py`, then QA the audio before anything renders.
- **Breath at the joins:** 0.17-0.30 s between sentences, 0.05-0.15 s in the middle of one. Under 0.15 s between sentences sounds rushed, over 0.31 s drags.
- **Read both sides of every join** for a repeated word ("a custom build. | Build and ship"). Keep the copy that was said mid-phrase.
- Text the speaker didn't say follows the same rule as the rest: short, plain and true.

## Film burns

- Three to five in a minute, on the turns in the story: the end of the hook, the pivot, the reveal, the key feature, the call to action.
- Fast: about 0.3 s of light, two or three white frames on the cut.
- Under the captions, screen blended, so words are never wiped out.
- With a whoosh that peaks on the cut at about -14 dB. UI ticks at -35 to -41 dB can't be heard on a phone, so a transition at that level is silent.
- Check the middle frames over white cards: some burns turn yellow-green there. Swap the clip if so.
- `bookends()` opens the reel on a burn and ends it on one. Frame one is then white, so set a cover image when you post.

## Type and colour

- Paper #F2F1ED, ink #111111 and the brand's accent. Inter for recreated UI, Inter Tight and DM Serif Display italic for captions.
- Plasma behind white type is the one moving background. Skip halftone, dither and glitch looks.
- **Dim nothing.** A cream card at 50% over a dark wall reads as grey glass. To point at one piece, scale it up a little with an accent edge and step the others back to 0.965.
