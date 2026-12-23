# Troubleshooting

| What you see | Why, and the fix |
|---|---|
| `doctor` marks something `!!` | Run the repo's `install.sh`, or install it by hand: ffmpeg (with libx264), Node 22+, numpy. Then `doctor` again. |
| `build` says "the page never logged its events" | A scene threw an error before the engine finished. The output above it shows the message; also try `npx hyperframes@0.10.41 check` inside the run folder. Common: a typo, a word index past the end of the script, `say()` with an empty line. |
| `!! page errors: ...` | The message names the problem. A 404 for a logo means the file isn't in `assets/logos/` (`reel.py logo <slug>`). |
| `!! script words no say() shows: 40-52` | Those words are never on screen. Add them to a `say()`. |
| Words overlap an object | Objects belong above y 1200; the words sit around y 1400. Move the object up or the words (`say(..., { cy: 1500 })`). |
| A word or object appears late or early | It's timed in seconds somewhere: use `W[i]`. Or the take dropped a word: check the `voice` output. |
| A stretch marked STILL in the review | Nothing moves there. Add a `drift`, start the next object sooner, or shorten the hold. The last 2 s (the end card holding) are fine. |
| Grey "clip" boxes in the render | The plates are missing or out of date: `python3 reel.py plates`, then render. `finish` does this. |
| `plates` says "almost the whole film is clips" | Too many `vid` windows. Keep clean stretches between them (`docs/plates.md`). |
| `voice` is slow on the first run | It is downloading the speech model (about 500 MB). Give it a few minutes. |
| `voice` says the counts differ | See `docs/voice.md`. |
| Render fails at the browser step on Linux | Chrome's libraries are missing: install libnss3, libgbm1 and the others `npx hyperframes@0.10.41 doctor` names. In a container without a sandbox, run as a normal user or check `npx hyperframes@0.10.41 doctor`. |
| Render is very slow | It renders 60 fps at full quality; `python3 reel.py render --draft` is quicker for checking. |
| Loudness not OK | Lower `voice_lufs` in `project.json` (too loud), or raise it (too quiet); then `voice <take>` again and `finish`. |
| The text looks like the wrong font | The render fetches Inter from Google Fonts: it needs a connection the first time. |
| A newer HyperFrames breaks something | The tested version is pinned in `config.json` and the reel's `project.json` (`"hyperframes": "hyperframes@0.10.41"`). Keep it, or change it there. |

Still stuck: `npx hyperframes@0.10.41 <command> --help` in the run folder, and `npx hyperframes@0.10.41 check`.
