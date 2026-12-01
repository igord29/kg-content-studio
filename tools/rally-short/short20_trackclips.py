import cv2, json, sys, numpy as np
sys.path.insert(0, '.'); from det import people
O = 130.0
W = [(156.8, 159.4), (160.1, 161.9), (168.3, 170.1), (174.9, 176.7), (178.2, 180.0), (184.3, 190.7)]
cap = cv2.VideoCapture('m20/src20.mp4'); R = []
for a, b in W:
    for t in np.arange(a - O, b - O, 0.1):
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, f = cap.read()
        if not ok: continue
        P = [p for p in people(f, w=768) if p[2] > 0.3 and p[4] > 0.12]
        if P: p = max(P, key=lambda p: p[4]); R.append([round(t, 2), p[1], p[2], p[4]])
json.dump(R, open('m20/track.json', 'w')); print('track pts', len(R))
