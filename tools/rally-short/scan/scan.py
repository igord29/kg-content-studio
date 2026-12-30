"""Scan a window of a Drive match recording: fetch 20 s 4K cuts in parallel, keep 16 kHz mono audio + a 1280px 4 fps preview, delete the cut.
usage: python3.13 scan.py OUT_DIR TAG FILEID T0 T1 [workers]
Drive limits how much of one file can be downloaded per day ("download quota exceeded"): keep a file to about 10 minutes a day."""
import subprocess, sys, os, time
from concurrent.futures import ThreadPoolExecutor
B = 'https://kg-content-studio-production.up.railway.app/api/story/clip'
out, tag, fid, t0, t1 = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]), int(sys.argv[5]); nw = int(sys.argv[6]) if len(sys.argv) > 6 else 4
D = os.path.join(out, tag); os.makedirs(D, exist_ok=True)
def one(t):
    pa, pv, pd = f'{D}/a{t:05d}.wav', f'{D}/v{t:05d}.mp4', f'{D}/d{t:05d}.txt'
    if os.path.exists(pd): return t, 'cached'
    tmp = f'{D}/raw{t:05d}.mp4'
    for k in range(3):
        r = subprocess.run(['curl', '-sS', '-m', '600', '-o', tmp, '-w', '%{http_code}', f'{B}?fileId={fid}&t={t}&d=20&audio=1'], capture_output=True, text=True)
        p = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', tmp], capture_output=True, text=True)
        try: got = float(p.stdout)
        except ValueError: got = 0
        if r.stdout.strip() == '200' and got >= 19.5: break
        time.sleep(15 * (k + 1))
    else:
        if os.path.exists(tmp): os.remove(tmp)
        return t, f'FAIL (got {got:.1f}s: Drive quota?)'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', tmp, '-map', '0:a:0', '-ac', '1', '-ar', '16000', pa,
                    '-map', '0:v:0', '-vf', 'fps=4,scale=1280:-2:flags=fast_bilinear', '-c:v', 'libx264', '-preset', 'ultrafast', '-crf', '28', pv])
    open(pd, 'w').write(str(got)); os.remove(tmp)
    return t, f'{got:.2f}'
fails = 0
with ThreadPoolExecutor(nw) as ex:
    for t, s in ex.map(one, range(t0, t1, 20)):
        print(tag, t, s, flush=True); fails += s.startswith('FAIL')
print('DONE', tag, 'fails', fails, flush=True)
