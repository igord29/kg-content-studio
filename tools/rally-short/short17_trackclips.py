import cv2, json, sys, numpy as np
sys.path.insert(0, '.'); from det import people
W = [(218.9, 221.6), (234.9, 244.2), (251.6, 259.9), (262.6, 265.2), (276.4, 278.1), (280.9, 286.8), (287.2, 294.6)]
cap = cv2.VideoCapture('reels/S21b.mp4'); R = []
for a, b in W:
    for t in np.arange(a, b, 0.1):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        if not ok: continue
        P = [p for p in people(f, w=768) if p[2] > 0.3 and p[4] > 0.12]
        if P: p = max(P, key=lambda p: p[4]); R.append([round(t, 2), p[1], p[2], p[4]])
json.dump(R, open('m17/track.json', 'w')); print(len(R))
