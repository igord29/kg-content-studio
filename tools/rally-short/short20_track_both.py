import cv2, json, sys, numpy as np
sys.path.insert(0, '.'); from det import people
O = 130.0; cap = cv2.VideoCapture('m20/src20.mp4'); R = []
for t in np.arange(153.5 - O, 191.2 - O, 0.1):
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
    if not ok: continue
    P = people(f, w=960)
    near = [p for p in P if p[2] > 0.35 and p[4] > 0.12]
    far = [p for p in P if 0.05 < p[2] < 0.35 and 0.03 < p[4] < 0.14]
    n = max(near, key=lambda p: p[4]) if near else None
    fr = max(far, key=lambda p: p[0]) if far else None          # most confident far person
    R.append([round(t, 2), n[1] if n else None, n[2] if n else None, fr[1] if fr else None, fr[2] if fr else None])
json.dump(R, open('m20/track2.json', 'w'))
nn = sum(r[1] is not None for r in R); nf = sum(r[3] is not None for r in R); print(len(R), 'near', nn, 'far', nf)
for r in R[::25]: print(r)
