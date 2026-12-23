from kit import *
# Every time comes from the voice: f.w("word") is when a word starts, f.w("word", 2) the second time it is said, f.e("word") when it ends.

f = Film("petrol")                      # navy, petrol, forest, plum, rust, or left="#..", right="#..", angle=12
END = f.dur

f.view(0, "stage", "pull", till=END)    # 'room' = the real wall, 'stage' = the backdrop. Switch on a word, never with a hard cut: f.view(f.cut(f.w("so")), "room", till=...)
f.cam(0, 540, 480, 1.0, 0)              # the canvas, at home on the backdrop

# f.lockup([("hv", "word"), ("it", "word")], y=410, size=190, at=[f.w("..."), f.w("...")], out=f.w("..."), where="world")
# f.panel(1700, 0, 820, 424, bar("title") + row("one") + row("two") + row("three") + row("four")); f.cam(f.w("..."), 2110, 345, 1.16)

f.caps(skip=[])                         # leave out the moments a lockup already says: skip=[(from, to), ...]
f.save()
