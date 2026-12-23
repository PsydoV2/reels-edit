# Assistant shop pages: a whole explainer to learn from

An invented launch: "Marlo", an assistant app, lets shops add their own pages. 14 scenes, 165 words, about a minute, no music.
The app, the shops, the headlines and every number are made up. In a real film the headlines, the help-center quote and
the facts come from real sources.

See it run:

```bash
python3 ~/.claude/skills/feature-news-reel/scripts/new_reel.py shop-pages-demo --example assistant-shop-pages
```

That copies the scenes, `script.txt`, the word times in `words.json`, the pictures in `real/`, the sound plan and the `SHOW`
map (`show.json`) into a fresh project. There is no voice file. Add one with `python3 src/voice.py your-take.mp3` and the
picture re-times to it.

## Canvas map

Plan the canvas before writing any scenes. This is where each area sits in world coordinates, and the camera's X, Y and
scale for its shots:

| Scene | Area | Camera |
|---|---|---|
| 1 hook | app window, 0,0 to 1560,1300 | starts at 780,650 ×0.68, then zooms into the sidebar at 300,470 ×1.3 |
| 1 "competitors haven't noticed" | wall of 6 listings, 1940-2860 × 230-1180 | flies to 2400,700 ×0.95 |
| 2 name | logo and name lockup | 2290,1800 ×1.0 |
| 3 date, free | date tile, Free tile, 2 headline cards under them | 2400,2420 ×0.92 |
| 4 reach | counter, dots grid | 550,2590 ×0.95, then back into the window at 960,650 ×0.86 |
| 5-8 setup | inside the window: Shop Desk pages with a step rail, search, claim, verify modal, editor, product table, ID check, profile | 960,650-930 ×0.86-0.93, then 760,640 ×1.3 for the badge |
| 9 insights | dashboard panel at 3200,100 | 3700,560 to 900 |
| 10 agent | node diagram at y 2100, phone at 3450,2410 | 3700,2160, then 3700,2860 |
| 11-12 compare | back in the window: compare prompt, two answer cards, wires | 960,650, then 1250,760 ×1.05, then 1000,840 ×0.86 |
| 13 limit | ranking rows at 1940,3560, help-center quote, checklist at 4560 | 2400,3830, then 2400,4880 |
| 14 CTA | lockup and comment field at y 3900-4240 | 540,4120, pushing to ×1.12 |

## Honest labels in this film

- The dashboard is captioned "Example numbers" and the listings wall "Example listings in Marlo". Do the same with
  anything illustrative in yours.
- Competitors in a "you vs them" are always invented names, never a real business.
- The limit ("claiming won't buy you a higher ranking") is said out loud, with the company's own words on screen.
