"""Contact sheet from a scanned window's previews. usage: python3.13 sheet.py DIR/TAG a b out.jpg [step=1.0]   env COLS (6), TW (400)"""
import sys, os, glob, cv2, numpy as np
D, a, b, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; step = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
cols, TW = int(os.environ.get('COLS', 6)), int(os.environ.get('TW', 400)); F = {}
for f in sorted(glob.glob(f'{D}/v?????.mp4')):
    t0 = int(os.path.basename(f)[1:6]); dp = f'{D}/d{t0:05d}.txt'
    if not os.path.exists(dp): continue
    base = t0 - (float(open(dp).read()) - 20)
    if base > b + 1 or t0 + 20 < a - 1: continue
    cap = cv2.VideoCapture(f); i = 0
    while True:
        ok, im = cap.read()
        if not ok: break
        t = base + i / 4.0; i += 1
        if a <= t <= b and round(t, 2) not in F: F[round(t, 2)] = im
ks = []
for k in sorted(F):
    if not ks or k - ks[-1] >= step - 0.05: ks.append(k)
H = int(TW * 9 / 16); sh = np.zeros((H * ((len(ks) + cols - 1) // cols), TW * cols, 3), np.uint8)
for i, k in enumerate(ks):
    im = cv2.resize(F[k], (TW, H)); cv2.rectangle(im, (0, 0), (110, 30), (0, 0, 0), -1); cv2.putText(im, f'{k:.1f}', (4, 23), 0, 0.75, (0, 255, 255), 2)
    sh[(i // cols) * H:(i // cols + 1) * H, (i % cols) * TW:(i % cols + 1) * TW] = im
cv2.imwrite(out, sh, [cv2.IMWRITE_JPEG_QUALITY, 80]); print(len(ks), 'frames')
