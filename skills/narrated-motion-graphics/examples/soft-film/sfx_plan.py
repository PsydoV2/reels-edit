# THE PLAN (soft film): very few sounds, all quiet. Air for the changes of world, a soft key for typing,
# a small tone when something is sent. Nothing percussive.
T = lambda i, o=0.0: W[i] + o
hit(0.15, "whoosh-1.wav", -3)                                  # the sky opens
hit(T(7, -0.45), "whoosh-1.wav", -4)                           # bloom to paper
typing(T(14, 0.1), T(19, 0.3), 14, -7)                         # the note is typed
hit(WE[19] + 0.2, "ding-2.wav", -4)                            # sent
hit(T(20, -0.5), "whoosh-1.wav", -6)                           # silk
hit(T(33, -0.5), "whoosh-1.wav", -7)
typing(T(37), T(41), 10, -8)                                   # the clip request
hit(T(40, 0.9), "ding-1.wav", -6)                              # the picture arrives
for i in (46, 49): hit(T(i, -0.2), "pop-1.wav", -9)            # the other two stills
hit(WE[57] + 0.5, "whoosh-2.wav", -5)                          # the plane's frame opens to the whole screen
hit(T(72, -0.55), "whoosh-1.wav", -4)                          # bloom back to paper
hit(T(84, -0.1), "whoosh-1.wav", -6)                           # the page opens into a frame
typing(T(90, -0.05), T(90, 0.5), 6, -6)                        # YOURS
hit(WE[96] + 0.3, "ding-2.wav", -5)
