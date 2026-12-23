# The clean style

A light-grey page where the narration builds word by word under one floating object at a time. It suits
tools, ideas and how-it-works stories.

| | |
|---|---|
| Ground | Flat light grey `#e5e5e5`. Now and then a faint dot grid or huge pale ring arcs drifting behind (`ground(t, dots, rings)`). Never a gradient, never dark, no vignette. |
| Palette | Ink `#2b2b2b`, arriving words `#a3a3a3`. One brand colour per object (Claude clay `#d97757` for Claude things); everything else comes from real logos. Dark code windows are the only dark areas. Orange `#f26a1b` is kept for the call to action (the keyword, the file) and small accents. |
| Type | Inter. Sentence fragments, mostly lower case as spoken. Regular about 72 px; key words bold and bigger (`b` 1.2x, `B` 1.42x); an occasional italic (`i`) or a word in a dark box (`box`). |
| Spoken words | The narration IS the type: centred under the object, centre about y 1400 of 1920. Each word arrives on its start small and grey, then grows into place and darkens. A phrase leaves fast (blur and fade) as the next starts. 1-3 lines per phrase. Every script word appears once. |
| Objects | One hero at a time in the upper 60 % (y 200-1200): logos as white app tiles or circles, the pixel mascot, cards with rounded corners, a browser, a phone, a code window, file icons. Every object has the big soft shadow down and right (`SH`). |
| Connective tissue | Thin dark lines (3 px) that draw between objects (`wire`), making a tree that grows downward; the group (camera) follows. |
| Scene changes | (1) objects shrink and blur out while the next pops in (`out` + `pop`); (2) the group pans along a line to the next object; (3) the old group slides up and away as the new rises from below; (4) a card pushes in to fill the frame. Every scene starts with a soft whoosh (automatic). |
| Tempo | Voice at about 3.35 words a second with almost no pauses. A new word every 0.3 s, a new object every 2-4 s, nothing ever still: holding groups `drift` (slow zoom), gears `spin`. |
| Real video | One to three windows play a clip of the film itself (`vid`): a browser showing the page, a phone playing the reel, a flipbook of its own frames (`still`). Use it to show the product working, or how the film was made. |
| Light and texture | Only shadow. No glow, no grain, no gradients. |
| Sound | A quiet music bed under the voice; pops on arrivals, swishes on rises, key clicks on typing, a whoosh on each scene change, dings on success, marker scratches on crosses. All automatic, all quiet. |
| Absent on purpose | No caption box, no full-screen colour, no neon, no serif, no camera shake, no hard cuts, no empty frames, no two heroes fighting, no stock photos, no AI images. |

Your marks: the handle and bio (`config.json`) on the end card, and the orange keyword. The orange `#f26a1b` is
written in the scenes: use your own accent there instead.

## Safe area

An iPhone does not show the whole 9:16 file: it shows only x 52-1028, and Instagram covers the top 242 px, everything from
y 1610 down, and the like and comment buttons at x 920+ from y 1195. Render 1080x1920 and let backgrounds fill it, but keep
every word, number, logo, card or panel edge and label inside **x 100-980, y 270-1590, and under x 890 below y 1150** (a
centred line down there is at most 700 px wide).

Heroes stay above y 1150 so the words under them can use the full 880 px. Bullet lists and two-line sentences in the lower
half are the usual offenders: break them or keep them 700 px wide. Leave the handle off the bottom of the frame: the app
shows it there.

Check with `reels-shared/tools/phoneview.py` (the command is in SKILL.md, step 8): each frame is drawn as the file with the
box on it and as the phone shows it. Look at every tile.
