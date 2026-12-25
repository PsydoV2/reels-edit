# Linux, WSL and Windows

The styles were made on a Mac with small Swift tools. On Linux (WSL is Linux) and on native Windows the same commands run Python ports from `reels-shared/linux`. Use every skill as written: where a skill builds something with `swiftc`, `tools/swiftc` links the port instead, with the same arguments and the same files out.

| Job | Mac | Linux, WSL and Windows |
|---|---|---|
| Person cutout | Apple Vision | Robust Video Matting |
| Object cutout | Apple Vision | IS-Net, plus the person cutout |
| Face position | Apple Vision | MediaPipe |
| Voice isolation | AUSoundIsolation | DeepFilterNet |
| Text on screenshots | Apple Vision | Tesseract |
| Word timings | on-device recognizer (macOS 26) | faster-whisper (downloads its model on first use) |
| Cut and 4K compositor | AVFoundation, Core Image | ffmpeg, OpenCV |
| Encoder | HEVC, hardware | H.264, software |

## What to expect

- **Look at every matte before you build on it.** The models differ from Apple's: things held in the hand, chairs and thin hair are the usual places.
- **Speed.** Measured on 4 cores without a graphics card: person cutout about 6 frames a second, object cutout about one frame in 2 seconds (13 minutes for a 12 second clip; `REELS_FG_MODEL=person` skips it), 4K compositor about 5, plain 4K cut about 30. More cores help.
- **Fonts.** Helvetica Neue, Snell Roundhand, SignPainter, Bodoni and Apple's emoji are not there. Inter Tight, Z003 (Segoe Script on Windows), Caveat, a serif and Noto Color Emoji (Segoe UI Emoji on Windows) take their place. Text widths change, so check the stills.
- **Test voice.** Instead of `say`: `sudo apt install espeak-ng`, then `espeak-ng -f script.txt -w work/vo.wav`. On Windows: `powershell -NoProfile -Command "Add-Type -AssemblyName System.Speech; \$s = New-Object System.Speech.Synthesis.SpeechSynthesizer; \$s.SetOutputToWaveFile('vo.wav'); \$s.Speak((Get-Content script.txt -Raw)); \$s.Dispose()"`, run where `script.txt` is.
- **OCR in other languages.** Set `REELS_LANG=de` and install the language: `sudo apt install tesseract-ocr-deu`.
- **WSL.** Keep projects in the Linux home folder. `/mnt/c` is slow.

## Native Windows

Claude Code has to run its commands with the Bash tool (Git Bash), not PowerShell. `Start Claude Code.cmd` in the `reels` folder sees to that.

- **Quote paths:** `"$PY" "$S/tools/x.py"`. The user folder can have a space in its name.
- **Paths:** give tools `C:/Users/...` with forward slashes. Git Bash also turns `/c/Users/...` into that form when it starts a program, but not inside a JSON file or a script: write `C:/...` there. There is no `/tmp` for Python or ffmpeg: use the project folder.
- **Python** is `~/.cache/reels-edit/venv/bin/python`, as everywhere. It loads `reels-shared/windows/reels_win.py`, which lets the skills' Python start scripts, `npx` and the other tools.
- **`zsh`** is not there. `bash` runs every script in these skills.
- **OCR in other languages:** put the `.traineddata` file in Tesseract's `tessdata` folder.
- **"Access is denied" or a file in use:** close the video player or the Explorer preview that has the file open.

## Settings

| Variable | Does |
|---|---|
| `REELS_FG_MODEL=person` | object cutouts keep only the person, much faster |
| `REELS_THREADS` | processor threads for the models |
| `REELS_MODELS` | where the models are kept |
| `REELS_X264_PRESET`, `REELS_X264_CRF` | speed and quality of the rendered cut (`veryfast`, `16`) |
| `CHROME` | another Chrome |

When something fails: `~/.cache/reels-edit/venv/bin/python ~/.claude/skills/reels-shared/linux/models.py` fetches the models again, and `npx hyperframes@0.10.41 doctor` checks the renderer.
