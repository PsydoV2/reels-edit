# Troubleshooting

| What you see | Why, and the fix |
|---|---|
| `doctor` marks something `!!` | Run the repo's `install.sh`, or install it by hand: ffmpeg (with libx264), Node 22+, numpy. Then `doctor` again. |
| `build` says "the page never logged its events" | A scene threw an error before the engine finished. The output above it shows the message; also try `npx hyperframes@0.10.41 check` inside the run folder. Common: a typo, a word index past the end of the script, `say()` with an empty line. |
| `!! page errors: ...` | The message names the problem. A 404 for a logo means the file isn't in `assets/logos/` (`reel.py logo <slug>`). |
| `!! script words no say() shows: 40-52` | Those words are never on screen. Add them to a `say()`. |
| A card covers the headline | The headline sits between y 240 and 600; cards belong between y 640 and 1540. Move the card down, make it shorter, or set `say(..., { top: 240 })`. |
| A hero word never settles | It was on the phrase's last word, so the phrase leaves before it shrinks home. Move `H` earlier in the phrase or use `k` (`docs/scenes.md`). |
| Text runs out of a card | Typed text wraps at spaces; give the parent a width, or shorten the text. Right-aligned values use `txtR`, not a transform (moves overwrite transforms). |
| A word or object appears late or early | It's timed in seconds somewhere: use `W[i]`. Or the take dropped a word: check the `voice` output. |
| A stretch marked STILL in the review | Nothing moves there. Bring the card's next state forward, add a row or a counter, or split the card in two scenes. The last 1.6 s (the end holding) are fine. |
| `voice` is slow on the first run | It is downloading the speech model (about 500 MB). Give it a few minutes. |
| `voice` says the counts differ | See `docs/voice.md`. |
| Render fails at the browser step on Linux | Chrome's libraries are missing: install libnss3, libgbm1 and the others `npx hyperframes@0.10.41 doctor` names. In a container without a sandbox, run as a normal user or check `npx hyperframes@0.10.41 doctor`. |
| Render is very slow | It renders 60 fps at full quality; `python3 reel.py render --draft` is quicker for checking. |
| Loudness not OK | Lower `voice_lufs` in `project.json` (too loud), or raise it (too quiet); then `voice <take>` again and `finish`. |
| The text looks like the wrong font | Inter, Inter Tight and DM Mono load from the run's `assets/fonts` (`@font-face` in `film.src.html`), so no font download is needed. Check the run still has that folder. |
| A newer HyperFrames breaks something | The tested version is pinned in `config.json` and the reel's `project.json` (`"hyperframes": "hyperframes@0.10.41"`). Keep it, or change it there. |

Still stuck: `npx hyperframes@0.10.41 <command> --help` in the run folder, and `npx hyperframes@0.10.41 check`.
