# Blank: the starting point for a new style

This is not a look. It is the machinery every style needs (timeline, word times, scenes, footage plates, a
caption, corner labels, a travelling point, line drawing, typing) with defaults plain enough that nobody
would ship them: a dark flat ground, one sans family, words that fade up.

Use it when the look someone wants is neither loud nor soft. `reference/new-style.md` is the method; this
page says what to decide in each of the engine's four marked blocks (`src/film.src.html`).

| Block | Decide | Until you do |
|---|---|---|
| GROUND | What is behind everything, and what it does over time | flat `theme.ground` |
| TYPE | Faces and weights; whether the narration is the type or sits in a caption; how the spoken word is marked | Inter 500 / 700; caption on, following `script.txt` |
| MOVES | How a thing arrives and how it leaves (`arrive`, `leave`): duration, ease, from where | 0.4 s fade with a 12 px rise |
| SURFACES | Boxes, cards, windows, line weight, the travelling point's shape | 2 px outlined box, 3 px lines, a 14 px dot |

Rewrite `arrive` and `leave` first. A style is recognised by how things come and go long before anyone
notices its colours.

Then delete what the style refuses. A style with no caption deletes the `caption(LINES)` call; one with
nothing travelling never calls `pointShow`. What a style never does is as much of it as what it does.

Both finished engines are there to take from. They share this core, so a helper lifted from
`styles/loud/film.src.html` (letters that stretch in, the comet, slicing, floods, UI windows) or
`styles/soft/film.src.html` (blur-in words, bloom, grain, glass) drops into this one. A dark, calm,
typographic look might take soft's pace and loud's ground.

When the film is accepted, save the result as its own style (`reference/new-style.md`, last step).
