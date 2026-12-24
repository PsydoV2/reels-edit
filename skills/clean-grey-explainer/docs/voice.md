# The voice

The picture is timed to the voice: `reel.py voice` trims its pauses, levels it to -15 LUFS, transcribes it
(`reels-shared/tools/transcribe.py`: Whisper on your own machine, downloaded on first use) and lines the heard words up with
`script.txt` into `work/words.json`. The scenes follow on their own, because they are timed with word indexes.

## A. Any file

```bash
python3 reel.py voice /path/to/take.mp3      # mp3, wav, m4a or aiff
```

A narration you recorded, or the output of any text-to-speech you have the rights to use. For a quick free test on a Mac:
`say -o ~/reels/<name>/work/vo.aiff -f ~/reels/<name>/script.txt`. On Linux: `espeak-ng -w ~/reels/<name>/work/vo.wav -f ~/reels/<name>/script.txt`.

Ask a text-to-speech voice for a fast, confident read with barely any pauses. Around 3.3 words a second suits this style.

## B. ElevenLabs API

```bash
export ELEVENLABS_API_KEY=...          # from the environment or a secret store, never written into a file here
python3 reel.py voice-tts
```

Set `config.json` → `voice.elevenlabs.voice_id` to the voice to use first (from the ElevenLabs voice library), and
`model_id` if you want another model. Each run of the command is one paid call: ask before making it.

## Check the take

`voice` prints `N script words; N heard` and every place they differ.
- A word split or joined by the recogniser ("flipbook" heard as "flip book") is harmless.
- A dropped or added word means the take doesn't match the script: fix the script line to what was said, or
  retake once.
- Then `python3 reel.py build` and look at a few moments again with `snap`.

## Rules

- Never speed up or time-stretch a take; it makes the voice sound less human. Pace comes from the trimmed pauses
  (`project.json` → `pace`) and from how the take is read.
- `voice <file> 1.05` would speed it up: don't.
- Write numbers and names in the script the way they should be said (`docs/script.md`).
