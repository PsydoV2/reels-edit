# Split captions: the look in numbers

## The intro

| Element | Rule |
|---|---|
| **Framing** | The speaker centred on the face (one Apple Vision box per shot), eyes on the upper third, wide 1.18x or tight 1.34x. Static holds, no drift. The frame edge never shows. |
| **Jump cuts** | A hard punch of about 14 % on every jump cut, alternating in and out. Nothing else moves on the cut. |
| **Return from b-roll** | Starts at 1.09x of the framing and settles in 0.45 s, power3.out, with 2 frames of blur. The cold open starts at 1.13x. |
| **B-roll moves** | A push from 1.00x to 1.05x over the scene. One whip zoom (1.9x to 1.0x in 0.3 s, blurred) per intro. |
| **Captions** | Only the key phrase, never running subtitles. Two groups beside the face at eye level. Lead: Inter Tight 500 italic, 46 px. Keyword: Inter Tight 800, up to 104 px, white with a soft shadow. The left group ends about 60 px before the face and the right group starts about 60 px after it. Groups are left-aligned inside, and small words tuck right-aligned under the keyword. |
| **How words arrive** | On the frame each word is said: 0.12 s opacity, 8 px blur, 10 px rise. The whole group fades in 0.2 s. Nothing leaves word by word. |
| **Emphasis** | Size and weight only, no gradients. One orange item per view: a number, an arrow or a rule. |
| **Numbers** | Count up from 0 in 0.55 s, tabular figures. |
| **Logos** | Real logos on white tiles, sliding 40 px with 10 px of blur in 0.25 s. |
| **B-roll** | Your own screens on a dark ground, with one orange arrow and a typed label in the speaker's words. Tiles pop in one by one, about 0.3 s apart. |
| **Transitions** | Film burns in screen blend with the peak on the cut, 3 or 4 per intro. Soft light dips between two b-roll scenes. |
| **"What you'll get" card** | A rounded screen cycling the captures, the live camera beside it, and the promised items appearing as they are said. |
| **Roadmap** | The real chapter names stepping in 0.22 s apart, then a hold. |
| **Chapter card** | "01" in DM Mono, the chapter name typed at 104 px, the cursor blinking. About 1.5 to 2 s. |
| **Pace** | Something new every 2 to 4 s, 30 to 50 s in all. Every cut in a real pause, both sides transcribed. |
| **Sound** | Music about 12 dB under the voice. Pops on keywords and logos, ticks on tiles and typing, a whoosh on burns, a ding when a count lands. |

## What it leaves out on purpose

- Running subtitles. Only the phrase that matters is on screen.
- Text on the face or chest, and captions over b-roll. When a screen fills the frame, the screen does the talking.
- Stock footage, stickers, emojis, lower thirds, a logo in the corner.
- Moves during a held line. The camera moves only on cuts and returns.
- Effects for their own sake: one highlight per screen, one orange per view.

## The body: the same parts, calmer

| Element | Rule |
|---|---|
| **Pace** | On camera, something changes about every 10 s. On a screen, every 30 to 70 s, plus zooms. |
| **Captions** | About one group every 10 to 15 s on camera, and none on screens. |
| **Camera** | Wide and tight alternate on jump cuts. Returns settle from 1.06x over 0.5 s. |
| **Screens** | The recording in a rounded 1728 x 972 window. The live camera sits in a corner over the recorder's own bubble. Zooms of about 1.5x in 0.9 s toward the thing being named, then a hold, then back out. |
| **B-roll** | One arrow and a typed label on your own screen, about once per 30 to 60 s of talking. |
| **Chapter cards** | 5 to 8 in the whole video, one per part, about 2.5 s: done parts white, the current one filling orange, then the number and name typed. One burn out. |
| **Sound** | Dry voice, no music. Effects 4 dB quieter than the intro. -14 LUFS. |

The body leaves out captions over screens, stacks of logos, counters (unless a big number is said), whip zooms, burns inside a chapter, and anything moving
while a line is being held.

## Things that go wrong

- **A white label on a light screen can't be read.** Put the label on the dark ground, or pass `label_style="color:#1d1b18;text-shadow:none"` to `arrow()`.
- **The recorder's bubble shows during a zoom.** Aim the zoom lower or further left so the bubble leaves the frame, or make the corner camera bigger.
- **Words arrive early.** Transcript stamps can run ahead of the voice. Correct them with `youtube-hook-intro/scripts/wordcheck.py`'s method: only ever later.
- **A keyword too long to fit** beside the face shrinks until it reads like the lead line. Pick a shorter word, or use the wide framing.
