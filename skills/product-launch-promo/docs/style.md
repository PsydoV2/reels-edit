# The product-launch-promo style

A faceless promo for one tool. The narration builds as a headline at the top, one word a sentence punches up
huge, and under it the product's UI assembles itself to show the claim: pieces fly in and get wired together,
numbers roll, and a camera moves through each scene in 3D. The ground flips between warm light and graphite
every sentence or two, wiped by a sweep of rounded tiles.

| | |
|---|---|
| Ground | Two. Light: warm studio white `#F8F4F2`→`#FCF8F6`. Dark: graphite `#2C2C2E`→`#161618` with a low orange glow at the bottom (`#3E1E0C`). A few faint rounded tiles drift. Flip on sentence turns, about every 4-8 s: `scene(id, t0, null, { g: "dark" })`. |
| Top anchor | The real logo and name of the tool the reel is about, top centre (`mark()`). |
| Type | The narration IS the headline: top of frame, centred, 1-3 lines, word by word as spoken. Inter 700, 80 px, tracking -0.028em. Words rise 16 px out of an 8 px blur, grey to ink (`#D3D6DB`→`#14161A` light, `#3B3F4B`→`#F5F6F8` dark). Keyword orange `#F26B1D` (`k`). A tilted bar (`bar`, -2deg, ink on light, white on dark) for a short punchline word. |
| Hero word | About every 2-4 s one word (`H`) punches up in Inter Tight 800, about 200 px, tracking -0.045em, orange, rising out of a blur at the headline's centre while the phrase dims to the arriving grey. It holds about half a second, then shrinks home into its slot and stays orange. One a sentence at most. |
| Card | One product UI card under the headline that does what the sentence says: a list whose highlight steps down, bars filling, a counter rolling up, a chart drawing, a cursor pressing a button, toggles, ticks. White, radius 28, soft long shadow on light; `#1C1D20` with a hairline edge on dark. Real logos on glossy tiles, ink fills and grey tracks. Orange stays in the headline: a card uses it only when the headline has no orange word. |
| Camera | Always moving, in 3D: cards tilt in and settle on a soft spring (about 4 % past the target), drift while they hold, and fall back as the sweep passes. Automatic on every scene (`docs/scenes.md`, The camera). `cam()` adds pushes, tips and tracks on the words. The headline and the mark stay still. |
| Assembly | Scenes build piece by piece, several things moving at once: `fly` (bent path, turn, spring, motion blur), `link` (a drawn line with an orange runner), `pixelIn`, `.order`, `gauge`, `fan`, `roll`, `clickFx`, `ring`, `scan`, `bits`. Two or three layers in every scene: the card, a piece on the stage in front of it, the camera. |
| Pictures | Product UI only, recreated from the product's real screens and named exactly (buttons, menus, plans). No stock, no AI pictures, no filmed footage. Real numbers, or examples labelled as examples. |
| Cut rhythm | A card change every 2-3 s, a new card every 1-2 sentences, a ground flip every 1-2 sentences. The headline never leaves, so nothing feels cut. Never a hard cut. |
| Transitions | Automatic from `scene()`. Same ground: the card breaks into rounded tiles in a quick random order and the next card rebuilds from them, swinging round to face you. New ground: a jagged sweep of rounded tiles in the new ground's colour, top to bottom, with a thin orange line along its edge and small tiles flickering just ahead of it, timed to start as the last word before it ends. Inside a card, states change with no transition. |
| Sound | A clear, quick voice, never stretched. A light music bed and quiet UI sounds placed by what the picture does (pops, ticks on counters, a soft whoosh on every tile sweep). |
| Pace | 3.0-3.4 words a second, 130-170 words, 45-60 s. Open on the news or a real number. |
| Ending | Ends on its last line with the card holding. |
| Absent on purpose | No face, no captions at the bottom, no lower thirds, no camera shake, no stock footage, no second accent colour, no gradient text, no glows on type, no hard cuts, no small tracked capitals. |

## Safe area

An iPhone does not show the whole 9:16 file: it shows only x 52-1028, and Instagram covers the top 242 px, everything from
y 1610 down, and the like and comment buttons at x 920+ from y 1195. Render 1080x1920 and let backgrounds fill it, but keep
every word, number, logo, card or panel edge and label inside **x 100-980, y 270-1590, and under x 890 below y 1150** (a
centred line down there is at most 700 px wide).

The headline block starts at y 280 and wraps inside x 100-980. The mark sits at y 280 or is left off, not at y 170. The card
is at most 880 wide.

Check with `reels-shared/tools/phoneview.py` (the command is in SKILL.md, step 8): each frame is drawn as the file with the
box on it and as the phone shows it. Look at every tile.
