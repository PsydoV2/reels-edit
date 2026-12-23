"""The backdrop: a dark two-tone gradient on faintly fibrous paper, baked once as a still picture.

The default (blue): left edge #001747, middle #011f4d, right third #022250 and flat from there; no change
top to bottom; the same pixels on every frame (it never moves); paper fibre about +-1 level in 255. It is lit from the
right, like a wall. It melts into the real room from the top of the head to the desk (kit.py `fade`), never with a hard line.

make(path, palette="navy" or left=..., right=..., knee=.78, fibre=1.0, angle=0)
  left/right  the two ends. Keep both dark (max channel 70-90) and one hue apart by lightness only.
  knee        where the light end is reached, 0..1 across the picture
  fibre       paper texture strength, 0 = clean
  angle       degrees; 0 = left to right (the look), up to +-20 to vary it
"""
import numpy as np, cv2

# name: (left, right, card paper behind the opener, ink of the marker, selection line)
PALETTES = {
    "navy":   ("#001747", "#022350", "#7d2616", "#1a12c4", "#2f7fe6"),     # the default blue; suits a red, rust or wood room
    "petrol": ("#00262e", "#03363d", "#8c3a16", "#0b2ea8", "#35a7b8"),
    "forest": ("#04261c", "#0a3626", "#7a2320", "#123a9c", "#4bb08a"),
    "plum":   ("#230a35", "#321046", "#9a4a12", "#1a12c4", "#a06be0"),
    "rust":   ("#3d1208", "#54200f", "#0b2a57", "#d9a514", "#e8793a"),     # for a cool or grey room
}
rgb = lambda h: np.array([int(h.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)], np.float32)


def fibre(h, w, seed=7):
    r = np.random.default_rng(seed); n = lambda s: cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), s)
    t = n(1.1) * 2.2 + cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), sigmaX=5, sigmaY=1.2) * 3 + n(9) * 6
    return t / t.std()


def make(path, palette="navy", left=None, right=None, knee=.78, fibre_amount=1.0, angle=0, size=(1400, 2300)):
    a, b = PALETTES[palette][:2]; L, R = rgb(left or a), rgb(right or b); w, h = size
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); th = np.deg2rad(angle)
    u = ((x / w - .5) * np.cos(th) + (y / h - .5) * np.sin(th) + .5) / knee; u = np.clip(u, 0, 1); u = u * u * (3 - 2 * u) * .4 + u * .6
    im = L + (R - L) * u[..., None] + fibre(h, w)[..., None] * fibre_amount * np.array([.75, .95, 1.1], np.float32)
    im += np.random.default_rng(3).random((h, w, 1)) - .5                    # dither: dark blues band without it
    cv2.imwrite(path, np.clip(im + .5, 0, 255).astype(np.uint8)[:, :, ::-1])


def paper(path, color="#7d2616", size=(1500, 2400), seed=11):
    """The opener card: coloured poster paper, folded, the creases worn white."""
    w, h = size; r = np.random.default_rng(seed); f = fibre(h, w, seed); y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    im = rgb(color)[None, None] * (1 + .045 * f[..., None]) * (1.06 - .22 * np.hypot(x / w - .45, (y / h - .45) * .9)[..., None])
    wear = cv2.GaussianBlur(r.standard_normal((h, w)).astype(np.float32), (0, 0), 2.2); wear /= wear.std()
    slow = cv2.GaussianBlur(r.standard_normal((h // 20, w // 20)).astype(np.float32), (0, 0), 2.5); slow = cv2.resize(slow / slow.std(), (w, h), interpolation=cv2.INTER_CUBIC)
    m = np.zeros((h, w), np.float32)
    for v, pos in (("v", .56 * w), ("h", .33 * h), ("h", .80 * h)):
        d = np.abs((x if v == "v" else y) - pos + slow * 1.2); m = np.maximum(m, np.clip(1.3 - d / (1.4 + 2.6 * np.clip(slow, 0, 3)), 0, 1) * np.clip(.35 + slow * .5 + wear * .55, 0, 1))
        im *= 1 - .10 * np.exp(-(d / 26) ** 2)[..., None]
    spots = (r.random((h, w)) > .99997).astype(np.float32); m = np.maximum(m, np.clip(cv2.GaussianBlur(spots, (0, 0), 1.8) * 18, 0, .8))
    im = im * (1 - m[..., None] * .85) + np.array([214, 205, 196], np.float32) * m[..., None] * .85
    cv2.imwrite(path, np.clip(im, 0, 255).astype(np.uint8)[:, :, ::-1], [cv2.IMWRITE_JPEG_QUALITY, 93])
    t = np.clip(238 + 7 * fibre(700, 1100, 5), 0, 255); cv2.imwrite(path.rsplit("/", 1)[0] + "/cream.jpg", np.dstack([t * .93, t * .965, t]).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 93])
