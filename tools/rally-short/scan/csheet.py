"""Contact sheet from a local clip. usage: python3.13 csheet.py clip.mp4 base a b step out.jpg [W]  (absolute times; base = file time of the clip's frame 0)  env COLS"""
import sys, os, cv2, numpy as np
f, base, a, b, step, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]; W = int(sys.argv[7]) if len(sys.argv) > 7 else 480
cap = cv2.VideoCapture(f); fps = cap.get(5); want = list(np.arange(a, b + 1e-6, step)); got = []; i = max(0, int((a - base) * fps) - 1); cap.set(1, i)
while want:
    ok, im = cap.read()
    if not ok: break
    t = base + i / fps; i += 1
    if t + 0.5 / fps >= want[0]:
        im = cv2.resize(im, (W, W * im.shape[0] // im.shape[1])); cv2.rectangle(im, (0, 0), (120, 32), (0, 0, 0), -1)
        cv2.putText(im, f'{want[0]:.2f}', (4, 24), 0, 0.8, (0, 255, 255), 2); got.append(im); want.pop(0)
cols = int(os.environ.get('COLS', 6)); H = got[0].shape[0]; sh = np.zeros((H * ((len(got) + cols - 1) // cols), W * cols, 3), np.uint8)
for k, im in enumerate(got): sh[(k // cols) * H:(k // cols + 1) * H, (k % cols) * W:(k % cols + 1) * W] = im
cv2.imwrite(out, sh, [cv2.IMWRITE_JPEG_QUALITY, 82]); print(len(got))
