"""plan.py: "Sites don't sell", a 53.9 s worked example: a baker on why a template page needs a taste guide. The words are invented and the clip files are
stand-ins (nothing here ships with the skill), so read it for the shape: what covers each jump, how long a picture stays, where the big lines go."""
from base import *
NF = 1616; END = NF * FR                                               # 0.4 s of real footage after the last word
WORDS = load("words_aligned.json"); FIX = {88: "Here's"}
# every jump cut in the footage: (first frame of the new shot, what hides it)
JUMPS = [(33, "inside a small punch under the headline"), (138, "film burn"), (211, "under the hand icing a cake"), (294, "under the hand icing a cake"), (452, "punch-in"), (530, "film burn"),
         (798, "under the product montage"), (1111, "split slides out"), (1313, "film burn"), (1372, "punch-in"), (1490, "punch-out"), (1600, "flow blend, after the last word")]
MORPH = {33: (4, "cut"), 452: (4, "flow"), 1372: (3, "fast"), 1490: (3, "fast"), 1600: (4, "fast")}
PATCH = [(1598, 1616, P + "/assets/v/longer_take.mp4", 2762 * FR - .010)]      # the next frames of the same take, after the cut's last one
# ---- framings of the speaker: one locked crop per layout. (scale: 1 = one 4K pixel, canvas x and y of EYE, split open)
EYE = (1925., 1003.); SHIFT = [(530, 1.65, -.2)]
LAY = {"W": (.81, 570, 972, 0), "W2": (.93, 540, 1064, 0), "F": (1.06, 540, 722, 0), "S": (.875, 540, 1322, 1), "P": (1.25, 540, 832, 0)}
# (centre of the move, length, framing after it); length 0 = the framing changes on that cut, under a burn
CAM = [(0, 0, "W"), (33 * FR, .62, "W2"), (1.95, .62, "S"), (138 * FR, 0, "F"), (452 * FR, .62, "P"), (530 * FR, 0, "F"), (20.96, .62, "S"),
       (23.27, .62, "F"), (32.95, .62, "S"), (1111 * FR, .62, "F"), (1372 * FR, .62, "P"), (1490 * FR, .62, "F")]
# ---- clips on top: (from, to, "S" top half | "F" full screen, file, second in the file, speed, (source x, source y, source width shown), options)
REFS = [
 (1.45, 3.04, "S", K + "finished_page.mp4", 0.0, 1.0, (960, 452, 890), dict(wait=.47)),                    # "To you, this looks like": a screen recording of the page
 (3.04, 138 * FR, "S", K + "finished_page.mp4", 4.28, 1.0, (960, 452, 890), {}),                           # "a great page"
 (211 * FR, 8.76, "F", K + "icing_hand.mp4", 18.50, 1.0, (850, 540, 607), dict(lift=.80)),          # "careful handwork": a hand, a piping bag, one stroke
 (8.76, 297 * FR, "F", K + "icing_hand.mp4", 8.60, .72, (890, 540, 607), {}),
 (12.36, 13.88, "F", "code", 0, 1.0, None, {}),                                                        # "only markup and scripts"
 (20.5, 23.9, "S", P + "/assets/ref/ui.mp4", 0, 1.0, (540, 480, 1080), {}),                            # "drop your menu photo into Claude": build/ui
 (32.5, 34.43, "S", K + "classic_counter.mp4", 7.95, 1.0, (360, 330, 720), {}),                         # "classic"
 (34.43, 36.30, "S", K + "rustic_oven.mp4", 41.99, .26, (360, 640, 684), {}),                        # "rustic"
 (36.30, 37.5, "S", K + "fun_window.mp4", 10.70, 1.0, (360, 860, 720), {}),                           # "fun"
 (1200 * FR, 1313 * FR, "F", "wall", 0, 1.0, None, {}),                                                # "some reels that I want to have my pages feel like"
]
WALL = [[("reel_" + a, t) for a, t in r] for r in [
 [("a", 2.2), ("h", 8.6), ("i", .4), ("c", 8.0), ("e", 19.6)], [("e", 2.2), ("c", 2.6), ("h", 14.6), ("b", 2.6), ("g", 8.2)],
 [("i", 14.6), ("g", 2.4), ("f", 2.75), ("a", 1.9), ("j", 17.4)], [("b", 11.6), ("j", 13.4), ("c", 5.6), ("d", 2.4), ("h", 2.4)],
 [("f", 8.8), ("d", 17.4), ("e", 5.6), ("i", 18.9), ("c", 13.6)]]]
# ---- the product montage, (first frame, clip, second, framing, options): products to "packaging", type to "lettering", mood to "mood"; each group quickens and lands on the word
MONT = [
 (790, "box_stack", 9.64, (425, 352, 372), {}), (798, "street_front", .22, (392, 600, 560), {}), (805, "night_van", 4.98, (420, 730, 570), {}),
 (812, "paper_bag", 25.5, (360, 822, 505), dict(rate=.16)),                                              # "packaging" 27.09
 (830, "box_stack", 13.62, (481, 428, 288), dict(Y=905)), (838, "paper_bag", 26.28, (285, 668, 318), dict(rate=.1)),
 (845, "painted_sign", 3.9, (360, 474, 760), dict(Y=745, bd="k", black=802, pool=0)),                       # "lettering" 28.21
 (861, "@sticker", 3.34, (360, 0, 864), dict(Y=388, bd="k", max=3, pool=0, floor=.03)), (870, "menu_letters", 13.1, (360, 608, 720), dict(Y=800)), (879, "menu_letters", 2.12, (302, 800, 600), dict(bd="k", fade=(1010, 1176))),
 (889, "apron_shelf", 6.35, (360, 785, 684), dict(Y=1050, bd="r")), (898, "street_front", 5.1, (360, 640, 720), {}), (907, "night_van", 9.15, (360, 640, 720), {}), (915, "street_front", 14.5, (360, 640, 720), {}),
 (922, "night_van", 7.2, (330, 700, 600), {}), (929, "morning_queue", 2.2, (360, 600, 700), {}),
 (935, "open_sign", 1.05, (360, 640, 720), {}),                                                        # "mood" 31.23
]
MEND = 949; FLASH = (790, 889); PUSH3 = (830,)
# ---- film burns: (first frame of the new shot, clip). LOOP: one clip split at its peak, its front half ends the reel and its back half opens it
BURNS = [(138, "burn-20"), (530, "burn-40"), (1313, "burn-33")]; LOOP = "burn-44"
# ---- the headline and its light
HOOK = dict(kind="spoken", lead=[(330, 306, [("Sites", .10), ("don't", .50)])], key=[("sell", .835, .062)], keyat=(300, 372), size=(98, 340), out=1.70, zoom=1.035, covers=(0, 1, 2))
LIGHT = dict(path=[(1010, 1330), (850, 1130), (640, 980), (400, 905), (190, 850), (84, 762), (150, 716), (330, 738), (560, 748), (790, 726), (965, 640), (1012, 500), (930, 372), (760, 318), (560, 322)],
 left=(84, 762), k=(170, 716), w=(930, 660), top=(760, 318), behind=(330, 885), run=[(-.4, 0), (0, 180), (.50, "L"), (.80, "K"), (1.10, "W"), (1.44, "T"), (1.62, "E")],
 vis=(0, .10, 1.40, 1.66), first=.55, arc=(.84, 1.12, 1.60, 1.88), word=(.80, 1.02, 1.55, 1.85), embers=(.70, 1.42), whoosh=.98)
# ---- captions (first word, last word, place) and hot lines (lead words, key words, serif words, out)
CAP = [(3, 7, "S"), (8, 10, "S"), (11, 14, "S"), (15, 18, "F"), (19, 22, "F"), (23, 24, "F"), (25, 28, "F"), (29, 31, "F"), (32, 37, "F"), (38, 40, "F"), (41, 42, "F"), (43, 49, "F"),
       (50, 55, "F"), (56, 58, "F"), (59, 63, "F"), (64, 68, "F"), (69, 71, "F"), (72, 75, "S"), (76, 77, "S"), (78, 81, "F"), (88, 90, "F"), (91, 93, "F"), (94, 97, "F"),
       (98, 100, "F"), (101, 103, "F"), (104, 107, "F"), (108, 112, "S"), (113, 114, "S"), (115, 116, "S"), (117, 121, "F"), (122, 123, "F"), (124, 127, "F"), (128, 132, "F"), (133, 135, "F"),
       (136, 139, "F"), (140, 141, "F"), (142, 145, "F"), (146, 150, "F"), (151, 155, "F"), (156, 159, "F"), (160, 163, "F"), (164, 168, "F"), (169, 171, "F"), (172, 173, "F"), (174, 176, "F")]
FIRST = {3: 2.05}                                                      # "To you," is said under the headline; it joins its phrase when the headline has gone
HOT = [((82, 85), (86, 87), (86,), 26.36), ((177, 178), (179, 179), (179,), END - .04)]
MUSIC = {}
