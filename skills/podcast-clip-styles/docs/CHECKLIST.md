# Before you deliver

`python3 clip.py check` measures what a script can. This list is what only looking can catch. Use `qa/snap.jpg`
(snap at the key word of every scene), `qa/moves.jpg`, and a contact sheet of the final.

**Every scene**
- [ ] It has a picture idea that comes from its sentence. It is not a caption with a keyword.
- [ ] Its layout differs from the scene before it.
- [ ] Every word on screen is said, spelled as said, and lands on its frame.
- [ ] Nothing is cut off, overlapping or closer than 100 px to an edge (9:16: inside x 100-980, y 270-1590).
- [ ] On the speaker: the face is clear, the type sits on a shaded side, the shot keeps creeping.
- [ ] The hero word reads in one glance from across the room.

**The film**
- [ ] Opens on the speaker's face and first words. Ends on the speaker, the last word gets 0.4 s, the frame closes.
- [ ] Every row of `qa/moves.jpg` carries on from frame to frame. No jump, no flash of an empty panel, no source cut showing.
- [ ] The burn is on the turn, and the face is not washed out for more than a few frames.
- [ ] The look is this film's own: the starter look and starter scenes are gone.
- [ ] -14 LUFS, peak under -1 dBFS. Each sound sits on something visible.

**The report**
- [ ] What you checked by eye, what was measured, what was not checked. The sound was measured, not heard.
- [ ] Third-party footage, music or pictures named, with what needs permission before ad use.

`npx hyperframes check` on these films reports `text_occluded` for words that are mid-dissolve or under a grain layer. Look at
the still for that moment before changing anything.
