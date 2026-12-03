"""usage: python3.13 fetch2.py <fileId> <a> <b> <out.mp4> <workdir>  -- like fetch.py, but keeps finished pieces and retries each piece with back-off"""
import subprocess, sys, os, time
B = 'https://kg-content-studio-production.up.railway.app/api/story/clip'
fid, a, b, out, wd = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4], sys.argv[5]
PIECE = float(sys.argv[6]) if len(sys.argv) > 6 else 10
os.makedirs(wd, exist_ok=True); parts = []; t = a
while t < b - 0.2:
    d = min(PIECE, b - t); raw = f'{wd}/r_{int(t*10)}.mp4'; mez = f'{wd}/m_{int(t*10)}.mp4'
    if not os.path.exists(mez):
        for at in range(10):
            r = subprocess.run(['curl', '-sS', '-m', '900', '-o', raw, '-w', '%{http_code}', f'{B}?fileId={fid}&t={t:.2f}&d={d:.2f}&audio=1'], capture_output=True, text=True)
            if r.stdout == '200' and os.path.getsize(raw) > 100000:
                got = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', raw], capture_output=True, text=True).stdout or 0)
                subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-ss', f'{max(0, got - d):.3f}', '-i', raw, '-t', f'{d:.3f}', '-vf', 'scale=2560:1440:flags=lanczos',
                                '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', mez + '.tmp.mp4'], stderr=subprocess.DEVNULL)
                md = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', mez + '.tmp.mp4'], capture_output=True, text=True).stdout or 0)
                if md >= d - 0.25: os.replace(mez + '.tmp.mp4', mez); break
                print('short piece', t, round(got, 2), round(md, 2), flush=True)
            print('retry', t, at, flush=True); time.sleep(20 + 15 * at)
        else: raise SystemExit(f'piece {t} failed')
        os.remove(raw)
    print('ok', t, flush=True); parts.append(mez); t += d
open(f'{wd}/l.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p in parts))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{wd}/l.txt', '-c', 'copy', out], check=True)
print('wrote', out)
