"""Near and far player close-ups side by side every step s, to read who hits when. usage: python3.13 duo.py clip.mp4 base a b step out.jpg"""
import sys, os, cv2, numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from det import people
src, base, a, b, step, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
cap = cv2.VideoCapture(src); fps = cap.get(5); i = int((a - base) * fps); cap.set(1, i); nxt = a; tiles = []
while nxt <= b:
    ok, f = cap.read()
    if not ok: break
    t = base + i / fps; i += 1
    if t + 0.5 / fps < nxt: continue
    nxt += step; H, W = f.shape[:2]; P = people(f, w=1280)
    near = max([p for p in P if p[2] > 0.45], key=lambda p: p[4], default=None)
    far = max([p for p in P if p[2] < 0.42 and p[4] < 0.12], key=lambda p: p[0], default=None)
    def crop(p, r):
        if p is None: return np.zeros((300, 300, 3), np.uint8)
        cx, cy = int(p[1] * W), int(p[2] * H); return cv2.resize(f[max(0, cy - r):cy + r, max(0, cx - r):cx + r], (300, 300))
    tile = np.hstack([crop(near, 330), crop(far, 130)]); cv2.putText(tile, f'{t:.2f}', (5, 30), 0, 1, (0, 255, 255), 2); tiles.append(tile)
cols = 3; sh = np.zeros((((len(tiles) + cols - 1) // cols) * 300, cols * 600, 3), np.uint8)
for k, tl in enumerate(tiles): sh[(k // cols) * 300:(k // cols + 1) * 300, (k % cols) * 600:(k % cols + 1) * 600] = tl
cv2.imwrite(out, sh, [cv2.IMWRITE_JPEG_QUALITY, 80]); print(len(tiles))
