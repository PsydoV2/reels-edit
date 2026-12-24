# Linux and WSL

The styles were made on a Mac with small Swift tools. On Linux (WSL is Linux) the same commands run Python ports from `reels-shared/linux`. Use every skill as written: where a skill builds something with `swiftc`, `tools/swiftc` links the port instead, with the same arguments and the same files out.

| Job | Mac | Linux and WSL |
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
- **Speed.** Measured on 4 cores without a graphics card: person cutout about 6 frames a second, 4K compositor about 5, plain 4K cut about 30. More cores help.
- **Fonts.** Helvetica Neue, Snell Roundhand, SignPainter, Bodoni and Apple's emoji are not there. Inter Tight, Z003, Caveat, a serif and Noto Color Emoji take their place. Text widths change, so check the stills.
- **Test voice.** Instead of `say`: `sudo apt install espeak-ng`, then `espeak-ng -f script.txt -w work/vo.wav`.
- **OCR in other languages.** Set `REELS_LANG=de` and install the language: `sudo apt install tesseract-ocr-deu`.
- **WSL.** Keep projects in the Linux home folder. `/mnt/c` is slow.

## Settings

| Variable | Does |
|---|---|
| `REELS_FG_MODEL=person` | object cutouts keep only the person, much faster |
| `REELS_THREADS` | processor threads for the models |
| `REELS_MODELS` | where the models are kept |
| `REELS_X264_PRESET`, `REELS_X264_CRF` | speed and quality of the rendered cut (`veryfast`, `16`) |
| `CHROME` | another Chrome |

When something fails: `~/.cache/reels-edit/venv/bin/python ~/.claude/skills/reels-shared/linux/models.py` fetches the models again, and `npx hyperframes@0.10.41 doctor` checks the renderer.
