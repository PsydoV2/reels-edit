# Numbered list overlay: the look in numbers

## The whole idea
One locked shot of someone talking. A title and a numbered list sit on the wall above their head from frame one. All the numbers are already there; the names are not.
Each time an item is named, three things happen on the same frame: the footage cuts to that take, the item's name appears in amber, and the old card is gone.
The new card then rises in over the chest and holds still until the next item. Nothing else moves. There are no captions, no zooms, no transitions and no sound effects.

## The numbers
| | |
|---|---|
| Items / length | 5-10 items; 15-45 s |
| Time per item | what the sentence needs, up to about 4 s; around 2 s feels quick |
| Camera | locked: one crop for the whole reel |
| Jump cuts | exactly on the swaps, one take per item, none anywhere else |
| Swap to first word | .12 s (.06-.24 works) |
| Last word to next swap | .20 s (.06-.36 works) |
| Title | Inter 600, 46 px, white, centred, baseline y 308 |
| List | two columns: numbers x 124 and 569, names x 173 and 620. 31 px with a 45 px step for 7-10 items, 33 px and 49 for 5 or 6, one column with 4 or fewer |
| Colours | white; the live item amber #eea963 (`accent`) |
| Text shadow | 0 1px 5px, 42 % black |
| Card | 700x394 (16:9), x 190-890; y follows the chin, ending by y 1590 |
| Card shadow | blur 9, 34 % black, 4 px down |
| Sound level | -14 LUFS, peak under -1 |
| Music | a soft pulse at 76 BPM, nearly all under 1.2 kHz, at -28 LUFS |
| Effects on the swaps | none |

Everything stays inside x 100-980, y 270-1590, the part of a reel a phone app leaves clear.

## The card's move (the only animation)
- Frame 0 of the swap: the old card is gone in one frame. No fade, no exit. The hands show for that one frame.
- From frame 1: the card rises 64 px on a cubic ease out over .41 s, and fades in on the same curve over .29 s.
- It has real motion blur (half a frame), most visible on the first three frames.
- Then it is still. No float, no zoom, no loop.
- The first card is three frames into its move on frame one, so the reel does not open on an empty chest.

## The cards
Each card is one real example of the thing being named, made to be read in half a second. No two neighbours look alike. That variety is what keeps a locked shot interesting.
- Two to four big words, 75-110 px on a 700 px card, tight tracking. One word gets the treatment: a yellow box, a colour, or a serif italic.
- One strong ground per card: black, white, deep blue, grey, a photo. Change it every card. One white card per reel is plenty.
- One or two big shapes: two logo tiles and a plus, three things in a row, a number per column, a real screen with logos round it.
- A small dark tag bottom right for something true and useful: the price, the tool's name, a short tip.
- Layouts in `engine/parts.py`: `pair`, `lineup`, `levels`, `split`, `halo`, `grid`, `photo`, or your own markup in `card(...)`. Never the same layout twice in a row.
- Check where a picture came from before a card says a tool made it.

## What must stay
The locked shot, the list above the head with every number showing from the start, one amber name at a time, the card's size, place and move, the hard swap on the jump cut, and the stillness.

## What should change every time
The subject, the title, the number of items, the cards (all new), the ground colours, and the amber if the room is already orange behind the words (`accent`). A light yellow or a warm white-gold works; keep it one colour for the whole reel.

## The footage
- Vertical, wide enough to have wall above the head and the chest in frame. A dark or plain wall behind the words. If the wall is bright, this look does not work.
- `cut` picks one crop for the whole reel: as little zoom as gets the lowest chin above the card, never more than 1.15. `frame` {zoom, up, x} in reel.json overrides it.
- A microphone or hands may disappear behind the card. The face may not.
- No grade by default. The look suits a dim room with a well-lit face. `grade` takes an ffmpeg filter if a clip needs a lift.
- Takes run at 1.08x for pace.

## Lists that read well
- Five or more names in one column run down to the head. Two columns from five items up fixes it, and is the default.
- Two to four words is the label length that reads at a glance: "A professional logo designer" becomes "A logo designer".
- A music bed with a lot of deep bass muddies the voice. Pick one that sits mostly in 120-400 Hz.

## What breaks
- The long transcript can miss the first short word of a sentence. Trust the lines `cut` prints under "what the cut says": they are read from the finished cut.
- Names longer than about 24 characters in two columns run into the second column. `verify` checks it.
- A take that starts on a breath makes the swap feel late. The finder wants 80 ms of real sound; if it still catches a breath, start the take later in reel.json.
- Chrome's screenshot window is shorter than asked for, so the tool asks for 200 px more and crops.
- Cards are drawn at twice the size and scaled down. Text under about 24 px on a card cannot be read on a phone.
