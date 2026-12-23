# youtube-broll-edit: style rules

1920×1080 composition rendered at 4K. Shared rules (face keep-out, columns, glass, fonts, SFX levels, audio chain)
are youtube-full-edit's `reference/style.md`. This file covers what b-roll adds.

## Cutaways

- **Trigger:** the speaker names a specific product, site, article, feature, price, number on a page, or one of their screens.
  General talk stays on the face.
- **Timing:** cut in 0.1-0.2 s before the word that names it; out when they move to a new thought (not mid-sentence).
  4-15 s. Under 4 s feels like a flash (that is for openings); over 15 s, come back to the face and go out again.
- **Choreography** (`cutaway(beats=...)`): one camera move per sentence, held at least 1.5 s.
  1. Arrive (tilt-in for a site, rise for an app, snap for "look at this headline").
  2. First zoom on the first thing named, `flat=True` so it reads.
  3. The annotation that matches the words: a sentence is read → `highlight`; one number or button is named →
     `circle`; "this part" → `focus`; a headline → `popout`.
  4. `scroll` or `reset` when the talk moves to the next point on the same page.
  5. Leave when the talk leaves.
  At most two annotations visible at once; each clears at the next zoom/scroll.
- **Scenes** (`scene(fx=...)`), when a scene says it better than a page:
  | Scene | When you hear |
  |---|---|
  | `click_demo` | "you just click", "hit publish", any one-step action |
  | `screen_change` | before / after, old version / new version, competitor vs. this |
  | `count_up` | a number that is the point ("it saves nine hours") |
  Everything else is a `cutaway`: "look at this part" is `zoom` then `focus`, a number on a dashboard is `zoom` then `circle` or
  `popout`, and an app shown for the first time is the tilt-in entrance.
  Land each scene's beat options (`at_click`, `at_change`, `at_count`) on the words.

## Side moments

- 2-5 s, in the column opposite the gesturing hand; `side()` slides the speaker over (x ±0.045, s 1.08) and back.
- `blur_line` for the sentence that is the point (Montserrat + one orange serif word), or a figure from
  youtube-full-edit's `figures.md` for a concept with no screen (a hub of logos, a chart drawing itself).
- Never during a cutaway, never two at once, never over the face keep-out.

## Pacing guide

| Video length | Cutaways | Side moments | Topic dissolves |
|---|---|---|---|
| 8-12 min | 6-12 | 6-12 | 1-3 |
| 20-30 min | 12-25 | 10-20 | 3-6 |

Leave at least 20 s of plain talking after any cutaway that ran over 10 s.

## Sound

youtube-full-edit levels: whoosh -30 into a cutaway (none out), marker -31, scribble -30, pop -30/-33, tick -36 to -40,
ding -30 when a number lands. No music unless asked; then one steady bed with youtube-full-edit's `music.py --bed -30`.
