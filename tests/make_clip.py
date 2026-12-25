"""make_clip.py <photo> <voice.wav> <out.mp4> <width> <height>: a still portrait that drifts, with a voice: a stand-in for
someone talking to camera."""
import subprocess, sys
import cv2, numpy as np

photo, voice, out, W, H = *sys.argv[1:4], int(sys.argv[4]), int(sys.argv[5])
d = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", voice], capture_output=True, text=True).stdout); n = int(d * 30000 / 1001)
im = cv2.imread(photo); s = int(min(W, H * .72)); im = cv2.resize(im, (s, s), interpolation=cv2.INTER_CUBIC)
bg = np.full((H, W, 3), (70, 76, 82), np.uint8); a = np.clip(np.minimum(np.arange(s), np.arange(s)[::-1]) / (s * .08), 0, 1); m = (np.minimum.outer(np.minimum(1, np.arange(s) / (s * .06)), a))[..., None]
p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", "30000/1001", "-i", "-", "-i", voice, "-vf", "scale=out_color_matrix=bt709", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                      "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-ac", "2", "-ar", "48000", "-c:a", "aac", "-shortest", out], stdin=subprocess.PIPE)
for i in range(n):
    f = bg.copy(); x = (W - s) // 2 + int(W * .008 * np.sin(i / 20)) if W > s else 0; f[H - s:, x:x + s] = (im * m + f[H - s:, x:x + s] * (1 - m)).astype(np.uint8); p.stdin.write(f.tobytes())
p.stdin.close(); sys.exit(p.wait())
