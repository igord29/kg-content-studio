"""Rally candidates from a scanned window (sound only: chains of racket-like hits 0.7-2.6 s apart). usage: python3.13 rally.py DIR/TAG [min_hits]
The next courts make the same sounds, so every candidate must be checked by eye (sheet.py, then the 4K clip)."""
import sys, os, glob, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')); from hits import hits
D = sys.argv[1]; mn = int(sys.argv[2]) if len(sys.argv) > 2 else 6; res = []
for f in sorted(glob.glob(f'{D}/a?????.wav')):
    t0 = int(os.path.basename(f)[1:6]); dp = f'{D}/d{t0:05d}.txt'
    if not os.path.exists(dp): continue
    lead = float(open(dp).read()) - 20
    res += [(round(t0 - lead + t, 2), round(v, 1)) for t, v in hits(f, 3.0) if t >= lead - 0.05]
res.sort(); C = []; cur = [res[0]] if res else []
for h in res[1:]:
    g = h[0] - cur[-1][0]
    if 0.7 <= g <= 2.6: cur.append(h)
    elif g < 0.7: continue
    else: C.append(cur); cur = [h]
if cur: C.append(cur)
C = [c for c in C if len(c) >= mn]; json.dump(C, open(f'{D}_cands.json', 'w'))
for c in C: print(f'{c[0][0]:7.1f}-{c[-1][0]:7.1f}  {len(c):2d} hits  {c[-1][0]-c[0][0]:5.1f}s')
