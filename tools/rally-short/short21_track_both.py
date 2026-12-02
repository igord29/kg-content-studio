import cv2, json, sys, numpy as np
sys.path.insert(0, '.'); from det import people
O = 55.0; cap = cv2.VideoCapture('reels/S21a_w.mp4'); R = []
for t in np.arange(75.0 - O, 95.8 - O, 0.1):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    if not ok: continue
    P = people(f, w=960)
    near = [p for p in P if p[2] > 0.35 and p[4] > 0.12]
    far = [p for p in P if 0.03 < p[2] < 0.35 and 0.02 < p[4] < 0.14]
    n = max(near, key=lambda p: p[4]) if near else None
    fr = max(far, key=lambda p: p[0]) if far else None
    R.append([round(t, 2), n[1] if n else None, n[2] if n else None, fr[1] if fr else None, fr[2] if fr else None])
json.dump(R, open('m21/track2.json', 'w')); print(len(R), 'near', sum(r[1] is not None for r in R), 'far', sum(r[3] is not None for r in R))
