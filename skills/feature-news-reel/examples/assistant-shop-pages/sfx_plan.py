# The sound plan of this film: paste into the PLAN section of src/mix_sfx.py and re-time to your own words.
# No music: soft air on camera moves, clicks, typing, small pops on badges / ticks
air = "whoosh_soft.wav"
for t in (W[7]-0.3, W[14]-0.3, W[27]-0.3, W[36]-0.35, W[87]-0.3, W[101]-0.3, W[117]-0.3, W[141]-0.3, W[156]-0.3):
    hit(t + 0.35, air, 0)
for t in (W[45]-0.2, W[48], W[55]-0.2, W[64]-0.2, W[69]-0.15, W[83]-0.25, W[113]-0.25, W[135]-0.25, W[148]-0.25):
    hit(t + 0.25, air, -7)
for t in (W[47], W[52], W[63]+0.15, W[71]-0.05):
    hit(t, "tick-1.wav", 2)
for a_, z_ in ((W[37], WE[41]), (W[49], WE[50]), (W[64], WE[66]), (W[67]-0.05, W[67]+0.35), (W[68]-0.05, W[68]+0.35), (W[114], WE[116]-0.2), (W[119], WE[125]), (W[157], W[157]+0.3)):
    typing(a_, z_, max(3, int((z_ - a_) * 7)), -4)
for t in (W[42], W[126], W[159]): hit(t, "pop-2.wav", -3)
for k in range(6): hit(W[12] + k * 0.07, "tick-2.wav", -6)
for t in (W[22]-0.1, W[26]-0.1): hit(t, "pop-3.wav", -2)
for t in (W[53], W[63]+0.35, W[76]+0.2, W[81], W[86]): hit(t, "pop-1.wav", -6)
hit(W[85]-0.05, "ding-1.wav", -4); hit(W[133]-0.05, "ding-2.wav", -7)
for t in (W[151], W[152], W[153], W[154], W[155]): hit(t - 0.05, "pop-1.wav", -6)
hit(W[144], "swish-1.wav", -8); hit(W[147]-0.05, "tick-3.wav", 0)
for t in (W[93], W[96], W[99]): hit(t, "tick-3.wav", -6)
