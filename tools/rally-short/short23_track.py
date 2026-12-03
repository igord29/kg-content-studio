"""Short 23 tracking: both players through the rally (win2/p29.mp4, 33-63 s), 10 fps.
Near player = the biggest low box. Far player = nearest-neighbour chain seeded from a frame where she was identified by eye
(red top at 59.33 s, x 0.761, y 0.235): other courts are in frame, so "any small person" is not good enough.
Writes m24/track.json rows [t, near x, y, w, h, far x, far y] (normalised). usage: python3.13 short23_track.py (from scratchpad/hl)"""
import cv2, json, sys, numpy as np
sys.path.insert(0, '.'); from det import people
cap = cv2.VideoCapture('win2/p29.mp4'); a, b = 33.0, 63.0; cap.set(cv2.CAP_PROP_POS_FRAMES, int(a * 30)); i = int(a * 30); R = []
while i <= int(b * 30):                                   # read in order: seeking this file frame by frame is very slow
    ok, f = cap.read()
    if not ok: break
    if i % 3 == 0: R.append([round(i / 30, 3), [[float(v) for v in p] for p in people(f, w=1280)]])
    i += 1
near, cand = {}, {}
for t, P in R:
    n = [p for p in P if p[2] + p[4] / 2 > 0.55 and p[4] > 0.13]
    if n: near[t] = max(n, key=lambda p: p[4])[1:5]
    cand[t] = [p for p in P if p[4] < 0.11 and p[2] < 0.42]
ts = [t for t, _ in R]; far = {}
def nn(t, prev, gate):
    if not cand[t]: return None
    d = lambda p: ((p[1] - prev[0]) ** 2 + ((p[2] - prev[1]) * 2) ** 2) ** 0.5
    p = min(cand[t], key=d); return (p[1], p[2]) if d(p) < gate else None
i0 = min(range(len(ts)), key=lambda i: abs(ts[i] - 59.333))
for rng in (range(i0, -1, -1), range(i0 + 1, len(ts))):
    prev = far.get(ts[i0], (0.761, 0.235)); miss = 0
    for i in rng:
        q = nn(ts[i], prev, 0.05 + 0.02 * miss)
        if q: far[ts[i]] = q; prev = q; miss = 0
        else: miss += 1
T = np.round(np.arange(a, b + 0.01, 0.1), 3)
ser = lambda d, k: np.interp(T, sorted(d), [d[x][k] for x in sorted(d)])
med = lambda x, n=5: np.median(np.lib.stride_tricks.sliding_window_view(np.pad(x, n // 2, mode='edge'), n), axis=1)
rows = np.stack([T, ser(near, 0), ser(near, 1), ser(near, 2), ser(near, 3), med(ser(far, 0)), med(ser(far, 1))], 1)
json.dump(rows.round(4).tolist(), open('m24/track.json', 'w')); print(len(rows), 'near', len(near), 'far', len(far))
