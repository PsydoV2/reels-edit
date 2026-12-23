# Writing the script

`script.txt`, in the run folder. 150-190 words, which the voice says in about 45-57 s (this style runs fast,
about 3.35 words a second, with almost no pauses).

## Shape

The example (`examples/video-as-code/script.txt`) follows this, line for line:

| | what it does | example |
|---|---|---|
| 1 | **The claim**, in the first two seconds. No greeting, no "in this video". | This whole video was written by Claude as code. |
| 2 | A quick list of three that sharpens it. | No After Effects, no editor, no timeline. |
| 3 | Name the thing, and one fact that makes people care. | The tool behind it is called HyperFrames, and it's free and open source. |
| 4 | The hinge. | Here's how it works. |
| 5-8 | How it works, two to four sentences, each one something you can draw. | Claude writes the whole animation as a web page. |
| 9-10 | One analogy, then the analogy made concrete. | Think of it like a flipbook. |
| 11 | The turn. | Now here's the part that makes it different. |
| 12-14 | What changes for the viewer, with three short examples. | Make it faster. Change the colors. Swap the music. |
| 15-16 | One honest limit. | It does have one limit. Claude can't watch what it made... |
| 17 | A line that lands. | But the hours of keyframing are gone. |
| 18 | The call to action. | Comment FRAMES, and I'll send you the short guide I used to make this. |

Other shapes work (three tips, a before and after, a myth and the truth) as long as the first line is the claim,
there is a turn, there is a limit, and every line can be drawn.

## Rules

- **One sentence or clause per line.** Each line becomes one or two phrases on screen.
- **Every line must be drawable.** If you can't say what object is on screen for it, rewrite the line.
- **Short spoken sentences**, one idea each, plain words a 12-year-old knows.
- **Numbers as words** ("thirty", "two hundred"), so the voice and the speech recogniser agree with the script.
- **Acronyms**: put how to say them in `config.json` → `voice.say_as` ("FAQ": "F.A.Q."). A comment keyword in
  capitals (FRAMES) is said as a word automatically.
- **True.** For a real product, check its own site. Copy names exactly as written.
- **The call to action** promises only what exists (SKILL.md, hard rule 5). Without a freebie:
  "Follow for more tools like this." with `followCard`.
- **No filler or hype**: no "game-changer", "revolutionary", "unlock", "dive in", "let's", no em dashes, no
  rhetorical "What if I told you".

## title.txt and caption.txt

- `title.txt`: the claim as a short title. It names the copy in `deliver_dir`, if you set one.
- `caption.txt`: two or three short paragraphs: the claim, the one fact or how-to worth saving, the call to
  action again. At most three hashtags, or none.
