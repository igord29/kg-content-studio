"""Long-form 16:9 compilation: cold open -> Dec 19 promo (inside the first minute) -> 11 Short chapters -> Dec 19 outro."""
import subprocess, json, os
SH = '/home/user/kg-content-studio/demo-output/unitedsets/shorts-thanksgiving'
AD = '/home/user/kg-content-studio/demo-output/unitedsets/ads-dec19/UnitedSets-U14-30s-dec19-16x9.mp4'
SFX = '../us/sfx'
os.makedirs('seg', exist_ok=True)
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', '30', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-ac', '2']
def run(a): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y'] + a, check=True)
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', p], capture_output=True, text=True).stdout)
PILLAR = ("[0:v]scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,boxblur=28:2,eq=brightness=-0.28:saturation=0.8[bg];"
          "[0:v]scale=608:1080[fg];[bg][fg]overlay=656:0[v0]")
def pillar(src, out, ss=None, t=None, left=None, right=True, fade=False):
    ins = (['-ss', str(ss)] if ss is not None else []) + (['-t', str(t)] if t else []) + ['-i', src]
    fc = PILLAR; last = 'v0'; k = 1
    if left: ins += ['-i', left]; fc += f";[{last}][{k}:v]overlay=0:0[v{k}]"; last = f'v{k}'; k += 1
    if right: ins += ['-i', 'panel_right.png']; fc += f";[{last}][{k}:v]overlay=1264:0[v{k}]"; last = f'v{k}'; k += 1
    d = t or dur(src)
    vf = f";[{last}]fade=t=in:st=0:d=0.25" + (f",fade=t=out:st={d - 0.3:.2f}:d=0.3" if fade else '') + "[vo]"
    af = f"[0:a]aresample=48000,afade=t=in:st=0:d=0.15" + (f",afade=t=out:st={d - 0.3:.2f}:d=0.3" if fade else '') + "[ao]"
    run(ins + ['-filter_complex', fc + vf + ';' + af, '-map', '[vo]', '-map', '[ao]'] + ENC + [out])
def card(png, out, d, sfx=None, g=0.5):
    ins = ['-loop', '1', '-t', str(d), '-i', png]
    if sfx: ins += ['-i', sfx]; a = f"[1:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},apad,atrim=0:{d}[ao]"
    else: ins += ['-f', 'lavfi', '-t', str(d), '-i', 'anullsrc=r=48000:cl=stereo']; a = "[1:a]anull[ao]"
    v = f"[0:v]scale=2112:1188,zoompan=z='1+0.04*on/{int(d * 30)}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1920x1080:fps=30,fade=t=in:st=0:d=0.2,fade=t=out:st={d - 0.2:.2f}:d=0.2[vo]"
    run(ins + ['-filter_complex', v + ';' + a, '-map', '[vo]', '-map', '[ao]'] + ENC + [out])
segs = []
# 1. cold open: three big moments
for i, (f, ss, t) in enumerate([('UnitedSets-Short-12-the-trap.mp4', 28.3, 2.6), ('UnitedSets-Short-13-pattern-then-switch.mp4', 27.3, 2.6), ('UnitedSets-Short-14-the-final.mp4', 17.0, 2.6)]):
    o = f'seg/cold{i}.mp4'; pillar(f'{SH}/{f}', o, ss, t, right=False, fade=True); segs.append(o)
card('card_title.png', 'seg/title.mp4', 3.0, f'{SFX}/whoosh.wav', 0.6); segs.append('seg/title.mp4')
# 2. Dec 19 promo (inside the first minute)
card('card_before.png', 'seg/before.mp4', 2.5, f'{SFX}/pop.wav', 0.6); segs.append('seg/before.mp4')
run(['-i', AD, '-vf', 'fps=30,format=yuv420p', '-af', 'aresample=48000'] + ENC + ['seg/ad.mp4']); segs.append('seg/ad.mp4')
card('card_dec19.png', 'seg/dec19.mp4', 4.5, f'{SFX}/pop.wav', 0.6); segs.append('seg/dec19.mp4')
# 3. chapters
CH = json.load(open('chapters.json')); marks = []
for n, c in enumerate(CH):
    o = f'seg/ch{n:02d}.mp4'; pillar(f"{SH}/{c['f']}", o, left=f'panel_{n:02d}.png', fade=True); segs.append(o)
# 4. outro
card('card_outro.png', 'seg/outro.mp4', 6.0, f'{SFX}/whoosh.wav', 0.5); segs.append('seg/outro.mp4')
t = 0; ts = []
for s in segs: ts.append((s, round(t, 2))); t += dur(s)
open('list.txt', 'w').write(''.join(f"file '{s}'\n" for s in segs))
run(['-f', 'concat', '-safe', '0', '-i', 'list.txt', '-c', 'copy', 'raw.mp4'])
m = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', 'raw.mp4', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
OUT = 'UnitedSets-Thanksgiving-Best-Points-Long.mp4'
run(['-i', 'raw.mp4', '-c:v', 'copy', '-af', f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', OUT])
json.dump(ts, open('timeline.json', 'w'), indent=1); print('wrote', OUT, round(t, 1)); [print(s, x) for s, x in ts]
