# scene changes: smears, glitches, things rushing the lens
for n, t in enumerate((W[10] - 0.14, W[17] - 0.22, W[22] - 0.2, W[26] - 0.14, W[63] - 0.2, W[75] - 0.2, W[87] - 0.14, W[90] - 0.2, W[126] - 0.2, W[133] - 0.2, W[145] - 0.14)):
    hit(t - 0.02, "whoosh-1.wav" if n % 2 else "swish-1.wav", 1)
# 1 · would it surprise you / just text?
hit(0.05, "swish-2.wav", -2); slam(W[0] + 0.04, -7); hit(W[2], "pop-3.wav", 2); hit(W[3] + 0.3, "swish-1.wav", -4)
hit(W[5] - 0.05, "swish-1.wav", -1)                                  # the comet draws the frame
slam(W[8] - 0.02, -4); slam(W[9] - 0.02, -1, True)
# 2 · no video editor, no timeline, no keyframes
slam(W[10] - 0.02, -3); hit(W[13] - 0.03, "pop-3.wav", 3); hit(W[15] - 0.03, "pop-3.wav", 3)
for i in (12, 14, 16): hit(WE[i] + 0.06, "marker-1.wav", -2)        # each one struck out
hit(W[14] + 0.12, "swish-2.wav", 5); slam(W[14] + 0.17, -3)         # the cut
for k in range(9): hit(W[16] + k * 0.05, tick(k), 3)                # keyframes scatter
hit(W[16] + 0.1, "whoosh-2.wav", -2)
# 3 · words (on the music's first hit)
slam(W[21] - 0.05, 2, True); hit(W[21] + 0.5, "swish-1.wav", -4)
# 4 · you don't draw anything / write what you need
slam(W[22] - 0.02, -6); hit(W[24] - 0.02, "pop-3.wav", 2); slam(W[25] - 0.02, -3)
hit(W[26] - 0.05, "whoosh-1.wav", 1)                                 # the composer arrives
typing(W[28], W[31] + 0.25, 10)
# 5 · for example: the request
hit(W[32] - 0.12, "swish-1.wav"); slam(W[32] - 0.02, -6)
for i in range(34, 47): hit(W[i] - 0.02, tick(i), -1); hit(W[i] + 0.07, tick(i + 1), -3)
for i, f in ((39, "pop-1.wav"), (41, "pop-2.wav"), (44, "pop-3.wav")): hit(W[i] - 0.03, f, 3)
slam(W[39] - 0.04, -5)                                               # the band comes in
ts = W[47] - 0.24
hit(ts - 0.03, "pop-3.wav", 4); hit(ts + 0.05, "whoosh-2.wav", 3)   # send: the flood
# 6 · now here's the clever part
for i in (47, 48, 49): hit(W[i] - 0.02, "pop-1.wav", 1)
slam(W[50] - 0.04, 1, True); slam(W[51] - 0.03, -1); hit(W[52] - 0.18, "swish-1.wav", 1)
# 7 · not a video; code
hit(W[53] + 0.1, "swish-1.wav", -3); hit(W[54] + 0.1, "pop-2.wav", 1)
slam(W[56] + 0.1, -1); hit(W[57] - 0.12, "whoosh-1.wav", -2)        # NOPE, and the tile falls
hit(W[57] + 0.12, "swish-2.wav", 2); hit(W[57] + 0.25, "whoosh-1.wav", -3)
for i in range(12): hit(W[58] + 0.3 + i * 0.1, tick(i))
slam(W[62] - 0.02, -1, True)
# 8 · each word, shape, camera move; arithmetic over time
hit(W[64] - 0.03, "pop-1.wav", 2); hit(W[66] - 0.03, "pop-2.wav", 2); hit(W[68] + 0.12, "whoosh-2.wav", -1)
typing(W[72] - 0.06, W[72] + 0.3, 6, 1); hit(W[73] - 0.02, "marker-2.wav", -3)
# 9 · rendered frame by frame, thirty a second, into one film
hit(W[78] - 0.05, "ding-2.wav", 2)
for t in (W[79], W[80], W[81], W[81] + 0.24): hit(t + 0.03, "shutter.wav")
slam(W[83] - 0.04, -4)
for k in range(0, 30, 2): hit(W[83] + k / 30, "shutter.wav" if k % 6 == 0 else tick(k), -4 if k % 6 == 0 else 0)
tp = W[89] - 0.1
hit(W[87] - 0.02, "pop-3.wav", 1); hit(tp - 0.01, "pop-1.wav", 5); slam(tp, -5)
# 10 · the old way / the new way / done
slam(W[90] - 0.02, -7)
for k, i in enumerate((93, 94, 95, 97)): hit(W[i] - 0.06, "impact-2.wav", -7 + (4 if i == 94 else 0)); hit(W[i] - 0.05, tick(k), 4)
tx = W[98] - 0.02
hit(tx + 0.04, "swish-2.wav", 5); slam(tx + 0.07, -3); hit(tx + 0.12, "whoosh-2.wav", -1)
for i in (99, 100, 101): hit(W[i] - 0.05, "pop-2.wav", 4); hit(W[i] - 0.2, "swish-2.wav", -3)
slam(W[102] - 0.03, 2, True); hit(W[103] - 0.4, "whoosh-2.wav", 2)  # Done., then straight through the O
# 11 · three requests, three rewrites
hit(W[103] - 0.16, "whoosh-1.wav", 1)
tX = [min(WE[114] + 0.08, W[115] - 0.1), min(WE[117] + 0.08, W[118] - 0.1), min(WE[121] + 0.08, W[122] - 0.1)]
for k, (a, z) in enumerate(((111, 114), (115, 117), (118, 121))):
    hit(W[a] - 0.1, "pop-1.wav"); typing(W[a], WE[z], 6); hit(tX[k] - 0.18, "swish-1.wav", -3); hit(tX[k], ("pop-2.wav", "pop-3.wav", "ding-2.wav")[k], 3)
hit(W[123] - 0.05, "swish-1.wav", -1); slam(W[124] - 0.02, -4)
# 12 · does this retire every editor? not quite.
slam(W[126] - 0.02, -6); hit(W[129] - 0.02, "pop-3.wav", 2); hit(W[128], "swish-1.wav", -5)
slam(W[131] - 0.03, 1, True)                                         # with the band coming back
# 13 · idea → finished animation → one page → pretty neat
hit(W[137] - 0.08, "pop-1.wav", 2); hit(W[138] + 0.3, "whoosh-2.wav", -3); slam(W[138] + 0.95, -5)
hit(W[143] - 0.06, "pop-3.wav", 4)
hit(W[146] - 0.08, "riser-2.wav")                                   # the one riser, into the last two words
slam(W[146] - 0.03, -2); slam(W[147] - 0.03, 3, True)               # NEAT. (the music stops here)
tE = W[147] + 1.3
hit(tE + 0.05, "swish-1.wav", -2); hit(tE + 0.4, "pop-2.wav")
typing(tE + 0.75, tE + 1.17, 6, 2); hit(tE + 1.58, "pop-3.wav", 3); hit(tE + 1.64, "ding-1.wav", 2)
