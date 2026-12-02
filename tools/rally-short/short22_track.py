import cv2, json, sys, numpy as np
sys.path.insert(0, '.'); from det import people
O = 55.0; cap = cv2.VideoCapture('reels/S21a_w.mp4'); R = []
for t in np.arange(132.8 - O, 143.6 - O, 0.1):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    if not ok: continue
    P = [p for p in people(f, w=960) if p[2] > 0.35 and p[4] > 0.12]
    p = max(P, key=lambda p: p[4]) if P else None
    R.append([round(t, 2), p[1] if p else None, p[2] if p else None, p[4] if p else None])
json.dump(R, open('m22/track.json', 'w')); print(len(R), sum(r[1] is not None for r in R))
