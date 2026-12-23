# Yellow caps

9:16, 60 fps, 16.33 s. The words are an invented house painter. `python3 clip.py template yellow-caps [--src your.mp4 --from S]`.

Times in `film.py` and `film.js` are written on a clock one third of a second later than the film (see CLOCK at the top of
`film.py`). The table uses film time.

| time | on screen |
|---|---|
| 0 | speaker, white line then yellow line at chest height |
| 1.87 to 2.67 | a torn paper edge sweeps right to left. Behind it the speaker has moved left and the paint brushes stand on torn paper behind them. A camera cut can hide here |
| 3.6 to 4.6 | the camera slides the other way: the truck comes in on the left. It leaves at 4.92 |
| 6.33 | the caption changes inside a short defocus. A second camera cut can hide here (`CARRY` in `film.js` carries the size across) |
| 7.73 to 8.43 | a second paper edge leaves a grey studio: a house model with brackets and scan lines, which shrinks into the first row of a list. Five pills turn from New to Booked, then one row stays lit |
| 10.3 to 11.1 | one move down to a website window: brackets, a scan bar, a cursor that presses the yellow button |
| 12.0 to 12.7 | the window rides an arc down and becomes the first of three cards over the chest |
| 16.04 | the cards leave in a slice glitch, the film goes out of focus, a thin yellow line passes down |

- **Type**: Archivo at width 125: a light line (weight 340, 48 px) over a heavy yellow line (weight 860, 72 px). Bebas Neue for
  picture labels. Yellow `#F4E21C`, studio grey `#F6F6F7` to `#D6D6D9`.
- **The slides** that make room for the photographs are baked into the footage (`media.slide` in project.json: time, px), and
  the cutout (1.87 to 5.95 s) keeps the speaker in front of them.
- **Smooth at 60 fps**: fast movers get a blur along their path (`mbf()` in `film.js`). The footage keeps its own frames.
- **Pictures** (brushes, truck, house, phone, cards) were made with an image generator. The names in the list are invented.
  Swap in photographs of the things your speaker names.
