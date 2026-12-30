"""Both players through a point. usage: python3.13 trk2.py <src> <a> <b> <seed_t> <seed_x> <seed_y> <out_dir>
Near = biggest low box. Far = nearest-neighbour chain from a seed identified by eye. Writes <out_dir>/track.json rows [t,hx,hy,hw,hh,fx,fy]."""
import cv2, json, sys, numpy as np
import os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from det import people
src, a, b, st, sx, sy, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), float(sys.argv[5]), float(sys.argv[6]), sys.argv[7]
cap = cv2.VideoCapture(src); cap.set(cv2.CAP_PROP_POS_FRAMES, int(a * 30)); i = int(a * 30); R = []
while i <= int(b * 30):
    ok, f = cap.read()
    if not ok: break
    if i % 3 == 0: R.append([round(i / 30, 3), [[float(v) for v in p] for p in people(f, w=1280)]])
    i += 1
json.dump(R, open(f'{out}/raw.json', 'w'))
near, cand = {}, {}
for t, P in R:
    n = [p for p in P if p[2] + p[4] / 2 > 0.5 and p[4] > 0.12]
    if n: near[t] = max(n, key=lambda p: p[4])[1:5]
    cand[t] = [p for p in P if p[4] < 0.11 and p[2] < 0.42]
ts = [t for t, _ in R]; far = {}
def nn(t, prev, gate):
    if not cand[t]: return None
    d = lambda p: ((p[1] - prev[0]) ** 2 + ((p[2] - prev[1]) * 2) ** 2) ** 0.5
    p = min(cand[t], key=d); return (p[1], p[2]) if d(p) < gate else None
i0 = min(range(len(ts)), key=lambda i: abs(ts[i] - st))
for rng in (range(i0, -1, -1), range(i0 + 1, len(ts))):
    prev = far.get(ts[i0], (sx, sy)); miss = 0
    for i in rng:
        q = nn(ts[i], prev, 0.05 + 0.02 * miss)
        if q: far[ts[i]] = q; prev = q; miss = 0
        else: miss += 1
T = np.round(np.arange(a, b + 0.01, 0.1), 3)
ser = lambda d, k: np.interp(T, sorted(d), [d[x][k] for x in sorted(d)])
med = lambda x, n=5: np.median(np.lib.stride_tricks.sliding_window_view(np.pad(x, n // 2, mode='edge'), n), axis=1)
rows = np.stack([T, ser(near, 0), ser(near, 1), ser(near, 2), ser(near, 3), med(ser(far, 0)), med(ser(far, 1))], 1)
json.dump(rows.round(4).tolist(), open(f'{out}/track.json', 'w')); print(len(rows), 'near', len(near), 'far', len(far))
