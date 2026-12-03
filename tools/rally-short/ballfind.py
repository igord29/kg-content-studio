"""Refine hand-read ball positions. usage (import): refine(src, seeds) -> {frame: (x, y)} for every frame between the first and last seed."""
import cv2, numpy as np
def refine(src, seeds, win=70, thr=28, verbose=True):
    cap = cv2.VideoCapture(src); ks = sorted(seeds); cap.set(cv2.CAP_PROP_POS_FRAMES, ks[0]); out = {}
    for i in range(ks[0], ks[-1] + 1):
        ok, f = cap.read()
        px = float(np.interp(i, ks, [seeds[k][0] for k in ks])); py = float(np.interp(i, ks, [seeds[k][1] for k in ks]))
        x0, y0 = int(max(0, px - win)), int(max(0, py - win)); roi = f[y0:int(py + win), x0:int(px + win)].astype(np.int16)
        sc = np.minimum(roi[..., 1], roi[..., 2]) - roi[..., 0]; m = sc > max(thr, 0.6 * sc.max()); found = False
        if sc.max() > thr and m.sum() >= 3:
            n, lab, st, cen = cv2.connectedComponentsWithStats(m.astype(np.uint8))
            if n > 1:
                j = 1 + int(np.argmin([(cen[k][0] + x0 - px) ** 2 + (cen[k][1] + y0 - py) ** 2 - 4 * st[k][4] for k in range(1, n)]))
                out[i] = (round(float(cen[j][0] + x0), 1), round(float(cen[j][1] + y0), 1)); found = True
        if not found: out[i] = (round(px, 1), round(py, 1))
        if verbose: print(i, out[i], 'found' if found else 'interp', (round(px), round(py)))
    return out
