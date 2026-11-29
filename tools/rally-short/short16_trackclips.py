import cv2, json, sys, numpy as np
sys.path.insert(0, '.'); from det import people
W = [(71.0, 75.2), (83.5, 86.8), (87.0, 90.3), (106.5, 113.6), (142.3, 149.5), (161.6, 165.9), (174.3, 179.0)]
cap = cv2.VideoCapture('reels/S14e.mp4'); R = []
for a, b in W:
    for t in np.arange(a, b, 0.1):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        if not ok: continue
        P = [p for p in people(f, w=768) if p[2] > 0.3 and p[4] > 0.12]
        if P: p = max(P, key=lambda p: p[4]); R.append([round(t, 2), p[1], p[2], p[4]])
json.dump(R, open('m16/track.json', 'w')); print(len(R))
