"""plan.py: the bakery-page example with an on-screen opening: "It has no taste." over the clip, there from the first frame, never said. 52 s.
Copy examples/bakery-page/plan.py to build/v9.py and examples/shift.py to build/shift.py first."""
from shift import *
globals().update(moved(-70, 138)); WORDS = load("words_aligned.json")
C1 = 1.08; BN = 70                                                        # C1: the centre of the move that makes room for the speaker
JUMPS = [(BN, "film burn")] + JUMPS[1:]; BURNS = [(BN, BURNS[0][1])] + BURNS[1:]
LAY = dict(LAY, X=(.875, 540, 2282, 2))                                    # split 2: the picture fills the frame and the speaker waits below it
CAM = [(0, 0, "X"), (C1, .62, "S"), (BN * FR, 0, "F")] + CAM[1:]
REFS = [(0, BN * FR, "S", K + "finished_page.mp4", 4.24, .74, None, dict(open=((985, 506, 569), (985, 365, 822)), shade=(.30, 1541, 110)))] + REFS      # one shot: it fills the frame, then makes room for the speaker. (centre x, centre y, width shown) full and split
HOOK = dict(kind="screen", lead=[(236, 292, "It has no")], key=[("taste.",)], keyat=(104, 268), size=(112, 446), serif=True, move=(C1, -12, .62), out=BN * FR - .06,
 css=".hk .g{padding:.02em .08em .16em .08em;margin:0 -.08em;line-height:1.05}")
LIGHT = dict(path=[(-120, 540), (-20, 642), (110, 696), (330, 718), (560, 722), (790, 704), (970, 624), (1022, 486), (948, 340), (770, 270), (560, 264)], left=(-20, 642), k=(150, 702), m=(560, 722), w=(952, 642), top=(770, 270), behind=(-120, 540),
 run=[(.10, 0), (.24, "L"), (.34, "K"), (.50, "M"), (.70, "W"), (.88, "T"), (1.00, "E")], vis=(.16, .26, .86, .98), arc=(.36, .56, .90, 1.06), word=(0, 1, 2, 3), amp=0, embers=(.30, .74), fine=.86, wall=.45, left_k=1., whoosh=.60)
CAP = [(3, 4, "H"), (5, 7, "S"), (8, 10, "S")] + CAP[3:]; MUSIC = {}
