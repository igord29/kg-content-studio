"""Short 20 v2 "This rally won't end": blond boy in the black shirt (S21b raw recording, June 21; new player). 96 BPM grid, no-music master.
Client on v1: "I couldn't see anything... it just showed that one player hitting the ball. Show the full rally with the other player,
expand the screen so it looks like an actual match." So v2 is ONE continuous shot of the whole rally (reel 153.9-182.3) in a WIDE match
window (1800x1440 of the 2560x1440 source -> 1080x864), panned to keep both players in frame. No montage. Speed-ramped 0.99-1.14x
between his hits so each one lands on a beat. Client (Dec 1): his forehand at 179.14 goes INTO THE NET (tape ~179.65) and the
point ends there, so v2 stops there: the last ball is slowed with a push-in on the net, ~2 s after, then "RATE IT 1-10".
Source m20/src20.mp4 = reel S21b 130-220 (src = reel - 130). Recording cut at 151.7 never crossed.
His verified hits: 154.50, 157.87, 160.97, 162.83, 169.23, 172.31, 175.76, 179.14 (into the net). 184.68 / 187.87 are after the point.
usage: python3.13 m20/build20w.py   (from scratchpad/hl; copied here as build_short20_96bpm.py, v1 box cut is in git history)"""
import cv2, json, math, os, re, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
FPS, OW, OH = 30, 1080, 1920
FONTS = '/home/user/kg-content-studio/assets/story/fonts'; US = '/tmp/claude-0/-home-user-kg-content-studio/a80d6f28-a584-5a33-8c8f-b33e0110540d/scratchpad/us'
SRC = 'm20/src20.mp4'; WD = 'm20/buildw'; os.makedirs(WD, exist_ok=True); os.makedirs('m20/out', exist_ok=True)
SFX = f'{US}/sfx'; RX = 'm20/sfx'; O = 130.0                     # src = reel - 130
cap = cv2.VideoCapture(SRC); SW, SH = int(cap.get(3)), int(cap.get(4)); NF = int(cap.get(7))
# ---- timeline (all lengths are whole beats) ---------------------------------------------------------
BPM = 96; B = 60 / BPM                      # 96 BPM = 0.625 s per beat (hip-hop / pop tempo, e.g. "Shape of You")
# Part 1: montage of his other points (jump cuts OK). Part 2: the full final point in ONE continuous shot, serve -> dive -> recovery
# (client: "jump cuts during the beginning, full dive at the end, without reusing the same video"). Part 2 is speed-ramped
# between contacts (0.93-1.06x) so every hit still lands on a beat; the dive itself slows to 0.5x in place - no footage repeats.
HIT = [154.50, 157.87, 160.97, 162.83, 169.23, 172.31, 175.76, 179.14]     # 179.14 goes into the net (tape ~179.65)
NB = [5, 5, 3, 9, 5, 5, 5]                                              # beats between his hits (rates 0.99-1.14)
SEG = [(153.875 - O, 154.50 - O, 1.0, 'P')] + [(a - O, b - O, (b - a) / (n * B), 'P') for a, b, n in zip(HIT, HIT[1:], NB)]
NET = 179.65                                                                 # his last ball hits the tape and drops on his side: point over
SEG += [(179.14 - O, 180.39 - O, 0.5, 'Dslow'), (180.39 - O, 182.265 - O, 1.0, 'T')]   # slow into the net, then ~2 s after
L = []; t = 0
for a, b, r, k in SEG:
    d = (b - a) / r; L.append(dict(s0=a, rate=r, t0=t, dur=d, k=k)); t += d
TOTAL = t; T_END = TOTAL
for s in L: assert abs(s['t0'] / B - round(s['t0'] / B)) < 1e-4, ('cut off-beat', s)
CONTACT_SRC = [x - O for x in HIT]
def v_of(src):
    for s in L:
        if s['s0'] - 1e-6 <= src <= s['s0'] + s['dur'] * s['rate'] + 1e-6: return s['t0'] + (src - s['s0']) / s['rate']
CONTACTS = [v_of(c) for c in CONTACT_SRC]
for c in CONTACTS: assert abs(c / B - round(c / B)) < 1e-4, ('contact off-beat', c)
POPS = {CONTACTS[1]: 'ON THE RUN!', CONTACTS[4]: 'LUNGE!', CONTACTS[6]: 'WIDE!'}
T_FULL = next(x['t0'] for x in L if x['k'] == 'P')
def seg_at(t): return next((s for s in L if s['t0'] <= t < s['t0'] + s['dur']), L[-1])
# ---- player track (largest person) -> smoothed box centre -------------------------------------------
T2 = json.load(open('m20/track2.json')); T2t = np.array([r[0] for r in T2])
def _arr(i): return np.array([np.nan if r[i] is None else r[i] for r in T2], float)
NX, NY, FX, FY = _arr(1), _arr(2), _arr(3), _arr(4)
def _medf(a, half=5):                                  # 1 s median: drops one-off detections on other courts
    o = a.copy()
    for i_ in range(len(a)):
        w_ = a[max(0, i_ - half):i_ + half + 1]; w_ = w_[~np.isnan(w_)]
        if not np.isnan(a[i_]) and len(w_) >= 3 and abs(a[i_] - np.median(w_)) > 0.1: o[i_] = np.nan
    return o
NX, FX = _medf(NX), _medf(FX)
_raw, _last = [], 0.5
for i_ in range(len(T2)):
    xs_ = [v for v in (NX[i_], FX[i_]) if not np.isnan(v)]
    if xs_: _last = sum(xs_) / len(xs_)                   # midpoint of both players (or whoever is visible)
    _raw.append(_last)
_raw = np.array(_raw)
def centre(st):
    w = np.exp(-((T2t - st) / 0.6) ** 2); return float((_raw * w).sum() / w.sum())
def sm(a, st, sig=0.4):
    m = (np.abs(T2t - st) < 3 * sig) & ~np.isnan(a)
    if not m.any(): return None
    w = np.exp(-((T2t[m] - st) / sig) ** 2); return float((a[m] * w).sum() / w.sum())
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
        if -B / 2 <= d < 0: z = max(z, 1 + 0.09 * ease((d + B / 2) / (B / 2)))        # rises on the 'and'
        elif 0 <= d < 0.45: z = max(z, 1 + 0.09 * (1 - ease(d / 0.45)))          # lands on the beat, settles
    return z
WY = 400; CW0, CH0 = 1800, 1440; WW = 1080; WH = int(round(WW * CH0 / CW0))          # wide match window, 1080x694
LIME = (60, 240, 212)
def render(t):
    S = seg_at(t); u = t - S['t0']; st = S['s0'] + u * S['rate']
    img = soften(at(st) if S['rate'] < 1 else frame(round(st * FPS)))
    cx = centre(st) * SW; cy = SH / 2; z = 1 + (punch(t) - 1) * 0.6
    if S['k'] == 'Dslow': z *= 1.05
    if st > 179.3 - O:                                  # his last ball: push in on the net where it hits the tape (net centre ~x 0.52, y 0.27)
        k = ease((st - (179.3 - O)) / 0.6)
        z = z * (1 - k) + 1.8 * k; cx = cx * (1 - k) + 0.52 * SW * k; cy = cy * (1 - k) + 0.30 * SH * k
    cw, ch = CW0 / z, CH0 / z
    x0 = int(min(max(cx - cw / 2, 0), SW - cw)); y0 = int(min(max(cy - ch / 2, 0), SH - ch))
    crop = img[y0:y0 + int(ch), x0:x0 + int(cw)]; win = cv2.resize(crop, (WW, WH), interpolation=cv2.INTER_AREA)
    bw = OH * SW // SH; bg = cv2.resize(cv2.GaussianBlur(cv2.resize(img, (SW // 10, SH // 10)), (0, 0), 4), (bw, OH))
    xo = (bw - OW) // 2; bg = (bg[:, xo:xo + OW] * 0.42).astype(np.uint8)
    bg[WY:WY + WH] = win
    ph = (t % B) / B; th = 4 + int(8 * max(0, 1 - ph / 0.35))                 # border pulses on every beat
    col = tuple(int(c * (0.6 + 0.4 * max(0, 1 - ph / 0.35))) for c in LIME)
    cv2.line(bg, (0, WY - 3), (OW, WY - 3), col, th); cv2.line(bg, (0, WY + WH + 2), (OW, WY + WH + 2), col, th)
    for c in CONTACTS:
        if 0 <= t - c < 0.1: bg = cv2.addWeighted(bg, 0.8, np.full_like(bg, 255), 0.2, 0)
    if S['k'] == 'Dslow': cv2.rectangle(bg, (4, WY - 10), (OW - 5, WY + WH + 9), LIME, 8)
    b = cv2.GaussianBlur(bg, (0, 0), 1.2); return cv2.addWeighted(bg, 1.2, b, -0.2, 0)
bug = cv2.imread(f'{US}/logo.png', cv2.IMREAD_UNCHANGED); bug = cv2.resize(bug, (96, int(96 * bug.shape[0] / bug.shape[1])))
def paste(dst, im, cx, cy):
    h, w = im.shape[:2]; x0, y0 = cx - w // 2, cy - h // 2; a = im[:, :, 3:4] / 255.0
    dst[y0:y0 + h, x0:x0 + w] = (dst[y0:y0 + h, x0:x0 + w] * (1 - a) + im[:, :, :3] * a).astype(np.uint8)
VID = f'{WD}/video.mp4'
ff = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', VID], stdin=subprocess.PIPE)
for i in range(int(round(TOTAL * FPS))):
    img = render(i / FPS); paste(img, bug, 1018, WY + 58); ff.stdin.write(np.ascontiguousarray(img).tobytes())
ff.stdin.close(); ff.wait()
# ---- voices + captions ------------------------------------------------------------------------------
VO = {f[:-4]: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'm20/vo/{f}'], capture_output=True, text=True).stdout)
      for f in os.listdir('m20/vo') if f.endswith('.wav')}
WORDS = json.load(open('m20/vo/words.json'))
TXT = {'jh': "This rally will not end!", 'ja': "Again!", 'bs': "Still going!", 'jl': "Last ball…", 'bq': "In or out? Comment below!", 'jw': "Wide one… and gets it!", 'jo': "Off the screen… still running!", 'bk': "Back in it!", 'bn': "Ohh… into the net!", 'jr': "Rate that rally!", 'b1': "Big swing!", 'b2': "Ohh, the lunge!", 'b4': "Now watch the whole point.",
       'j3': "On the run!", 'b3': "Still gets there!", 'b5': "And that's the point.", 'b6': "Rate the moves, one to ten.", 'j7': "Comment below!"}
VO_AT = [('jh', 0.1), ('j3', CONTACTS[1] + 0.1), ('b1', CONTACTS[2] + 0.1), ('jo', v_of(165.2 - O)), ('b2', CONTACTS[4] + 0.1), ('ja', CONTACTS[5] + 0.15),
         ('jw', CONTACTS[6] + 0.1), ('bn', v_of(NET - O) + 0.05), ('jr', TOTAL - VO['jr'] - 0.06)]
for (a, ta), (b, tb) in zip(VO_AT, VO_AT[1:]): assert ta + VO[a] <= tb + 0.2, (a, b)
assert VO_AT[-1][1] + VO[VO_AT[-1][0]] <= TOTAL + 0.02, 'last line runs past the end'
def ts(x): x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
LIMEa, WHITE, CORAL = '&H3CF0D4&', '&HFFFFFF&', '&H597AFF&'; WHO = {'b': ('BRIAN', LIMEa), 'j': ('JESSICA', CORAL)}
ev = []
def line_words(key, t0):
    W = WORDS[key]; S_ = TXT[key].split()
    if len(S_) == len(W): W = [(a, b, s) for (a, b, _), s in zip(W, S_)]
    else: a0, a1 = W[0][0], W[-1][1]; st_ = (a1 - a0) / len(S_); W = [(a0 + i * st_, a0 + (i + 1) * st_, w) for i, w in enumerate(S_)]
    return [(t0 + a, t0 + b, w) for a, b, w in W]
for n, (k, t0) in enumerate(VO_AT):
    nxt = VO_AT[n + 1][1] if n + 1 < len(VO_AT) else TOTAL; t1 = min(t0 + VO[k] + 0.25, nxt - 0.02); y = 1440
    name, col = WHO[k[0]]                                   # no speaker label: the pops sit just under the match window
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
def slam(t0, t1, txt, y, fs, fo=60, fi=10): ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Slam,,0,0,0,,{{\\an5\\pos({OW//2},{y})\\fs{fs}\\fscx150\\fscy150\\t(0,110,\\fscx100\\fscy100)\\fad({fi},{fo})}}{txt}")
T_M = 2.5; T_LAST = CONTACTS[7]; T_NET = v_of(NET - O); T_Q = T_NET + 1.5; PY = 1330
slam(0.0, T_M, f"THIS RALLY {{\\1c{LIMEa}}}WON'T END", 345, 76, 0, 0)                          # frame-1 hook, above the match window   # frame-1 hook, paid off at the end
for c, w in POPS.items(): slam(c - B / 2, c + 0.75, f"{{\\1c{LIMEa}}}{w}", PY, 100, 120)         # pops on the 'and'
slam(T_NET - 0.05, T_Q - 0.05, f"INTO THE {{\\1c{LIMEa}}}NET!", PY, 118, 80)                      # the point ends here
slam(T_Q, TOTAL, f"RATE IT {{\\1c{LIMEa}}}1–10", PY, 118, 0)
ev.append(f"Dialogue: 2,{ts(T_M)},{ts(T_Q)},Tag,,0,0,0,,{{\\an5\\pos({OW//2},345)\\fs46\\fad(120,80)}} BLACK SHIRT · THE FULL RALLY ")
ev.append(f"Dialogue: 2,{ts(T_Q)},{ts(TOTAL)},Pill,,0,0,0,,{{\\an5\\pos({OW//2},345)\\fs46\\fad(80,0)}} RATE THE RALLY 1–10 · COMMENT BELOW ")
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
        if s['rate'] < 0.6: c += f",asetrate={int(48000 * s['rate'])},aresample=48000"
        elif abs(s['rate'] - 1) > 1e-3: c += f",atempo={s['rate']:.5f}"
        fc.append(c + f",volume={0.55 if with_music else 2.2},apad,atrim=0:{s['dur']:.4f}[a{j}]"); ch.append(f'[a{j}]')
    fc.append(f"{''.join(ch)}concat=n={len(ch)}:v=0:a=1,acompressor=threshold=0.2:ratio=3:attack=5:release=120[court]"); k = 1; vl = []
    for key, t0 in VO_AT:
        ins += ['-i', f'm20/vo/{key}.wav']; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.8,adelay={int(t0*1000)}|{int(t0*1000)}[v{k}]"); vl.append(f'[v{k}]'); k += 1
    fc.append(f"{''.join(vl)}amix=inputs={len(vl)}:normalize=0,apad=whole_dur={TOTAL:.3f},asplit=3[vo][key][key2]")
    fx = [(f'{SFX}/pop.wav', c - B / 2, 0.45) for c in POPS] + [(f'{SFX}/pop.wav', T_NET - 0.05, 0.5), (f'{SFX}/pop.wav', T_Q, 0.5)] 
    fx += [(f'{RX}/riser.wav', T_LAST - 1.6, 0.35), (f'{RX}/subdrop.wav', T_NET, 0.6)]
    fl = []
    for name, t0, g in fx:
        ins += ['-i', name]; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={int(t0*1000)}|{int(t0*1000)}[f{k}]"); fl.append(f'[f{k}]'); k += 1
    fc.append("[court][key]sidechaincompress=threshold=0.03:ratio=4:attack=20:release=300[duck]")
    parts = ['[duck]', '[vo]'] + fl
    if with_music:
        ins += ['-ss', '15.98', '-t', f'{TOTAL + 0.5:.3f}', '-i', 'm19/music120.wav']
        fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.62,afade=t=out:st={TOTAL - 1.2:.2f}:d=1.2[mus0]")
        fc.append("[mus0][key2]sidechaincompress=threshold=0.04:ratio=6:attack=15:release=250[mus]"); parts.append('[mus]')
    else: fc.append("[key2]anullsink")
    fc.append(f"{''.join(parts)}amix=inputs={len(parts)}:normalize=0,atrim=0:{TOTAL:.3f}[mix]")
    raw = out + '.raw.wav'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[mix]', '-ar', '48000', '-ac', '2', raw], check=True)
    m = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    m = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', raw, '-af', f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true,alimiter=limit=0.7:level=false", '-ar', '48000', out], check=True)
# no end card (end_card = [TOTAL, TOTAL]): the last frame loops straight into the first
for tag, wm in (('no-music', False),):                   # client: no-music master only; add a 96 BPM song in-app
    MIX = f'{WD}/mix_{tag}.wav'; mix(wm, MIX)
    OUT = f'm20/out/UnitedSets-Short-20-this-rally-wont-end.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', MIX, '-vf', f"subtitles={WD}/text.ass:fontsdir={FONTS}", '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', OUT], check=True)
    json.dump({'video': OUT, 'aspect': '9:16', 'width': OW, 'height': OH, 'fps': FPS, 'duration': TOTAL, 'target_duration': [12, 60],
               'shots': [{'t0': round(s['t0'], 3), 'd': round(s['dur'], 3), 'kind': 'clip', 'trans': 'flash' if s['k'] == 'Dslow' else 'whip' if s['k'] == 'M' else 'cut'} for s in L],
               'vo': [{'line': j + 1, 'at': round(t0, 3), 'dur': VO[key], 'file': os.path.abspath(f'm20/vo/{key}.wav')} for j, (key, t0) in enumerate(VO_AT)],
               'end_card': [TOTAL, TOTAL], 'ass': os.path.abspath(f'{WD}/text.ass'), 'safe_zone': {'top': 280, 'bottom': 1500, 'side': 60}, 'logo_until': TOTAL, 'surface': 'hard'},
              open(OUT.replace('.mp4', '.qc.json'), 'w'), indent=1)
    print('wrote', OUT, round(TOTAL, 2))
print('contacts (video s)', CONTACTS)
