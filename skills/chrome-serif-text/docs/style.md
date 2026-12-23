# Chrome serif text: the look, and plan.json part by part

## The idea

One uncut-looking talking clip in a warm, slightly lifted grade. Huge italic serif words in chrome sit on the wall **behind** the
head: the real cutout of the speaker covers their lower middle. Each word has a small sans lead-in. Around them, a few
objects picture what is being said, mostly behind the speaker too: three picture cards, white bars, a glowing line graph. Dark
glass chips sit in front.

The worked example is `examples/bake-bread/plan.json` (18 s, invented words). A new project starts from it.

## Type

| Voice | Font | Size | Where |
|---|---|---|---|
| big word | Playfair Display italic, chrome gradient (`.lt`) | 320 px, shrunk to fit 800 px wide | centred, baseline just under the top of the hair |
| lead-in | Inter Tight 500, white | 40 px | above the big word, left, or right with `"place": "right"` |
| side word | Inter Tight 500, white | 40 px | right of the head, at cheek height |
| chip | Inter Tight 600, white on dark glass | 36 px | y 300 centred, or beside the head |

- One word per big word. Four to eight letters read best: with three letters the middle one is behind the head.
- Every word lands on the frame it is spoken: letters come up out of a blur, 35 ms apart, and leave the same way.
- Only what is said goes on screen, spelled as spoken.

## plan.json

Times are seconds on the clip (from `words.txt`). `frame` values are frame numbers at 29.97 fps (from `jumps.txt`).
`null` as an `out` means the end of the film. Delete a whole part (`open`, `card`, `bars`, `graph`, `confetti`) to leave it out.

| Part | Fields | What it does |
|---|---|---|
| `frames` | | length of the film; written by the scaffold |
| `open` | `images` (three files in `assets/img`), `out` | three tall pictures rise behind the head and drift away |
| `lockups` | `small`, `big`, `t_small`, `t_big`, `out`, `place` | a lead-in and its big word. Leave at least 0.1 s between one `out` and the next `t_small` |
| `side` | `text`, `in`, `out` | the small words that finish a phrase, right of the head |
| `chips` | `kind`, `text`, `in`, `out`, `x`, `y` | `ticker` (striped, types on), `chip` (a bell, for an alert), `pill` (with a check, for the payoff). `x: null` centres it |
| `card` | `image`, `in`, `out_frame`, `note`, `note_when`, `before`, `big`, `after`, `t_before`, `t_big`, `t_after` | the key phrase on a full-screen picture, with a notification sliding in. `note: ""` leaves the notification out |
| `bars` | `in`, `out` | five frosted bars rise behind the speaker, one after another |
| `graph` | `in` | the finale: a glowing line climbs across the wall, with a longer push and a small lift of the camera |
| `confetti` | a time | confetti falls from there; for good news only |
| `burns` | `clip`, `frame` | a film burn whose bright peak sits on that frame. No clip twice |
| `camera` | `from`/`from_frame`, `to`/`to_frame`, `s0`, `s1` | one slow push per stretch. Start a new stretch on every burn, at a different scale, so a jump cut reads as a change of shot |

## Rhythm

- A big word every 2 to 2.5 s, on the word the sentence is about. One object at a time, and each pictures what is said.
- The full-screen card once, for the key phrase, 1.3 to 2 s. It is also the place to hide a jump cut.
- Two burns in 18 s: one on a jump cut, one on the way out of the card. Any other jump cut goes under the card.
- End on the payoff word with the graph and the pill.

## Colour

The accent is `#ff6a1f` (note icon, graph fill, confetti) with `#ffb27f` and `#ff8a4a` for the graph line: search for them in
`engine/page.html`. The chrome is the gradient on `.lt`. The grade is in `bake.json`; `"null"` turns it off.

## Pictures

The four pictures in `assets/img` (hourglass, billboard, megaphone, phone) are stand-ins made with an image generator. Replace them
with pictures of what is being said, 752x1344 or any tall 9:16 JPG, from any image generator or free stock you have the rights
to. Dark, warm pictures with one clear object sit best with the grade.

## Sound

`tools/mix.py` places it from the plan: voice loudness evened out, music ducked under it, a soft whoosh under each big word, a
pop on chips, ticks on the bars, a riser into the graph. The peak is held at -1 dBFS.

## Things that break

- Edit `plan.json`, never `index.html`: build.py writes it again each time.
- `text_occluded` in the check is expected for letters behind the head; they carry `data-layout-allow-occlusion`.
- A chair headrest or mic in the cutout is fine here: the same footage is behind it, so it only covers a word or a bar.
- A hat, a tall hairstyle or a face close to the camera leaves no wall for the words. `bake.py` prints how much room there is.
