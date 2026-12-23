# Real video in windows (plates)

The signature of this style: windows inside the film play real moving video. Here the video is the film
itself: a browser shows the page being built, a phone plays the reel, a flipbook flips through its own frames.

## How it works

1. A scene asks for a clip: `vid(browser.content, "selfA", 0, 0, w, h, 0, { at: W[37] - 0.14, from: 5.5 })`.
   Before the clips exist it shows a grey "clip" box.
2. `build` logs every `vid` (its window: when it starts and ends, its size, `from`) and every `still(n)`.
3. `python3 reel.py plates` (run by `finish`) renders a draft of the film, finds the stretches of the draft that
   show no clip or still themselves (those would show grey boxes), and cuts each clip from them: from its
   `from` second, running on into the next clean stretch if it needs more time. Stills are taken at the ends of
   sentences in clean stretches.
4. It writes `assets/plates/<id>.mp4`, `assets/stills/fNN.jpg` and `src/plates.json`, and rebuilds. Now the
   windows play the clips.

## Choosing `from`

Pick a second where the film looks its best and reads at a small size: the hook (big objects), a busy diagram.
`from` must fall outside every window that plays a clip; otherwise the tool starts at the next clean stretch and
says so. Leave `from` out and it picks clean stretches in order.

## Rules

- Rerun `plates` after any change that moves the picture (`finish` always does).
- A clip window should be at least 300 px wide; smaller reads as noise.
- At most three clip windows per film, and not back to back: they need clean stretches to be cut from.
- Real footage of a product (a screen recording, a clip the user supplied) works the same way: save it as
  `assets/plates/<id>.mp4` and add an entry to `src/plates.json` by hand
  (`{"id": "demo", "src": "assets/plates/demo.mp4", "start": 12.3, "end": 18.0, "media_start": 0, "length": 9.5, "keep": true}`;
  `start`/`end` are film seconds, or `{"w": 37, "o": -0.14}` for a word index plus an offset). `"keep": true` stops
  `plates` from dropping it. Don't call `vid` for that id. Then place it with
  `const pl = plate("demo"); browser.content.appendChild(pl); put(pl, 0, 0, w, h);`.
