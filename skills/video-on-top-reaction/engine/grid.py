"""grid.py out.jpg cellw cols files..."""
import sys, cv2, numpy as np
o, w, c = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [cv2.imread(f) for f in sys.argv[4:]]
I = [cv2.resize(i, (w, round(i.shape[0] * w / i.shape[1])), interpolation=cv2.INTER_AREA) for i in I]; h = max(i.shape[0] for i in I)
g = np.full(((h + 10) * -(-len(I) // c), (w + 10) * c, 3), 40, np.uint8)
for k, i in enumerate(I): y, x = k // c * (h + 10), k % c * (w + 10); g[y:y + i.shape[0], x:x + w] = i
cv2.imwrite(o, g, [1, 92])
