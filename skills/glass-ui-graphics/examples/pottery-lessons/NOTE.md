# Worked example: a whole 78 s reel, 13 scenes

The finished page of a long film made from a scaffold: kit, 13 scenes, their animation. The words are invented (a
potter who films lessons). It is here to read; it has no footage, so it does not render as it is.

| Scene | Frames | Shape | What is said | Object |
|---|---|---|---|---|
| S1 | 0 to 161 | Hook | "Everyone is asking you as a studio potter to film lessons, but you simply don't have time." | Glass phone; a toggle pill whose white knob is the push target |
| S2 | 161 to 292 | Green world | "Here's how to get a season's worth of lessons for your pupils with only one hour a week." | Clock orb: "Lesson" cards fly out, the hand goes once round; serif word "hour" |
| S3 | 292 to 439 | Studio | "You know that your pottery could be on Instagram, TikTok, Facebook, LinkedIn, Twitter." | Five app tiles with the real logos, each popping on its name |
| S4 | 439 to 629 | Glass tile | "But throwing, glazing, drying, and packing for every market is a full-time job, and you already have one." | Four pips count the jobs, a plus pulses; on "full-time" it turns into a red cross |
| S5 | 629 to 824 | Studio, two beats | "Here's the shortcut." then "Before I explain the routine, make sure you save this lesson so you can come back and practise it in your studio later." | "shortcut" + bulb bubble; punch at 663; "save" heavy with an orange bookmark tile that fills on the word |
| S6 | 824 to 925 | Dark violet | "Once a week, take out your phone, stand it up on a tripod," | The glass phone from the hook tips upright, its screen wakes to the studio with a record dot, a tripod draws under it |
| S7 | 925 to 1216 | Studio, word swaps | "And record yourself talking about what textures your beginners might like, what materials they like, what mistakes you often see them make at the wheel." | Record dot by the line; "textures", "materials", "mistakes" swap in place as the heavy word, three pips count them |
| S8 | 1216 to 1350 | Glass tile | "Answer their questions, show them all the steps. And give honest feedback." | A checklist: three rows tick in orange, the tile warms on the last word |
| S9 | 1350 to 1545 | Studio, two beats | "Then once you've done filming, drop the video into Claude," then "Add this little pottery editing skill into the chat." | A glass chat bar with the Claude logo: a "video" chip drops in, punch at 1448, a "skill" chip drops in, the send button lights |
| S10 | 1545 to 1699 | Violet world | "What comes back can feel like magic." then "Claude will cut a full class lesson for YouTube." | Star orb with sparks, serif "magic."; at 1615 a video card whose timeline is cut twice, YouTube tile |
| S11 | 1699 to 1909 | Studio, two beats | "It will find and clip shorts for busy feeds like Instagram and TikTok." then "It can save the audio for podcasts" | Three vertical clips fan out between Instagram and TikTok tiles; punch at 1840; a waveform between Apple Podcasts and Spotify tiles |
| S12 | 1909 to 2185 | Orange world | "Take the glazes that you mixed and the patterns that you carved and turn them into carousel posts." | Slides are dealt onto a pile, spread into a carousel that swipes with page dots, app tiles |
| S13 | 2185 to 2331 | Studio word | "Make sure you follow me for more tips and tricks on how to run a kiln in your studio." | "follow me" heavy; an orange Follow pill is pressed and turns into a white Following |

The speaker is on screen in seven scenes and off in six, alternating all the way down.

Scene changes (all twelve sit on jump cuts of the clip): S1 to S2 pushes into the knob, which becomes the orb. S2 to S3
defocus push with a burn (burn-20). S3 to S4 pushes into the dark X tile, which becomes the glass tile. S4 to S5 defocus
push with a burn (burn-02). S5 to S6 pushes into the bookmark tile, where the phone arrives. S6 to S7 pushes into the
phone's screen, which shows the studio the speaker is then standing in. S7 to S8 and S8 to S9 are defocus pushes, the
second with a burn (burn-33). S9 to S10 pushes into the send button, which becomes the orb. S10 to S11 defocus push. S11
to S12 pushes into the Apple Podcasts tile, where the first slide lands. S12 to S13 defocus push with a burn (burn-40).
Four burns in 78 s, on the turns of the story.

The clip has five more jump cuts. Two fall in graphic-only scenes (1306, 1615) and cannot be seen. Three fall in
studio scenes (663, 1448, 1840) and each sits in the middle of a `punch()`: 16 frames of push on the speaker, with the
words swapping on the same beat.

What a long film needs that a short one does not:
- The mic was against the jaw: `cutout.json` got one keep box round the mic head only. A bigger box brings the chair in.
- Bits of a chair headrest floated beside the head: `tools/onepiece.py` (and `--chair`) removed them. `chairkill.py`
  does not work when the chair moves.
- Three more colour worlds (dark violet, violet, orange), all in `engine/kit.css`.
- 17 words in the hook, more than the guide's "about 12", reads fine as one sentence building on the phone.
- The page was built from parts (scene markup, scene times, animation, extra CSS) and joined by a short script that also
  placed the burns and 82 sounds by frame number.
- The app logos come from `big-word-app-cards/assets/logos`: copy them into the project's `assets/logos`.
