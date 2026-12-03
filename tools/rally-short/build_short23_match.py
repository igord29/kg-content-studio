"""Short 23 "How does she get THAT back?": black tank top (QF Meyers vs Franco, 6.14.26, tournament match camera; new player).
Short 05 base: cold open on the best moment + question, flash into the serve, the FULL point at real speed, the finish, then a labelled
slow-mo replay of the get, ending on the comment question. Stacked layout: top = the match camera (whole court, both players, every
exchange), bottom = a smooth follow-cam on her. Light colour grade. Camera watermark (brand + clock) cropped/blurred out.
Source win2/p30.mp4 = Meyers_Franco_QF 4297-4339 s. Facts (frames + racket sound): she serves ~6.8; rally to ~22.4 (hits 8.1, 10.4,
11.4, 12.8, 13.7, 14.8 big forehand, 17.3, sprint 17.8-18.2 and low get 18.8, 19.4, 20.0, 21.2, 22.4); ball dead at her feet by the
side curtain 22.9; she serves the next point ~26. Winner not visible -> the video asks, never claims.
usage: python3.13 m23/build23.py   (from scratchpad/hl)"""
import cv2, json, math, os, subprocess, numpy as np
FPS, OW, OH = 30, 1080, 1920
FONTS = '/home/user/kg-content-studio/assets/story/fonts'; US = '/tmp/claude-0/-home-user-kg-content-studio/a80d6f28-a584-5a33-8c8f-b33e0110540d/scratchpad/us'
SRC = 'win2/p30.mp4'; WD = 'm23/build'; os.makedirs(WD, exist_ok=True); os.makedirs('m23/out', exist_ok=True)
SFX = f'{US}/sfx'; RX = 'm23/sfx'
cap = cv2.VideoCapture(SRC); SW, SH = int(cap.get(3)), int(cap.get(4)); NF = int(cap.get(7))
# ---- timeline -------------------------------------------------------------------------------------
SEG = [(17.30, 19.20, 0.8, 'C'),          # cold open: the sprint + low get
       (5.60, 24.40, 1.0, 'P'),           # THE FULL POINT, serve to dead ball + 1.5 s
       (17.40, 19.30, 0.4, 'R')]          # labelled replay of the get
L = []; t = 0
for a, b, r, k in SEG:
    d = (b - a) / r; L.append(dict(s0=a, rate=r, t0=t, dur=d, k=k)); t += d
TOTAL = t; T_P = L[1]['t0']; T_R = L[2]['t0']
def seg_at(t): return next((s for s in L if s['t0'] <= t < s['t0'] + s['dur']), L[-1])
def v_of(src, k='P'):
    s = next(x for x in L if x['k'] == k); return s['t0'] + (src - s['s0']) / s['rate']
# ---- tracking: her box (near player), smoothed --------------------------------------------------
TR = np.array([[r[0], r[1], r[2], r[4]] for r in json.load(open('m23/track.json')) if r[1] is not None])
def her(st, sig=0.35):
    w = np.exp(-((TR[:, 0] - st) / sig) ** 2); w /= w.sum()
    return float((TR[:, 1] * w).sum()), float((TR[:, 2] * w).sum()), float((TR[:, 3] * w).sum())
_c = {}
def frame(i):
    i = max(0, min(NF - 1, int(i)))
    if i not in _c:
        if len(_c) > 90: _c.clear()
        cap.set(cv2.CAP_PROP_POS_FRAMES, i); ok, f = cap.read()
        f[1330:, :520] = cv2.GaussianBlur(f[1330:, :520], (0, 0), 18)          # clock
        f[1310:, 2000:] = cv2.GaussianBlur(f[1310:, 2000:], (0, 0), 18)        # camera brand
        _c[i] = f
    return _c[i]
def at(st):
    x = st * FPS; i = int(x); w = x - i
    return frame(i) if w < 0.15 else frame(i + 1) if w > 0.85 else cv2.addWeighted(frame(i), 1 - w, frame(i + 1), w, 0)
LUT = np.clip((np.arange(256) / 255.0 - 0.5) * 1.10 + 0.5, 0, 1) ** 0.95 * 255
LUT = LUT.astype(np.uint8)
def grade(img, sat=1.16):
    img = cv2.LUT(img, LUT)
    h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * sat, 0, 255)
    img = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR)
    b = cv2.GaussianBlur(img, (0, 0), 1.4); return cv2.addWeighted(img, 1.35, b, -0.35, 0)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
LIME = (60, 240, 212); RED = (60, 60, 230)
TOPY, TOPH = 250, 608                     # match camera window (1080x608)
BOTY, BOTH = 880, 760                     # follow-cam window (1080x760)
def render(t):
    S = seg_at(t); u = t - S['t0']; st = S['s0'] + u * S['rate']
    img = at(st) if S['rate'] < 1 else frame(round(st * FPS))
    hx, hy, hh = her(st)
    # top: whole court, crop the bottom 110 px (watermarks) keeping 16:9, follow her x gently
    ch = 1330; cw = int(ch * 16 / 9); x0 = int(min(max(hx * SW - cw / 2, 0), SW - cw))
    top = cv2.resize(img[0:ch, x0:x0 + cw], (OW, TOPH), interpolation=cv2.INTER_AREA)
    # bottom: follow-cam on her
    bh = max(430, 1.75 * hh * SH) * (0.85 if S['k'] == 'R' else 1.0); bw = bh * OW / BOTH
    cx, cy = hx * SW, (hy - 0.03) * SH
    bx0 = int(min(max(cx - bw / 2, 0), SW - bw)); by0 = int(min(max(cy - bh / 2, 0), 1305 - bh))
    bot = cv2.resize(img[by0:by0 + int(bh), bx0:bx0 + int(bw)], (OW, BOTH), interpolation=cv2.INTER_AREA)
    top, bot = grade(top), grade(bot)
    if S['k'] == 'R':
        for im in (top, bot):
            g = cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); im[:] = cv2.addWeighted(im, 0.8, g, 0.2, 0)
    bg = cv2.resize(cv2.GaussianBlur(cv2.resize(img, (SW // 12, SH // 12)), (0, 0), 3), (OH * SW // SH, OH))
    xo = (bg.shape[1] - OW) // 2; bg = (bg[:, xo:xo + OW] * 0.30).astype(np.uint8)
    bg[TOPY:TOPY + TOPH] = top; bg[BOTY:BOTY + BOTH] = bot
    col = RED if S['k'] == 'R' else LIME
    for y in (TOPY - 3, TOPY + TOPH + 2, BOTY - 3, BOTY + BOTH + 2): cv2.line(bg, (0, y), (OW, y), col, 5)
    if S['k'] == 'R':
        cv2.rectangle(bg, (28, BOTY + 24), (300, BOTY + 92), RED, -1)
        cv2.putText(bg, 'REPLAY', (50, BOTY + 78), cv2.FONT_HERSHEY_DUPLEX, 1.6, (255, 255, 255), 3, cv2.LINE_AA)
    d = t - T_P
    if 0 <= d < 0.15: bg = cv2.addWeighted(bg, 1 - 0.6 * (1 - d / 0.15), np.full_like(bg, 255), 0.6 * (1 - d / 0.15), 0)
    d = t - T_R
    if 0 <= d < 0.12: bg = cv2.addWeighted(bg, 0.5, np.full_like(bg, 255), 0.5, 0)
    return bg
bug = cv2.imread(f'{US}/logo.png', cv2.IMREAD_UNCHANGED); bug = cv2.resize(bug, (92, int(92 * bug.shape[0] / bug.shape[1])))
def paste(dst, im, cx, cy):
    h, w = im.shape[:2]; x0, y0 = cx - w // 2, cy - h // 2; a = im[:, :, 3:4] / 255.0
    dst[y0:y0 + h, x0:x0 + w] = (dst[y0:y0 + h, x0:x0 + w] * (1 - a) + im[:, :, :3] * a).astype(np.uint8)
VID = f'{WD}/video.mp4'
if os.environ.get('SKIPVID') != '1':
    ff = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', VID], stdin=subprocess.PIPE)
    for i in range(int(round(TOTAL * FPS))):
        img = render(i / FPS); paste(img, bug, 1022, TOPY + 56); ff.stdin.write(np.ascontiguousarray(img).tobytes())
    ff.stdin.close(); ff.wait()
# ---- voices + captions ----------------------------------------------------------------------------
VO = {f[:-4]: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'm23/vo/{f}'], capture_output=True, text=True).stdout)
      for f in os.listdir('m23/vo') if f.endswith('.wav')}
WORDS = json.load(open('m23/vo/words.json'))
TXT = {'j0': "Wait… how does she get THAT back?!", 'b1': "Okay. Watch the whole point.", 'j2': "Corner to corner!", 'b3': "Big forehand.",
       'j4': "She's running everything down!", 'b5': "There it is. Still gets it back!", 'j6': "Wait… where did that ball go?",
       'b7': "Run it back.", 'j8': "Who won this point? Tell us below!"}
VO_AT = [('j0', 0.08), ('b1', v_of(5.7)), ('j2', v_of(11.0)), ('b3', v_of(14.85)), ('j4', v_of(16.2)), ('b5', v_of(18.9)),
         ('j6', v_of(21.3)), ('b7', T_R + 0.1), ('j8', TOTAL - VO['j8'] - 0.08)]
for (a, ta), (b, tb) in zip(VO_AT, VO_AT[1:]): assert ta + VO[a] <= tb + 0.15, (a, b, ta + VO[a], tb)
exec(open('m23/_cap_block.py').read().replace('y = 1420', 'y = 1745').replace('#SLAMS#', '''
def slam(t0, t1, txt, y, fs, fo=60, fi=10): ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Slam,,0,0,0,,{{\\\\an5\\\\pos({OW//2},{y})\\\\fs{fs}\\\\fscx150\\\\fscy150\\\\t(0,110,\\\\fscx100\\\\fscy100)\\\\fad({fi},{fo})}}{txt}")
slam(0.0, T_P, "HOW DOES SHE", 112, 74, 0, 0); slam(0.0, T_P, f"GET {{\\\\1c{LIMEa}}}THAT{{\\\\1c{WHITE}}} BACK?!", 185, 92, 0, 0)
slam(v_of(18.8) - 0.1, v_of(18.8) + 1.1, f"{{\\\\1c{LIMEa}}}STILL GETS IT!", BOTY + 640, 96, 120)
slam(T_R, TOTAL, f"WHO WON", 112, 80, 0, 0); slam(T_R, TOTAL, f"THIS {{\\\\1c{LIMEa}}}POINT?", 185, 100, 0, 0)
ev.append(f"Dialogue: 2,{ts(T_P)},{ts(T_R)},Tag,,0,0,0,,{{\\\\an5\\\\pos({OW//2},150)\\\\fs46\\\\fad(120,80)}} THE FULL POINT · BLACK TANK ")
# (no comment pill: the bottom of the frame sits under the platform buttons; the headline + voice ask for comments)
'''.replace('BOTY_PILL', str(1862))))
# ---- audio ------------------------------------------------------------------------------------------
def mix(out):
    ins, fc, ch = ['-i', SRC], [], []
    for j, s in enumerate(L):
        a, b = s['s0'], s['s0'] + s['dur'] * s['rate']; c = f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo"
        c += f",asetrate={int(48000 * s['rate'])},aresample=48000" if s['rate'] < 0.6 else (f",atempo={s['rate']:.5f}" if abs(s['rate'] - 1) > 1e-3 else '')
        vol = 1.6 if s['k'] == 'P' else 0.9
        fc.append(c + f",volume={vol},apad,atrim=0:{s['dur']:.4f}[a{j}]"); ch.append(f'[a{j}]')
    fc.append(f"{''.join(ch)}concat=n={len(ch)}:v=0:a=1[court]"); k = 1; vl = []
    for key, t0 in VO_AT:
        ins += ['-i', f'm23/vo/{key}.wav']; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=2.3,adelay={int(t0*1000)}|{int(t0*1000)}[v{k}]"); vl.append(f'[v{k}]'); k += 1
    fc.append(f"{''.join(vl)}amix=inputs={len(vl)}:normalize=0,apad=whole_dur={TOTAL:.3f},asplit=2[vo][key]")
    fx = [(f'{SFX}/whoosh.wav', T_P - 0.12, 0.35), (f'{SFX}/pop.wav', v_of(18.8) - 0.1, 0.3), (f'{SFX}/whoosh.wav', T_R - 0.1, 0.35),
          (f'{RX}/subdrop.wav', 0.0, 0.25), (f'{SFX}/ding.wav', T_R + 0.6, 0.22)]
    fl = []
    for name, t0, g in fx:
        ins += ['-i', name]; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={int(max(0,t0)*1000)}|{int(max(0,t0)*1000)}[f{k}]"); fl.append(f'[f{k}]'); k += 1
    fc.append("[court][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[duck]")
    parts = ['[duck]', '[vo]'] + fl
    fc.append(f"{''.join(parts)}amix=inputs={len(parts)}:normalize=0,atrim=0:{TOTAL:.3f}[mix]")
    raw = out + '.raw.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[mix]', '-ar', '48000', '-ac', '2', raw], check=True)
    m = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', raw, '-af', f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.7:level=false", '-ar', '48000', out], check=True)
MIX = f'{WD}/mix.wav'; mix(MIX)
OUT = 'm23/out/UnitedSets-Short-23-how-does-she-get-that-back.mp4'
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', MIX, '-vf', f"subtitles={WD}/text.ass:fontsdir={FONTS}", '-map', '0:v', '-map', '1:a',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', OUT], check=True)
json.dump({'video': OUT, 'aspect': '9:16', 'width': OW, 'height': OH, 'fps': FPS, 'duration': TOTAL, 'target_duration': [12, 60],
           'shots': [{'t0': round(s['t0'], 3), 'd': round(s['dur'], 3), 'kind': 'clip', 'trans': 'flash' if s['k'] != 'C' else 'cut'} for s in L],
           'vo': [{'line': j + 1, 'at': round(t0, 3), 'dur': VO[key], 'file': os.path.abspath(f'm23/vo/{key}.wav')} for j, (key, t0) in enumerate(VO_AT)],
           'end_card': [TOTAL, TOTAL], 'ass': os.path.abspath(f'{WD}/text.ass'), 'safe_zone': {'top': 60, 'bottom': 1860, 'side': 60}, 'logo_until': TOTAL, 'surface': 'hard'},
          open(OUT.replace('.mp4', '.qc.json'), 'w'), indent=1)
print('wrote', OUT, round(TOTAL, 2))
