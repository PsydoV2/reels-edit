# Cyan glow

16:9, 30 fps, 14.6 s. Four scenes of about 3 s, three changes. The words are an invented studio owner.
`python3 clip.py template cyan-glow [--src your.mp4 --from S]`.

| time | on screen |
|---|---|
| 0 to 3.7 | speaker left. "We are really no longer a / pottery studio." The same line then changes in place: it dims, "no longer" drops out, each word lights again as it is repeated, "pottery" rolls into "hobby". |
| 3.7 to 6.7 | off-white. "We're really a / hobby studio." Two orbit curves draw themselves and ten blue icon chips (drawn, no words) drift round. |
| 6.7 to 11.6 | dark, a glowing blue ring. One person inside the ring links up on each word of "sit down with"; twelve lines reach past the ring on "invite". |
| 11.6 to 14.6 | speaker. "but we don't lose / that." The picture falls out of focus and fades. |

- **Changes**: a soft pixel wipe from 3.35 s, a dissolve with a slow push 6.45 to 7.0 s, a soft pixel wipe from 11.40 s.
  Blocks are 160 px, one fixed blue each, about 0.75 s from first to last.
- **Type**: Inter Tight 300 at 50 px (word spacing 0.5em) over Cormorant Garamond 600 at 142 to 196 px.
- **The bar** is 34% of the keyword's height, from 51% down, `#22B2F4` to `#8FDDFF` with a cyan glow. It wipes in 0.2 s before
  the word, then the word resolves on it.
- **Colours**: accent `#38BDF8`, blues `#3B97EE` `#2F6FE8`, paper `#F4F4F0`, night `#111A2C` to `#090A0D`.
- **Ending**: the last line stays sharp over the blurred picture, then all fades 13.9 to 14.5 s. If your speaker goes straight
  on to the next sentence, fade the voice in the gap and hold the plate's last clean frame under the blur.
- No cutout needed.
