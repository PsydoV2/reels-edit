// STARTER timing. docs/KIT.md lists every helper.
const K = Kit(), { tl, $, $$, at, set, on, drive, rng, E, step, rise, decode, word, draw, pop } = K;

// how the footage is framed in scene A: [zoom, slide x, slide y], and the point the zoom holds still (the face)
K.shot("A", (t) => [1.06 + 0.012 * t, 0, 0], "__FACE__");

__ANIM__
K.done();
