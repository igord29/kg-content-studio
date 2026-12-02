"""Short 22 "Don't blink": white top (S21a recording, June 21) serves and wins a fast exchange with a jumping forehand.
Engagement build (client: "really engaging... GIFs, sound effects, anything to keep the video going"): animated emoji stickers that
bounce in on key shots, a progress bar, camera shake + flash + boom on the big swing, a zoom on her, rapid two-voice commentary, and a
labelled slow-motion INSTANT REPLAY after the point (the rally itself plays once, start to finish, at real speed).
Rally-Short flow (SKILL 0a): one real point, serve 133.99 -> dead ball ~142.0, inside one take (real recording cuts 102.5 / 150.2; camera
re-angles at 119.5 / 124.9 / 131.6 are outside the point). Full camera width so both players stay in view. Her hits checked frame by frame:
serve 133.99, forehand on the run ~136.45, jumping forehand 139.69 (airborne 140.2). The ball then rolls dead on her side (141.2-141.6) and
she walks in: point over, winner not visible, so no winner claimed.
usage: python3.13 m22/build22.py   (from scratchpad/hl)"""
import cv2, json, math, os, re, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont
FPS, OW, OH = 30, 1080, 1920
FONTS = '/home/user/kg-content-studio/assets/story/fonts'; US = '/tmp/claude-0/-home-user-kg-content-studio/a80d6f28-a584-5a33-8c8f-b33e0110540d/scratchpad/us'
SRC = 'reels/S21a_w.mp4'; WD = 'm22/build'; os.makedirs(WD, exist_ok=True); os.makedirs('m22/out', exist_ok=True)
SFX = f'{US}/sfx'; RX = 'm22/sfx'; O = 55.0                      # src = reel - 55
cap = cv2.VideoCapture(SRC); SW, SH = int(cap.get(3)), int(cap.get(4)); NF = int(cap.get(7))
# ---- timeline (all lengths are whole beats) ---------------------------------------------------------
BPM = 96; B = 60 / BPM                      # 96 BPM = 0.625 s per beat (hip-hop / pop tempo, e.g. "Shape of You")
# Part 1: montage of his other points (jump cuts OK). Part 2: the full final point in ONE continuous shot, serve -> dive -> recovery
# (client: "jump cuts during the beginning, full dive at the end, without reusing the same video"). Part 2 is speed-ramped
# between contacts (0.93-1.06x) so every hit still lands on a beat; the dive itself slows to 0.5x in place - no footage repeats.
HIT = [133.99, 136.45, 139.69]                                            # serve, forehand on the run, jumping forehand
SEG = [(133.10, 139.30, 1.0, 'P'), (139.30, 140.30, 0.4, 'Dslow'), (140.30, 143.20, 1.0, 'P'),
       (139.20, 140.40, 0.3, 'R')]                                            # R = labelled instant replay of the big forehand
SEG = [(a - O, b - O, r, k) for a, b, r, k in SEG]
PT = 142.0                                                                   # ball dead on her side, she walks in: point over
L = []; t = 0
for a, b, r, k in SEG:
    d = (b - a) / r; L.append(dict(s0=a, rate=r, t0=t, dur=d, k=k)); t += d
TOTAL = t; T_END = TOTAL
CONTACT_SRC = [x - O for x in HIT]
def v_of(src):
    for s in L[:3]:
        if s['s0'] - 1e-6 <= src <= s['s0'] + s['dur'] * s['rate'] + 1e-6: return s['t0'] + (src - s['s0']) / s['rate']
CONTACTS = [v_of(c) for c in CONTACT_SRC]
POPS = {CONTACTS[1]: 'ON THE RUN!', CONTACTS[2]: 'WHAT A SWING!'}
T_FULL = next(x['t0'] for x in L if x['k'] == 'P')
def seg_at(t): return next((s for s in L if s['t0'] <= t < s['t0'] + s['dur']), L[-1])
# ---- player track (largest person) -> smoothed box centre -------------------------------------------
TR = np.array([[r[0], r[1], r[2]] for r in json.load(open('m22/track.json')) if r[1] is not None])
def her(st, sig=0.3):
    w = np.exp(-((TR[:, 0] - st) / sig) ** 2); return float((TR[:, 1] * w).sum() / w.sum()), float((TR[:, 2] * w).sum() / w.sum())
from PIL import ImageFont as _IF
_EF = _IF.truetype('/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf', 109)
def emoji(ch, size):
    im = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(im).text((10, 10), ch, font=_EF, embedded_color=True)
    bb = im.getbbox(); im = im.crop(bb).resize((size, size), Image.LANCZOS)
    a = np.array(im); return cv2.cvtColor(a, cv2.COLOR_RGBA2BGRA)
STK = []                                                                     # (t0, t1, emoji, x, y, size)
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
WY = 500; CW0, CH0 = 2560, 1440; WW = 1080; WH = int(round(WW * CH0 / CW0))          # FULL camera width, 1080x608: both players always in view
LIME = (60, 240, 212)
T_BIG = None
def render(t):
    S = seg_at(t); u = t - S['t0']; st = S['s0'] + u * S['rate']
    img = soften(at(st) if S['rate'] < 1 else frame(round(st * FPS)))
    cx = SW / 2; cy = SH / 2; z = 1.0
    hx, hy = her(st)
    if S['k'] != 'R':                                    # zoom toward her around the jumping forehand, eased in and out
        kz = ease(1 - abs(st - (139.75 - O)) / 0.9)
        z = 1 + 0.35 * kz; cx = SW / 2 * (1 - kz) + hx * SW * kz; cy = SH / 2 * (1 - kz) + hy * SH * kz
    else:                                                # instant replay: tight on her
        z = 2.0; cx = hx * SW; cy = (hy - 0.05) * SH
    d = t - T_BIG
    if 0 <= d < 0.3 and S['k'] != 'R':                   # camera shake on the big swing
        a_ = 14 * (1 - d / 0.3); cx += a_ * math.sin(d * 90); cy += a_ * math.cos(d * 70)
    cw, ch = CW0 / z, CH0 / z
    x0 = int(min(max(cx - cw / 2, 0), SW - cw)); y0 = int(min(max(cy - ch / 2, 0), SH - ch))
    crop = img[y0:y0 + int(ch), x0:x0 + int(cw)]; win = cv2.resize(crop, (WW, WH), interpolation=cv2.INTER_AREA)
    if S['k'] == 'R':                                    # replay look: slight desaturate + vignette
        g = cv2.cvtColor(cv2.cvtColor(win, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); win = cv2.addWeighted(win, 0.75, g, 0.25, 0)
    bw = OH * SW // SH; bg = cv2.resize(cv2.GaussianBlur(cv2.resize(img, (SW // 10, SH // 10)), (0, 0), 4), (bw, OH))
    xo = (bw - OW) // 2; bg = (bg[:, xo:xo + OW] * 0.42).astype(np.uint8)
    bg[WY:WY + WH] = win
    col = LIME if S['k'] != 'R' else (60, 60, 230)
    cv2.line(bg, (0, WY - 3), (OW, WY - 3), col, 6); cv2.line(bg, (0, WY + WH + 2), (OW, WY + WH + 2), col, 6)
    cv2.rectangle(bg, (0, WY - 22), (OW, WY - 10), (40, 40, 40), -1)                       # progress bar
    cv2.rectangle(bg, (0, WY - 22), (int(OW * min(1, t / TOTAL)), WY - 10), LIME, -1)
    for c in CONTACTS:
        if 0 <= t - c < 0.1: bg = cv2.addWeighted(bg, 0.8, np.full_like(bg, 255), 0.2, 0)
    if 0 <= d < 0.12: bg = cv2.addWeighted(bg, 0.55, np.full_like(bg, 255), 0.45, 0)      # big white flash
    if S['k'] == 'Dslow': cv2.rectangle(bg, (4, WY - 10), (OW - 5, WY + WH + 9), LIME, 8)
    if S['k'] == 'R':
        cv2.rectangle(bg, (30, WY + 26), (300, WY + 96), (60, 60, 230), -1)
        cv2.putText(bg, 'REPLAY', (52, WY + 80), cv2.FONT_HERSHEY_DUPLEX, 1.6, (255, 255, 255), 3, cv2.LINE_AA)
    for t0, t1, em, x, y, sz in STK:                      # animated emoji stickers: bounce in, wobble, pop out
        if t0 <= t < t1:
            k = t - t0; sc = (1.25 * ease(k / 0.18) if k < 0.18 else 1.25 - 0.25 * ease((k - 0.18) / 0.15)) if k < 0.33 else 1.0
            if t1 - t < 0.15: sc *= (t1 - t) / 0.15
            sc *= 1 + 0.04 * math.sin(k * 12)
            S_ = max(8, int(sz * sc)); im = cv2.resize(EM[em], (S_, S_))
            yy = int(y - 6 * math.sin(k * 7)); paste(bg, im, x, yy)
    b = cv2.GaussianBlur(bg, (0, 0), 1.2); return cv2.addWeighted(bg, 1.2, b, -0.2, 0)
bug = cv2.imread(f'{US}/logo.png', cv2.IMREAD_UNCHANGED); bug = cv2.resize(bug, (96, int(96 * bug.shape[0] / bug.shape[1])))
def paste(dst, im, cx, cy):
    h, w = im.shape[:2]; x0, y0 = cx - w // 2, cy - h // 2; a = im[:, :, 3:4] / 255.0
    dst[y0:y0 + h, x0:x0 + w] = (dst[y0:y0 + h, x0:x0 + w] * (1 - a) + im[:, :, :3] * a).astype(np.uint8)
T_BIG = CONTACTS[2]; T_PT = v_of(PT - O); T_R = L[3]['t0']
EM = {e: emoji(e, 200) for e in ('👀', '💪', '🔥', '😳', '🎾', '🤯', '💯')}
STK += [(0.0, 2.2, '👀', 900, WY + 150, 170), (CONTACTS[0] - 0.05, CONTACTS[0] + 1.0, '🎾', 170, WY + 470, 140),
        (CONTACTS[1] - 0.05, CONTACTS[1] + 1.1, '💪', 900, WY + 160, 170),
        (T_BIG, T_BIG + 1.6, '🔥', 870, WY + 150, 200), (T_BIG + 0.35, T_BIG + 1.9, '😳', 180, WY + 160, 170),
        (T_BIG + 2.2, T_BIG + 3.4, '🤯', 900, WY + 160, 170),
        (T_R + 0.3, TOTAL, '🔥', 900, WY + 470, 170), (TOTAL - 2.0, TOTAL, '💯', 170, WY + 470, 170)]
VID = f'{WD}/video.mp4'
ff = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', VID], stdin=subprocess.PIPE)
for i in range(int(round(TOTAL * FPS))):
    img = render(i / FPS); paste(img, bug, 1018, WY + 58); ff.stdin.write(np.ascontiguousarray(img).tobytes())
ff.stdin.close(); ff.wait()
# ---- voices + captions ------------------------------------------------------------------------------
VO = {f[:-4]: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'm22/vo/{f}'], capture_output=True, text=True).stdout)
      for f in os.listdir('m22/vo') if f.endswith('.wav')}
WORDS = json.load(open('m22/vo/words.json'))
TXT = {'j0': "White top serving. Don't blink!", 'b1': "Comes right back!", 'b2': "Sets up… and…", 'b3': "WHAT a swing!",
       'j4': "Both feet off the ground!", 'b5': "And that's the point.", 'j5': "Watch it again.", 'b6': "Rate that swing, one to ten!"}
VO_AT = [('j0', 0.1), ('b1', 2.45), ('b2', 4.95), ('b3', T_BIG + 0.12), ('j4', T_BIG + 1.6), ('b5', T_PT + 0.4),
         ('j5', T_R + 0.65), ('b6', TOTAL - VO['b6'] - 0.06)]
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
    nxt = VO_AT[n + 1][1] if n + 1 < len(VO_AT) else TOTAL; t1 = min(t0 + VO[k] + 0.25, nxt - 0.02); y = 1420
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
T_M = 2.2; PY = 1240
slam(0.0, T_M, "DON'T", 345, 84, 0, 0); slam(0.0, T_M, f"{{\\1c{LIMEa}}}BLINK", 440, 110, 0, 0)          # frame-1 hook
slam(CONTACTS[1] - B / 2, CONTACTS[1] + 0.9, f"{{\\1c{LIMEa}}}ON THE RUN!", PY, 100, 120)
slam(T_BIG - 0.05, T_BIG + 1.5, f"WHAT A {{\\1c{LIMEa}}}SWING!", PY, 118, 120)
slam(T_PT, T_R, f"POINT {{\\1c{LIMEa}}}OVER.", PY, 110, 80)
slam(TOTAL - 2.4, TOTAL, f"RATE IT {{\\1c{LIMEa}}}1–10", PY, 118, 0)
ev.append(f"Dialogue: 2,{ts(T_M)},{ts(T_R)},Tag,,0,0,0,,{{\\an5\\pos({OW//2},420)\\fs46\\fad(120,80)}} WHITE TOP · ONE POINT ")
ev.append(f"Dialogue: 2,{ts(T_R)},{ts(TOTAL)},Pill,,0,0,0,,{{\\an5\\pos({OW//2},420)\\fs46\\fad(80,0)}} INSTANT REPLAY · COMMENT 1–10 ")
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
        fc.append(c + f",volume={0.55 if with_music else 1.5},apad,atrim=0:{s['dur']:.4f}[a{j}]"); ch.append(f'[a{j}]')
    fc.append(f"{''.join(ch)}concat=n={len(ch)}:v=0:a=1,acompressor=threshold=0.2:ratio=3:attack=5:release=120[court]"); k = 1; vl = []
    for key, t0 in VO_AT:
        ins += ['-i', f'm22/vo/{key}.wav']; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=2.3,adelay={int(t0*1000)}|{int(t0*1000)}[v{k}]"); vl.append(f'[v{k}]'); k += 1
    fc.append(f"{''.join(vl)}amix=inputs={len(vl)}:normalize=0,apad=whole_dur={TOTAL:.3f},asplit=3[vo][key][key2]")
    fx = [(f'{SFX}/pop.wav', a_ + 0.02, 0.28) for a_, *_ in STK] + [(f'{SFX}/pop.wav', CONTACTS[1] - B / 2, 0.25)]
    fx += [(f'{RX}/riser.wav', T_BIG - 1.6, 0.22), (f'{SFX}/boom.wav', T_BIG, 0.38), (f'{RX}/subdrop.wav', T_BIG, 0.28),
           (f'{SFX}/whoosh.wav', T_R - 0.1, 0.4), (f'{SFX}/whoosh.wav', T_BIG - 0.5, 0.3), (f'{SFX}/ding.wav', TOTAL - 2.4, 0.25),
           (f'{RX}/applause.wav', T_PT + 0.1, 0.14)]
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
    OUT = f'm22/out/UnitedSets-Short-22-dont-blink.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', MIX, '-vf', f"subtitles={WD}/text.ass:fontsdir={FONTS}", '-map', '0:v', '-map', '1:a',
                    '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', OUT], check=True)
    json.dump({'video': OUT, 'aspect': '9:16', 'width': OW, 'height': OH, 'fps': FPS, 'duration': TOTAL, 'target_duration': [12, 60],
               'shots': [{'t0': round(s['t0'], 3), 'd': round(s['dur'], 3), 'kind': 'clip', 'trans': 'flash' if s['k'] == 'Dslow' else 'whip' if s['k'] == 'M' else 'cut'} for s in L],
               'vo': [{'line': j + 1, 'at': round(t0, 3), 'dur': VO[key], 'file': os.path.abspath(f'm22/vo/{key}.wav')} for j, (key, t0) in enumerate(VO_AT)],
               'end_card': [TOTAL, TOTAL], 'ass': os.path.abspath(f'{WD}/text.ass'), 'safe_zone': {'top': 280, 'bottom': 1500, 'side': 60}, 'logo_until': TOTAL, 'surface': 'hard'},
              open(OUT.replace('.mp4', '.qc.json'), 'w'), indent=1)
    print('wrote', OUT, round(TOTAL, 2))
print('contacts (video s)', CONTACTS)
