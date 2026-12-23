"""plan.py: the bakery-page example with a spoken opening, "Out of the oven, you could probably get an okay page." 55 s. The line comes from an earlier take
of the same recording. Copy examples/bakery-page/plan.py to build/v9.py and examples/shift.py to build/shift.py first."""
from shift import *
globals().update(moved(31, 138)); WORDS = load("words_aligned.json")       # "gone" in the words marks the ones this cut no longer says
HJ = 110; C1 = HJ * FR; BN = 169 + 2                                      # HJ: where the earlier take gives way to the next one, under the split sliding in. BN: the burn that follows the opening
JUMPS = [(HJ, "split slides in"), (BN, "film burn")] + JUMPS[1:]; BURNS = [(BN, BURNS[0][1])] + BURNS[1:]
CAM = [(0, 0, "W2"), (C1, .50, "S"), (BN * FR, 0, "F")] + CAM[1:]
SHIFT = [(HJ, 0., .5)] + SHIFT
PATCH = [(101, HJ, P + "/assets/v/earlier_take.mp4", 654 * FR - .010)] + PATCH      # the next frames of that take, so the speaker keeps moving until the split covers them
TOE = (HJ, [0, 5, 30, 90, 150, 255], [0, 1, 23, 87, 150, 255])            # that recording has slightly lifted blacks; only they come down
REFS = [(C1 - .5, 4.91, "S", K + "finished_page.mp4", 0.0, 1.0, (960, 452, 890), dict(wait=.47)), (4.91, BN * FR, "S", K + "finished_page.mp4", 4.28, 1.0, (960, 452, 890), {})] + REFS
HOOK = dict(kind="spoken", said="Out of the oven, you could probably get an okay page", size=(74, 190), keyat=(104, 476), out=C1 - .165,
 lead=[(116, 334, [("Out", .30), ("of", .43), ("the", .54), ("oven,", .64)]), (116, 414, [("you", 1.43), ("could", 1.58), ("probably", 1.71), ("get", 2.21), ("an", 2.35)])], key=[("okay", 2.50, .050), ("page", 3.04, .036)])
LIGHT = dict(path=[(1010, 1330), (850, 1130), (640, 980), (400, 905), (190, 850), (72, 768), (140, 726), (330, 744), (560, 752), (790, 734), (975, 660), (1024, 510), (940, 352), (760, 296), (560, 300)],
 left=(72, 768), k=(150, 726), m=(560, 752), w=(950, 676), top=(760, 296), behind=(330, 885), run=[(1.10, 0), (1.52, 180), (2.10, "L"), (2.46, "K"), (2.80, "M"), (3.02, "M+"), (3.24, "W"), (3.40, "T"), (3.52, "E")],
 vis=(1.50, 1.66, 3.34, 3.50), arc=(2.50, 2.80, 3.34, 3.50), word=(2.46, 2.72, 3.34, 3.52), embers=(2.36, 3.24), whoosh=2.70)
CAP = [(3, 7, "S"), (8, 10, "S")] + CAP[3:]; MUSIC = {}
