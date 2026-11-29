"""Short 16 "Serve, swing, dive": orange cap (S14e raw recording, new player) highlights, cut to a 120 BPM grid.
The on-screen copy and voices are about the gameplay only; the beat grid just makes the music land (client: focus on gameplay, not the music).
Every cut lands on a beat (0.5 s grid); every racket contact lands exactly on a beat (clip in-points chosen so contact = whole beats in).
Syncopation: zoom punch starts on the 'and' (contact - 0.25 s) and peaks on the beat; word pops on the 'and'; box border pulses every beat.
Two masters: WITH the original 120 BPM track (generated 128 BPM, time-stretched x0.9375; uses 72.1-107.1 s, where the kick stays on the beat) and WITHOUT music (court + voices).
Contacts (S14e s) checked frame by frame + racket sound: serve 73.07, 85.15, 88.63, dive 108.61, 111.95, 143.44, 147.86, 176.41.
The 161.8-165.8 'curtain' clip was cut: the player was retrieving a ball that went long, not playing (client caught it).
usage: python3.13 m16/build16.py   (from scratchpad/hl)"""
import cv2, json, math, os, re, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
FPS, OW, OH = 30, 1080, 1920
FONTS = '/home/user/kg-content-studio/assets/story/fonts'; US = '/tmp/claude-0/-home-user-kg-content-studio/a80d6f28-a584-5a33-8c8f-b33e0110540d/scratchpad/us'
SRC = 'reels/S14e.mp4'; WD = 'm16/build'; os.makedirs(WD, exist_ok=True); os.makedirs('m16/out', exist_ok=True)
SFX = f'{US}/sfx'; RX = 'm16/sfx'
cap = cv2.VideoCapture(SRC); SW, SH = int(cap.get(3)), int(cap.get(4)); NF = int(cap.get(7))
# ---- timeline (all lengths are whole beats) ---------------------------------------------------------
SEG = [(71.07, 75.07, 1.0, 'A'), (83.65, 86.65, 1.0, 'B'), (87.13, 90.13, 1.0, 'C'),
       (106.61, 108.61, 1.0, 'D'), (108.61, 109.61, 0.5, 'Dslow'), (109.61, 110.11, 1.0, 'D'),
       (110.95, 113.45, 1.0, 'E'), (142.44, 145.44, 1.0, 'F'), (146.36, 149.36, 1.0, 'G'),
       (174.41, 177.41, 1.0, 'I'), (177.41, 178.66, 0.25, 'END')]
L = []; t = 0
for a, b, r, k in SEG:
    d = (b - a) / r; L.append(dict(s0=a, rate=r, t0=t, dur=d, k=k)); t += d
TOTAL = t; T_END = L[-1]['t0']
for s in L: assert abs(s['t0'] * 2 - round(s['t0'] * 2)) < 1e-6, ('cut off-beat', s)
CONTACT_SRC = [73.07, 85.15, 88.63, 108.61, 111.95, 143.44, 147.86, 176.41]   # 163.77 'curtain' removed: ball retrieval, not play (client)
def v_of(src):
    for s in L:
        if s['s0'] - 1e-6 <= src <= s['s0'] + s['dur'] * s['rate'] + 1e-6: return s['t0'] + (src - s['s0']) / s['rate']
CONTACTS = [v_of(c) for c in CONTACT_SRC]
for c in CONTACTS: assert abs(c * 2 - round(c * 2)) < 1e-6, ('contact off-beat', c)
POPS = {CONTACTS[0]: 'SERVE', CONTACTS[3]: 'DIVE!'}
def seg_at(t): return next((s for s in L if s['t0'] <= t < s['t0'] + s['dur']), L[-1])
# ---- player track (largest person) -> smoothed box centre -------------------------------------------
TR = np.array(json.load(open('m16/track.json')))
def px(st):
    m = np.abs(TR[:, 0] - st) < 0.6
    if not m.any(): return 0.5, 0.6
    w = np.exp(-((TR[m, 0] - st) / 0.35) ** 2); return float((TR[m, 1] * w).sum() / w.sum()), float((TR[m, 2] * w).sum() / w.sum())
_c = {}
def frame(i):
    i = max(0, min(NF - 1, int(i)))
    if i not in _c:
        if len(_c) > 120: _c.clear()
        cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read(); _c[i] = f
    return _c[i]
def at(st):
    x = st * FPS; i = int(x); w = x - i
    return frame(i) if w < 0.15 else frame(i + 1) if w > 0.85 else cv2.addWeighted(frame(i), 1 - w, frame(i + 1), w, 0)
def soften(img):
    top = img[:150]; b = cv2.GaussianBlur(cv2.resize(top, (SW // 8, 19)), (0, 0), 3); b = (cv2.resize(b, (SW, 150)) * 0.8).astype(np.uint8)
    o = img.copy(); o[:150] = b; return o
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def punch(t):
    z = 1.0
    for c in CONTACTS:
        d = t - c
        if -0.25 <= d < 0: z = max(z, 1 + 0.09 * ease((d + 0.25) / 0.25))        # rises on the 'and'
        elif 0 <= d < 0.45: z = max(z, 1 + 0.09 * (1 - ease(d / 0.45)))          # lands on the beat, settles
    return z
WY, WS = 200, 1080
LIME = (60, 240, 212)
def render(t):
    S = seg_at(t); u = t - S['t0']; st = S['s0'] + u * S['rate']
    img = soften(at(st) if S['rate'] < 1 else frame(round(st * FPS)))
    x, y = px(st); z = punch(t) * (1.06 if S['k'] in ('Dslow', 'END') else 1.0)
    ch = int(SH / z); cw = ch
    cx = x * SW; cy = SH / 2 * (1 - (z - 1) * 3) + y * SH * (z - 1) * 3
    x0 = int(min(max(cx - cw / 2, 0), SW - cw)); y0 = int(min(max(cy - ch / 2, 0), SH - ch))
    crop = img[y0:y0 + ch, x0:x0 + cw]; box = cv2.resize(crop, (WS, WS), interpolation=cv2.INTER_AREA)
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(crop, (cw // 10, ch // 10)), (0, 0), 4), (OW, OH)); bg = (bg * 0.42).astype(np.uint8)
    bg[WY:WY + WS] = box
    ph = (t % 0.5) / 0.5; th = 4 + int(8 * max(0, 1 - ph / 0.35))                 # border pulses on every beat
    col = tuple(int(c * (0.6 + 0.4 * max(0, 1 - ph / 0.35))) for c in LIME)
    cv2.line(bg, (0, WY - 3), (OW, WY - 3), col, th); cv2.line(bg, (0, WY + WS + 2), (OW, WY + WS + 2), col, th)
    for c in CONTACTS:                                                                 # 3-frame flash on the hit
        if 0 <= t - c < 0.1: bg = cv2.addWeighted(bg, 0.72, np.full_like(bg, 255), 0.28, 0)
    if S['k'] == 'Dslow': cv2.rectangle(bg, (6, 6), (OW - 7, OH - 7), LIME, 12)
    if S['k'] == 'END': k = min(1, u / 0.3); bg = cv2.addWeighted(bg, 1 - 0.4 * k, np.zeros_like(bg), 0.4 * k, 0)
    b = cv2.GaussianBlur(bg, (0, 0), 1.2); return cv2.addWeighted(bg, 1.2, b, -0.2, 0)
bug = cv2.imread(f'{US}/logo.png', cv2.IMREAD_UNCHANGED); bug = cv2.resize(bug, (120, int(120 * bug.shape[0] / bug.shape[1])))
def paste(dst, im, cx, cy):
    h, w = im.shape[:2]; x0, y0 = cx - w // 2, cy - h // 2; a = im[:, :, 3:4] / 255.0
    dst[y0:y0 + h, x0:x0 + w] = (dst[y0:y0 + h, x0:x0 + w] * (1 - a) + im[:, :, :3] * a).astype(np.uint8)
VID = f'{WD}/video.mp4'
ff = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', VID], stdin=subprocess.PIPE)
for i in range(int(round(TOTAL * FPS))):
    img = render(i / FPS); paste(img, bug, 966, 330); ff.stdin.write(np.ascontiguousarray(img).tobytes())
ff.stdin.close(); ff.wait()
# ---- voices + captions ------------------------------------------------------------------------------
VO = {f[:-4]: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'm16/vo/{f}'], capture_output=True, text=True).stdout)
      for f in os.listdir('m16/vo') if f.endswith('.wav')}
WORDS = json.load(open('m16/vo/words.json'))
TXT = {'j0': "Okay, watch this one.", 'b1': "Big serve from the orange cap!", 'j2': "Clean!", 'b2': "Ohh, full dive!", 'j3': "Still swinging!", 'b5': "Look at that footwork.", 'b6': "Rate the moves, one to ten.", 'j7': "Comment below!"}
VO_AT = [('j0', 0.1), ('b1', 2.6), ('j2', 8.7), ('b2', 12.15), ('j3', 15.7), ('b5', 22.6), ('b6', T_END + 0.2), ('j7', T_END + 2.6)]
for (a, ta), (b, tb) in zip(VO_AT, VO_AT[1:]): assert ta + VO[a] <= tb + 0.2, (a, b)
assert VO_AT[-1][1] + VO['j7'] <= TOTAL + 0.02
def ts(x): x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
LIMEa, WHITE, CORAL = '&H3CF0D4&', '&HFFFFFF&', '&H597AFF&'; WHO = {'b': ('BRIAN', LIMEa), 'j': ('JESSICA', CORAL)}
ev = []
def line_words(key, t0):
    W = WORDS[key]; S_ = TXT[key].split()
    if len(S_) == len(W): W = [(a, b, s) for (a, b, _), s in zip(W, S_)]
    else: a0, a1 = W[0][0], W[-1][1]; st_ = (a1 - a0) / len(S_); W = [(a0 + i * st_, a0 + (i + 1) * st_, w) for i, w in enumerate(S_)]
    return [(t0 + a, t0 + b, w) for a, b, w in W]
for n, (k, t0) in enumerate(VO_AT):
    nxt = VO_AT[n + 1][1] if n + 1 < len(VO_AT) else TOTAL; t1 = min(t0 + VO[k] + 0.25, nxt - 0.02); y = 1430
    name, col = WHO[k[0]]; ev.append(f"Dialogue: 3,{ts(t0)},{ts(t1)},Who,,0,0,0,,{{\\an5\\pos({OW//2},{y - 92})\\fs40\\1c{col}\\fad(60,60)}}{name}")
    wl = line_words(k, t0); chunks = []; cur = []
    for w in wl:
        if cur and (len(' '.join(x[2] for x in cur + [w])) > 16 or cur[-1][2][-1] in '.,!?'): chunks.append(cur); cur = [w]
        else: cur.append(w)
    chunks.append(cur)
    for ci, chn in enumerate(chunks):
        c0 = chn[0][0] if ci else t0; c1 = chunks[ci + 1][0][0] if ci + 1 < len(chunks) else t1
        for wi, (a, b, w) in enumerate(chn):
            w0 = c0 if wi == 0 else a; w1 = chn[wi + 1][0] if wi + 1 < len(chn) else c1
            parts = [f"{{\\1c{col}\\fscx112\\fscy112}}{x.upper()}{{\\1c{WHITE}\\fscx100\\fscy100}}" if j == wi else x.upper() for j, (_, _, x) in enumerate(chn)]
            ev.append(f"Dialogue: 2,{ts(w0)},{ts(w1)},Word,,0,0,0,,{{\\an5\\pos({OW//2},{y})\\fs92}}{' '.join(parts)}")
def slam(t0, t1, txt, y, fs, fo=60): ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Slam,,0,0,0,,{{\\an5\\pos({OW//2},{y})\\fs{fs}\\fscx150\\fscy150\\t(0,110,\\fscx100\\fscy100)\\fad(10,{fo})}}{txt}")
slam(0.0, 1.75, f"SERVE · SWING · {{\\1c{LIMEa}}}DIVE", 345, 84)
for c, w in POPS.items(): slam(c - 0.25, c + 0.75, f"{{\\1c{LIMEa}}}{w}", 440, 118, 120)         # pops on the 'and'
ev.append(f"Dialogue: 2,{ts(1.75)},{ts(T_END)},Tag,,0,0,0,,{{\\an5\\pos({OW//2},312)\\fs46\\fad(120,80)}} ORANGE CAP · HIGHLIGHTS ")
slam(T_END + 0.0, TOTAL, "RATE THE MOVES", 600, 104, 0); slam(T_END + 0.5, TOTAL, f"{{\\1c{LIMEa}}}1–10", 760, 190, 0)
ev.append(f"Dialogue: 2,{ts(T_END + 1.0)},{ts(TOTAL)},Pill,,0,0,0,,{{\\an5\\pos({OW//2},930)\\fs44\\fad(100,0)}} COMMENT BELOW · @UNITEDSETS ")
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {OW}
PlayResY: {OH}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,Montserrat ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,8,5,5,60,60,0,1
Style: Who,Montserrat ExtraBold,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,4,0,1,5,2,5,60,60,0,1
Style: Slam,Montserrat ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,1,0,1,6,8,5,60,60,0,1
Style: Pill,Montserrat ExtraBold,40,&H00624A01,&H00624A01,&H003CF0D4,&H003CF0D4,0,0,0,0,100,100,3,0,3,18,0,5,60,60,0,1
Style: Tag,Montserrat ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&H001E1EE6,&H001E1EE6,0,0,0,0,100,100,6,0,3,16,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n'
open(f'{WD}/text.ass', 'w').write(ass)
# ---- audio: court + voices (+ music) ----------------------------------------------------------------
def mix(with_music, out):
    ins, fc, ch = ['-i', SRC], [], []
    for j, s in enumerate(L):
        a, b = s['s0'], s['s0'] + s['dur'] * s['rate']; c = f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo"
        if s['rate'] < 0.95: c += f",asetrate={int(48000 * s['rate'])},aresample=48000"
        fc.append(c + f",volume={0.55 if with_music else 2.2},apad,atrim=0:{s['dur']:.4f}[a{j}]"); ch.append(f'[a{j}]')
    fc.append(f"{''.join(ch)}concat=n={len(ch)}:v=0:a=1,acompressor=threshold=0.2:ratio=3:attack=5:release=120[court]"); k = 1; vl = []
    for key, t0 in VO_AT:
        ins += ['-i', f'm16/vo/{key}.wav']; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.8,adelay={int(t0*1000)}|{int(t0*1000)}[v{k}]"); vl.append(f'[v{k}]'); k += 1
    fc.append(f"{''.join(vl)}amix=inputs={len(vl)}:normalize=0,apad=whole_dur={TOTAL:.3f},asplit=3[vo][key][key2]")
    fx = [(f'{SFX}/pop.wav', c - 0.25, 0.45) for c in POPS] + [(f'{SFX}/pop.wav', T_END, 0.5), (f'{SFX}/pop.wav', T_END + 0.5, 0.5)]
    fl = []
    for name, t0, g in fx:
        ins += ['-i', name]; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={int(t0*1000)}|{int(t0*1000)}[f{k}]"); fl.append(f'[f{k}]'); k += 1
    fc.append("[court][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[duck]")
    parts = ['[duck]', '[vo]'] + fl
    if with_music:
        ins += ['-ss', '72.115', '-t', f'{TOTAL + 0.5:.3f}', '-i', 'm16/music120.wav']
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.62,afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2[mus0]")
        fc.append("[mus0][key2]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=250[mus]"); parts.append('[mus]')
    else: fc.append("[key2]anullsink")
    fc.append(f"{''.join(parts)}amix=inputs={len(parts)}:normalize=0,atrim=0:{TOTAL:.3f}[mix]")
    raw = out + '.raw.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[mix]', '-ar', '48000', '-ac', '2', raw], check=True)
    m = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', raw, '-af', f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.7:level=false", '-ar', '48000', out], check=True)
for tag, wm in (('with-music', True), ('no-music', False)):
    MIX = f'{WD}/mix_{tag}.wav'; mix(wm, MIX)
    OUT = f'm16/out/UnitedSets-Short-16-serve-swing-dive-{tag}.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', MIX, '-vf', f"subtitles={WD}/text.ass:fontsdir={FONTS}", '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', OUT], check=True)
    json.dump({'video': OUT, 'aspect': '9:16', 'width': OW, 'height': OH, 'fps': FPS, 'duration': TOTAL, 'target_duration': [12, 60],
               'shots': [{'t0': round(s['t0'], 3), 'd': round(s['dur'], 3), 'kind': 'clip', 'trans': 'flash' if s['k'] == 'Dslow' else 'whip' if s['k'] == 'B' else 'cut'} for s in L[:-1]] + [{'t0': T_END, 'd': L[-1]['dur'], 'kind': 'card', 'trans': 'pop'}],
               'vo': [{'line': j + 1, 'at': round(t0, 3), 'dur': VO[key], 'file': os.path.abspath(f'm16/vo/{key}.wav')} for j, (key, t0) in enumerate(VO_AT)],
               'end_card': [T_END, TOTAL], 'ass': os.path.abspath(f'{WD}/text.ass'), 'safe_zone': {'top': 280, 'bottom': 1500, 'side': 60}, 'logo_until': TOTAL, 'surface': 'hard'},
              open(OUT.replace('.mp4', '.qc.json'), 'w'), indent=1)
    print('wrote', OUT, round(TOTAL, 2))
print('contacts (video s)', CONTACTS)
