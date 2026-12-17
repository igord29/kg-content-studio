# UnitedSets USTA Junior Team Tennis promo, video 3 of 3: "Team tennis in 30 seconds" Q&A (9:16).
# Jessica asks the questions parents ask, Brian answers. Same engine and look as videos 1 and 2.
# Working folder: src/, src2/, vo/ (q.wav, a.wav, words.py), sfx/, logo.png
# usage: python3.13 tt_promo_v3.py -> out/UnitedSets-TeamTennis-3-qa-30s.mp4 + .qc.json
import hashlib, inspect, json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor

OW, OH, FPS = 1080, 1920, 30
FONTS = '/home/user/kg-content-studio/assets/story/fonts'
SD, SEGD = 'shots', 'segs'
for d in (SD, SEGD, 'out', 'vo/lines'):
    os.makedirs(d, exist_ok=True)

def ff(args, **kw):
    subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-loglevel', 'error', '-y', *args], check=True, **kw)

def dims(src):
    s = subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                                 '-of', 'csv=p=0', src]).decode().strip().split(',')
    return int(s[0]), int(s[1])

def dur(src):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', src]).decode())

GRADE = ("eq=contrast=1.10:saturation=1.28:brightness=0.01:gamma=0.97,"
         "colorbalance=rs=0.03:gs=0.0:bs=-0.04:rm=0.02:bm=-0.02,"
         "vignette=angle=PI/5:mode=forward,unsharp=5:5:0.7:5:5:0.0")
# the event phone footage is blown out (white ceiling, white walls): pull the highlights down first
GRADE_OWN = "curves=all='0/0 0.25/0.22 0.6/0.55 0.85/0.74 1/0.86'," + GRADE

# ---- voice: questions (Jessica, take 1) and answers (Brian, take 2), interleaved --------------------
sys.path.insert(0, 'vo'); from words import W1, W2  # noqa: E402
TAKES = {1: (W1, 'vo/q.wav'), 2: (W2, 'vo/a.wav')}
LINES = [('q1', 1, 0.00, 2.12), ('a1', 2, 0.00, 3.83), ('q2', 1, 2.12, 3.38), ('a2', 2, 3.83, 10.70),
         ('q3', 1, 3.38, 4.80), ('a3', 2, 10.70, 14.58), ('q4', 1, 4.80, 6.05), ('a4', 2, 14.58, 15.80),
         ('q5', 1, 6.05, 7.44), ('a5', 2, 15.80, 17.39), ('a6', 2, 17.39, 19.76)]
GAP = dict(q1=0.10, a1=0.10, q2=0.15, a2=0.08, q3=0.15, a3=0.08, q4=0.15, a4=0.08, q5=0.15, a5=0.10, a6=0.12)
SCALE = 1.0
NAT = []
TL, t = {}, 0.0
for key, take, a, b in LINES:
    t += GAP[key] * SCALE
    words = [(w, s - a, e - a) for (w, s, e) in TAKES[take][0] if s >= a - 0.01 and s < b]
    TL[key] = dict(t=round(t, 3), d=round(b - a, 3), take=take, a=a, b=b, words=words)
    t += b - a
VO_END = t
TOTAL = round(VO_END + 1.15, 3)

def L(key, off=0.0):
    return round(TL[key]['t'] + off, 3)

def W(key, word_idx, off=0.0):
    """Global time a word of a line starts."""
    return round(TL[key]['t'] + TL[key]['words'][word_idx][1] + off, 3)

for key, take, a, b in LINES:
    out = f'vo/lines/{key}.wav'
    if not os.path.exists(out):
        ff(['-ss', f'{a}', '-to', f'{b}', '-i', TAKES[take][1],
            '-af', 'afade=t=in:d=0.01,areverse,afade=t=in:d=0.04,areverse', '-ar', '48000', '-ac', '1', out])

# ---- shots -----------------------------------------------------------------------------------------
# clip: src, inp, cx/cy, h, z, own=True for the team's own footage; framed: a team photo shown whole on its own blurred copy
OWN6593, OWN6596 = 'src/m6593.mp4', 'src/m6596.mp4'
S = [
    dict(n='q1', at=0.0, k='clip', src='src/m6599.mp4', inp=0.0, cx=0.5, cy=0.5, h=0.75, z=1.12, own=True, tr=('fadewhite', 0.14)),  # the whole team, question on top
    dict(n='a1a', at=L('a1', -0.08), k='framed', img='src/p3859.jpg', ang=-2, own=True, tr=('cut', 0)),
    dict(n='a1b', at=W('a1', 5, -0.05), k='clip', src='src/m6601.mp4', inp=3.8, cx=0.5, cy=0.5, h=0.85, z=1.10, own=True, tr=('zoomin', 0.20)),
    dict(n='q2', at=L('q2', -0.08), k='card', bg=('src/m6599.mp4', 4.0), tr=('slideup', 0.20)),
    dict(n='a2a', at=L('a2', -0.08), k='framed', img='src/p3853.jpg', ang=2, fy=760, fh=680, cap_y=None, own=True, tr=('cut', 0)),
    dict(n='a2b', at=W('a2', 4, -0.05), k='card', bg=('src/m6597.mp4', 3.0), tr=('circleopen', 0.25)),
    dict(n='a2c', at=W('a2', 11, -0.05), k='card', bg=('src/m6597.mp4', 6.0), tr=('cut', 0)),
    dict(n='q3', at=L('q3', -0.08), k='card', bg=('src/m6601.mp4', 1.0), tr=('slideup', 0.20)),
    dict(n='a3a', at=L('a3', -0.08), k='card', bg=('src/m6593.mp4', 2.6), tr=('fadewhite', 0.14)),
    dict(n='a3b', at=W('a3', 4, -0.05), k='clip', src='src2/m2309.mp4', inp=1.5, cx=0.6, cy=0.42, h=0.8, z=1.08, cap_y=1400, own=True, tr=('zoomin', 0.20)),
    dict(n='q4', at=L('q4', -0.08), k='card', bg=('src2/m1814.mp4', 0.3), tr=('slideup', 0.20)),
    dict(n='a4', at=L('a4', -0.08), k='clip', src='src2/m1814.mp4', inp=1.0, cx=0.5, cy=0.5, h=1.0, z=1.06, own=True, tr=('cut', 0)),  # the team walks out
    dict(n='q5', at=L('q5', -0.08), k='card', bg=('src/m6599.mp4', 6.0), tr=('slideup', 0.20)),
    dict(n='spots', at=L('a5', -0.08), k='card', bg=('src/m6593.mp4', 1.0), tr=('zoomin', 0.25)),
    dict(n='end', at=L('a6', -0.10), k='card', bg=('src/m6601.mp4', 5.0), tr=('cut', 0)),
]
SI = {s['n']: k for k, s in enumerate(S)}
def SH(name): return S[SI[name]]
for s in S:
    s['at'] = round(s['at'], 3)
    if s['k'] == 'framed' and s.get('cap_y', 0) is not None: s.setdefault('cap_y', 1400)
for k in range(len(S)):
    S[k]['d'] = round((S[k + 1]['at'] if k + 1 < len(S) else TOTAL) - S[k]['at'], 3)
    assert S[k]['d'] > 0.3, (k, S[k])
    if S[k]['n'] != 'end':
        assert S[k]['d'] <= 3.5, ('shot too long', k, S[k]['d'])
TAIL = 0.4  # every shot rendered this much longer so transitions have frames to eat

def build_clip(i, s):
    src = s['src']
    W_, H_ = dims(src)
    pre = 'transpose=1,' if s.get('rot') else ''
    if s.get('rot'):
        W_, H_ = H_, W_
    ch = int(H_ * s['h']) // 2 * 2; cw = int(ch * 9 / 16) // 2 * 2
    if cw > W_: cw = W_ // 2 * 2; ch = int(cw * 16 / 9) // 2 * 2
    x = max(0, min(W_ - cw, int(s['cx'] * W_ - cw / 2)))
    y = max(0, min(H_ - ch, int(s['cy'] * H_ - ch / 2)))
    d = s['d'] + TAIL
    n = int(round(d * FPS))
    z = s['z']
    sp = s.get('speed', 1.0)
    if sp != 1.0:
        pre += f"setpts=PTS/{sp},"
    vf = (f"{pre}fps={FPS},crop={cw}:{ch}:{x}:{y},scale={OW*3//2}:{OH*3//2}:flags=lanczos,"
          f"zoompan=z='1+({z}-1)*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={OW}x{OH}:fps={FPS},"
          f"{GRADE_OWN if s.get('own') else GRADE},format=yuv420p")
    ff(['-ss', str(s['inp']), '-t', f'{d * sp + 0.1:.3f}', '-i', src, '-vf', vf, '-frames:v', str(n), '-an',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', f'{SD}/shot_{i:02d}.mp4'])

def build_still(i, s):
    """Licensed still with a push-in (Ken Burns); never static."""
    d = s['d'] + TAIL
    n = int(round(d * FPS))
    W_, H_ = dims(s['img'])
    ch = H_; cw = int(H_ * 9 / 16) // 2 * 2
    if cw > W_: cw = W_ // 2 * 2; ch = int(cw * 16 / 9) // 2 * 2
    x = max(0, min(W_ - cw, int(s.get('cx', 0.5) * W_ - cw / 2)))
    y = (H_ - ch) // 2
    vf = (f"crop={cw}:{ch}:{x}:{y},scale={OW*3//2}:{OH*3//2}:flags=lanczos,"
          f"zoompan=z='1.02+0.13*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={OW}x{OH}:fps={FPS},"
          f"eq=contrast=1.06:saturation=1.12,vignette=angle=PI/5,format=yuv420p")
    ff(['-loop', '1', '-t', f'{d:.3f}', '-i', s['img'], '-vf', vf, '-frames:v', str(n), '-r', str(FPS),
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', f'{SD}/shot_{i:02d}.mp4'])

def build_card(i, s):
    """Blurred, moving event footage under a deep teal wash (logo colour 014A62) with a breathing vignette."""
    d = s['d'] + TAIL
    n = int(round(d * FPS))
    src, inp = s['bg']
    vf = (f"fps={FPS},scale={OW}:{OH}:force_original_aspect_ratio=increase,crop={OW}:{OH},"
          f"gblur=sigma=28,eq=brightness=-0.18:saturation=0.6,colorbalance=bs=0.10:gs=0.04:rs=-0.08,"
          f"scale={OW*5//4}:{OH*5//4},zoompan=z='1+0.16*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={OW}x{OH}:fps={FPS},"
          f"drawbox=x=0:y=0:w=iw:h=ih:color=0x014A62@0.62:t=fill,vignette=angle='PI/4+0.12*sin(2*PI*t/1.6)':eval=frame,format=yuv420p")
    # loop the source so a short clip still fills a long card
    ff(['-stream_loop', '-1', '-ss', str(inp), '-i', src, '-vf', vf, '-t', f'{d:.3f}', '-r', str(FPS), '-an',
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', f'{SD}/shot_{i:02d}.mp4'])

FW, FH, FY = 960, 900, 840   # framed photo box and its centre line

def build_framed(i, s):
    """A whole team photo (no faces cropped): white-bordered print on a blurred, darkened copy of itself,
    dropping in with a small tilt, then a slow push-in."""
    d = s['d'] + TAIL
    n = int(round(d * FPS))
    W_, H_ = dims(s['img'])
    fy, fh = s.get('fy', FY), s.get('fh', FH)
    sc = min(FW / W_, fh / H_); pw, ph = int(W_ * sc) // 2 * 2, int(H_ * sc) // 2 * 2
    ang = s.get('ang', 0)
    C = 1.5   # supersample, so the push-in stays sharp
    fc = (f"[0:v]scale={int(OW*C)}:{int(OH*C)}:force_original_aspect_ratio=increase,crop={int(OW*C)}:{int(OH*C)},gblur=sigma=40,"
          f"eq=brightness=-0.20:saturation=0.7,drawbox=x=0:y=0:w=iw:h=ih:color=0x014A62@0.45:t=fill[bg];"
          f"[1:v]scale={int(pw*C)}:{int(ph*C)},eq=contrast=1.06:saturation=1.10,pad=iw+{int(28*C)}:ih+{int(28*C)}:{int(14*C)}:{int(14*C)}:color=white,"
          f"format=rgba,rotate={ang}*PI/180:c=none:ow=rotw({ang}*PI/180):oh=roth({ang}*PI/180)[fg];"
          f"[bg][fg]overlay=x=(W-w)/2:y='{int(fy*C)}-h/2-{int(140*C)}*max(0,1-t/0.16)':shortest=1,"
          f"zoompan=z='1+0.07*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={OW}x{OH}:fps={FPS},"
          f"vignette=angle=PI/5,format=yuv420p[out]")
    ff(['-loop', '1', '-t', f'{d:.3f}', '-i', s['img'], '-loop', '1', '-t', f'{d:.3f}', '-i', s['img'],
        '-filter_complex', fc, '-map', '[out]', '-frames:v', str(n), '-r', str(FPS),
        '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '14', f'{SD}/shot_{i:02d}.mp4'])

def build(i):
    s = S[i]
    fn = {'clip': build_clip, 'card': build_card, 'still': build_still, 'framed': build_framed}[s['k']]
    key = hashlib.sha1((json.dumps(s, sort_keys=True, default=str) + inspect.getsource(fn) + GRADE + GRADE_OWN + str(TAIL)).encode()).hexdigest()
    kf, out = f'{SD}/shot_{i:02d}.key', f'{SD}/shot_{i:02d}.mp4'
    if os.path.exists(out) and os.path.exists(kf) and open(kf).read() == key:
        return i
    fn(i, s)
    open(kf, 'w').write(key)
    return i

with ThreadPoolExecutor(3) as ex:
    for i in ex.map(build, range(len(S))):
        pass
print('shots ok', len(S), 'total', TOTAL, flush=True)

# ---- overlays ---------------------------------------------------------------------------------------
def ts(x):
    x = max(0, x); h = int(x // 3600); m = int(x % 3600 // 60); sec = x % 60
    return f"{h}:{m:02d}:{sec:05.2f}"

LIME, TEAL, WHITE = '&H3CF0D4&', '&H624A01&', '&HFFFFFF&'   # ASS colours are BGR
cx = OW // 2
ev = []
POP = r"{\fscx135\fscy135\t(0,130,\fscx100\fscy100)\fad(40,110)}"

def slam(t0, t1, text, size, y, color=WHITE, layer=1):
    ev.append(f"Dialogue: {layer},{ts(t0)},{ts(t1)},Slam,,0,0,0,,{{\\an5\\pos({cx},{y})\\fs{size}\\1c{color}}}{POP}{text}")

def line(t0, t1, text, size, y, color=WHITE, style='Slam', fade=(80, 120), layer=1):
    ev.append(f"Dialogue: {layer},{ts(t0)},{ts(t1)},{style},,0,0,0,,{{\\an5\\pos({cx},{y})\\fs{size}\\1c{color}\\fad({fade[0]},{fade[1]})}}{text}")

def box(t0, t1, text, y, size=64, style='Bar', delay_ms=0):
    """A bar that slides in from the left."""
    ev.append(f"Dialogue: 2,{ts(t0)},{ts(t1)},{style},,0,0,0,,{{\\an5\\move({cx-260},{y},{cx},{y},0,160)\\fs{size}\\fad(60,100)}}{text}")

Lc = r"{\1c" + LIME + "}"; Wc = r"{\1c" + WHITE + "}"
shot_at = [s['at'] for s in S]
def shot_end(i): return S[i]['at'] + S[i]['d']
idx = {id(s): k for k, s in enumerate(S)}

# --- word-by-word captions (the active word turns lime), chunks of up to 3 words
CAP_Y, CAP_FS = 1240, 92
def cap_y(t_):
    for s in S:
        if s['at'] <= t_ < s['at'] + s['d']: return s.get('cap_y') or CAP_Y
    return CAP_Y
NO_CAP = {'q1', 'q2', 'q3', 'q4', 'q5', 'a2', 'a3', 'a4', 'a5', 'a6'}   # questions and facts are carried by on-screen titles               # those lines are carried by a card or the ages title
NO_CAP_WORDS = {'a3': range(0, 4)}   # "At VIP Country Club," is on the venue card             # "and spots are limited" is on the spots card
KEY = {'SOLO', 'AGAIN.', 'TEAM.', 'POINT', 'MATCH', 'TEAMMATES', 'CHEERING', 'COACHING.', 'MATCHES,', 'FRIENDS.',
       'CONFIDENCE.', 'MATCH-TOUGH.', 'RIGHT.', 'SPOT', 'SPRING.', 'YOURSELF.'}
_starts = [TL[k_]['t'] + TL[k_]['words'][0][1] for k_, *_ in LINES]
NEXT_LINE = {LINES[j][0]: _starts[j + 1] for j in range(len(LINES) - 1)}
for key, *_ in LINES:
    if key in NO_CAP: continue
    tl = TL[key]
    ws = [(w.upper(), tl['t'] + s0, tl['t'] + e0) for j, (w, s0, e0) in enumerate(tl['words']) if j not in NO_CAP_WORDS.get(key, ())]
    chunks, cur = [], []
    for w in ws:
        cur.append(w)
        if len(cur) == 3 or w[0][-1] in ',.?':
            chunks.append(cur); cur = []
    if cur: chunks.append(cur)
    for ci, ch in enumerate(chunks):
        c_end = chunks[ci + 1][0][1] - 0.06 if ci + 1 < len(chunks) else min(ch[-1][2] + 0.30, NEXT_LINE.get(key, 1e9) - 0.06)   # never two chunks on screen
        for k_, sh in enumerate(S[:-1]):   # never carry a caption onto a full-screen card
            if sh['at'] <= ch[0][1] < sh['at'] + sh['d'] and S[k_ + 1]['k'] == 'card':
                c_end = min(c_end, sh['at'] + sh['d'])
        for wi, (w, s0, e0) in enumerate(ch):
            w_end = ch[wi + 1][1] if wi + 1 < len(ch) else c_end
            txt = ' '.join((r"{\1c" + LIME + r"\fscx112\fscy112}" + x + r"{\1c" + WHITE + r"\fscx100\fscy100}") if k == wi else x
                           for k, (x, _, _) in enumerate(ch))
            pop = r"{\fscx128\fscy128\t(0,110,\fscx100\fscy100)}" if wi == 0 else ''
            fs = CAP_FS + 18 if key == 'a' else CAP_FS
            ev.append(f"Dialogue: 3,{ts(s0 if wi else s0 - 0.04)},{ts(w_end)},Cap,,0,0,0,,{{\\an5\\pos({cx},{cap_y(s0)})\\fs{fs}}}{pop}{txt}")

# --- questions: a "Q" chip, a big faint "?" and the question, popping in word by word
QPOS = {'q1': 560, 'q2': 900, 'q3': 900, 'q4': 900, 'q5': 900}
QTXT = {'q1': ['WHAT IS', 'JUNIOR TEAM', 'TENNIS?'], 'q2': ['WHO CAN', 'JOIN?'], 'q3': ['WHERE ARE', 'THE MATCHES?'],
        'q4': ['WHEN DOES', 'IT START?'], 'q5': ['HOW DO', 'WE JOIN?']}
for qk, rows in QTXT.items():
    sh = SH(qk); q0, q1_ = sh['at'], sh['at'] + sh['d']
    y = QPOS[qk]
    if qk != 'q1':
        ev.append(f"Dialogue: 1,{ts(q0+0.02)},{ts(q1_)},Slam,,0,0,0,,{{\\an5\\pos({cx},{y-230})\\fs{300}\\1c{LIME}\\fad(80,80)}}"
                  r"{\fscx150\fscy150\t(0,200,\fscx100\fscy100)}?")
    words = TL[qk]['words']
    for r, txt in enumerate(rows):
        t_on = TL[qk]['t'] + words[min(len(words) - 1, [0, 2, 4][r] if qk == 'q1' else [0, 2][r])][1] - 0.04
        slam(max(q0 + 0.02, t_on), q1_, (Lc + txt) if r == len(rows) - 1 else txt, 120 if qk == 'q1' else 130, y + r * 135)

# --- answers on cards
a0, a1_ = SH('a2a')['at'], SH('a2b')['at']
line(a0 + 0.08, a1_, 'AGES', 80, 1255)
ev.append(f"Dialogue: 2,{ts(W('a2', 1))},{ts(a1_)},Slam,,0,0,0,,{{\\an5\\pos({cx},1375)\\fs{180}\\1c{LIME}}}"
          r"{\fscx170\fscy170\t(0,160,\fscx100\fscy100)\fad(0,100)}8–18")
u0, u2 = SH('a2b')['at'], SH('a2c')['at'] + SH('a2c')['d']
slam(W('a2', 5), u2, f'3 {Lc}UTR LEVELS', 140, 640)
for k, (lab, wi) in enumerate([('UTR 1–3', 8), ('UTR 3–5', 11), ('UTR 5–8', 15)]):
    box(W('a2', wi), u2, f' {lab} ', 940 + 190 * k, 110)

v0 = SH('a3a')['at']; v1 = v0 + SH('a3a')['d']
PIN = (r"{\an7\p1\1c" + LIME + r"\3c&H101010&\bord4\shad6}"
       r"m 0 -70 b 39 -70 70 -39 70 0 b 70 45 22 75 0 130 b -22 75 -70 45 -70 0 b -70 -39 -39 -70 0 -70 "
       r"m 0 -28 b -16 -28 -28 -16 -28 0 b -28 16 -16 28 0 28 b 16 28 28 16 28 0 b 28 -16 16 -28 0 -28{\p0}")
ev.append(f"Dialogue: 2,{ts(v0+0.10)},{ts(v1)},Slam,,0,0,0,,{{\\move({cx},{560},{cx},{700},0,180)\\fad(60,100)}}" + PIN)
line(v0 + 0.10, v1, 'MATCH PLAY AT', 70, 960)
slam(W('a3', 1), v1, 'VIP', 230, 1130, LIME)
slam(W('a3', 2), v1, 'COUNTRY CLUB', 120, 1300)
m0 = SH('a3b')['at']; m1 = m0 + SH('a3b')['d']
line(m0 + 0.08, m1, 'AND AT', 80, 560)
slam(W('a3', 6), m1, f'{Lc}MEMBER CLUB', 130, 690)
slam(W('a3', 8), m1, 'ORGANIZATIONS', 100, 815)

sp0 = SH('a4')['at']; sp1 = sp0 + SH('a4')['d']
slam(W('a4', 0), sp1, f'THIS {Lc}SPRING', 150, 600)

s0_ = SH('spots')['at']; s1_ = s0_ + SH('spots')['d']
line(s0_ + 0.05, s1_, 'SPRING SEASON', 80, 760, LIME)
slam(W('a5', 0), s1_, 'SPOTS', 220, 970)
slam(W('a5', 2), s1_, 'LIMITED', 200, 1190, LIME)

e0 = SH('end')['at']
line(e0 + 0.25, TOTAL, 'JOIN THE', 90, 960)
slam(W('a6', 2), TOTAL, 'WAITLIST', 140, 1080, LIME)
line(e0 + 0.9, TOTAL, 'USTA JUNIOR TEAM TENNIS · AGES 8–18', 50, 1195)
line(e0 + 1.0, TOTAL, 'SPRING SEASON · SPOTS LIMITED', 50, 1260)
line(e0 + 1.1, TOTAL, 'unitedsets.com', 60, 1340, WHITE, style='Url')
ev.append(f"Dialogue: 2,{ts(W('a6', 3))},{ts(TOTAL)},Pill,,0,0,0,,{{\\an5\\pos({cx},1432)\\fs{64}\\fad(120,0)}}"
          r"{\fscx130\fscy130\t(0,140,\fscx100\fscy100)} LINK IN BIO ")

# "real players" tag beside the logo, only while event footage is on screen
for k, s in enumerate(S):
    if s.get('own'):
        ev.append(f"Dialogue: 0,{ts(s['at'] + 0.05)},{ts(shot_end(k))},Bug,,0,0,0,,{{\\an4\\pos({60+150+18},{290+75})\\fs{36}\\fad(120,100)}} REAL UNITEDSETS PLAYERS ")

ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {OW}
PlayResY: {OH}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Slam,Montserrat ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,1,0,1,4,7,5,60,60,0,1
Style: Cap,Montserrat ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,1,0,1,6,5,5,60,60,0,1
Style: Url,Montserrat ExtraBold,58,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,1,0,1,3,4,5,60,60,0,1
Style: Bar,Montserrat ExtraBold,64,&H00FFFFFF,&H00FFFFFF,&H00624A01,&H00624A01,0,0,0,0,100,100,3,0,3,26,0,5,60,60,0,1
Style: Pill,Montserrat ExtraBold,60,&H00624A01,&H00624A01,&H003CF0D4,&H003CF0D4,0,0,0,0,100,100,3,0,3,20,0,5,60,60,0,1
Style: Bug,Montserrat ExtraBold,32,&H00FFFFFF,&H00FFFFFF,&H00624A01,&H00624A01,0,0,0,0,100,100,2,0,3,12,0,4,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n'
ass = ass.replace('\\an5\\pos', '\\fax-0.12\\an5\\pos')   # forward slant reads as "sport"
open('promo.ass', 'w').write(ass)

# ---- audio ------------------------------------------------------------------------------------------
def at(name): return SH(name)['at']
SFX = [('pop', 0.10, 0.7)] + [('pop', at(q) + 0.12, 0.6) for q in ('q2', 'q3', 'q4', 'q5')] + [
       ('shutter-modern', at('a1a') + 0.10, 0.6), ('shutter-modern', at('a2a') + 0.10, 0.6), ('boom', W('a2', 1), 0.7)] + \
      [('pop', W('a2', wi), 0.7) for wi in (8, 11, 15)] + [
       ('boom', W('a3', 1), 0.7), ('boom', W('a3', 6), 0.6), ('boom', W('a4', 0), 0.6),
       ('boom', W('a5', 0), 0.7), ('boom', W('a5', 2), 0.8),
       ('boom', e0 + 0.05, 0.9), ('ding', W('a6', 3), 0.6)]   # hits sit on words; nothing in the gaps between lines

ins, fca, labels = [], [], []
for k, (key, *_r) in enumerate(LINES):
    ins += ['-i', f'vo/lines/{key}.wav']
    fca.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(TL[key]['t']*1000)}:all=1[vo{k}]"); labels.append(f'[vo{k}]')
# the team's own chants (none in this video)
for name, src_, a_, d_, t_ in NAT:
    ff(['-ss', f'{a_}', '-t', f'{d_}', '-i', src_, '-vn', '-af', 'afade=t=in:d=0.03,areverse,afade=t=in:d=0.45,areverse', '-ar', '48000', '-ac', '1', f'vo/lines/{name}.wav'])
    k = len(labels)
    ins += ['-i', f'vo/lines/{name}.wav']
    fca.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-3,adelay={int(t_*1000)}:all=1[n{k}]"); labels.append(f'[n{k}]')
for j, (name, at, vol) in enumerate(SFX):
    n = len(LINES) + len(NAT) + j
    ins += ['-i', f'sfx/{name}.wav']
    fca.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol*0.40},adelay={int(max(0,at)*1000)}:all=1[s{j}]"); labels.append(f'[s{j}]')
fca.append(''.join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,apad,atrim=duration={TOTAL},alimiter=limit=0.85[aout]")
ff([*ins, '-filter_complex', ';'.join(fca), '-map', '[aout]', '-ar', '48000', '-ac', '2', 'raw.wav'])
meas = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', 'raw.wav', '-af', 'loudnorm=I=-14:TP=-2:LRA=11:print_format=json',
                       '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
ff(['-i', 'raw.wav', '-af', f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
    f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
    '-ar', '48000', '-ac', '2', 'mix.wav'])

# ---- composite: sections split at hard cuts, cached by content ---------------------------------------
BIG_ON = [(e0 + 0.05, TOTAL)]   # big logo on the brand card and the end card
big_en = '+'.join(f"between(t,{a:.2f},{b:.2f})" for a, b in BIG_ON)
OVL = [
    f"[L1]scale=-1:150,format=rgba[lg]",
    f"[L2]scale=-1:500,format=rgba[bl]",
    f"[base][lg]overlay=60:290:enable='not({big_en})*lt(t,{e0:.2f})'[a]",
    f"[a][bl]overlay=x=(W-w)/2:y='{e0+0.05:.2f}*0+if(lt(t,{e0:.2f}),430,330)-60*max(0,1-(t-if(lt(t,{e0:.2f}),{e0+0.05:.2f},{e0+0.05:.2f}))/0.3)':enable='{big_en}'[b]",
    f"[b]subtitles=SECASS:fontsdir={FONTS},format=yuv420p[ov]",
]
IMG = ['logo.png', 'logo.png']

groups, g = [], [0]
for k in range(len(S) - 1):
    tp, du = S[k]['tr']
    if tp != 'cut' and du > 0.05: g.append(k + 1)
    else: groups.append(g); g = [k + 1]
groups.append(g)

def tsec(x):
    h, mm, sec = x.split(':'); return int(h) * 3600 + int(mm) * 60 + float(sec)
ass_head = ass[:ass.index('[Events]')]
ass_lines = [l for l in ass.splitlines() if l.startswith('Dialogue:')]

def section(g):
    A = S[g[0]]['at']; E = S[g[-1]]['at'] + S[g[-1]]['d']; du_ = round(E - A, 3)
    mine = [l for l in ass_lines if tsec(l.split(',')[1]) < E and tsec(l.split(',')[2]) > A]
    shot_keys = ''.join(open(f'{SD}/shot_{i:02d}.key').read() for i in g)
    key = hashlib.sha1((shot_keys + json.dumps([S[i]['tr'] for i in g]) + f'{A}{E}' + ''.join(OVL) + ass_head + '\n'.join(mine)).encode()).hexdigest()[:16]
    out = f'{SEGD}/{key}.mp4'
    if os.path.exists(out):
        return out, False
    sass = f'{SEGD}/{key}.ass'
    open(sass, 'w').write(ass_head + '[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n' + '\n'.join(mine) + '\n')
    inputs, fc = [], []
    for j, i in enumerate(g):
        inputs += ['-i', f'{SD}/shot_{i:02d}.mp4']
        fc.append(f"[{j}:v]settb=1/{FPS},setpts=PTS-STARTPTS,fps={FPS},format=yuv420p,tpad=stop_mode=clone:stop_duration=1[v{j}]")
    cur, cum = 'v0', 0.0
    for j in range(len(g) - 1):
        cum += S[g[j]]['d']
        tp, du = S[g[j]]['tr']
        fc.append(f"[{cur}][v{j+1}]xfade=transition={tp}:duration={du:.4f}:offset={cum - du / 2:.4f}[x{j}]")
        cur = f'x{j}'
    fc.append(f"[{cur}]trim=duration={du_:.4f},setpts=PTS-STARTPTS+{A}/TB[base]")
    n = len(g)
    for img in IMG:
        inputs += ['-loop', '1', '-i', img]
    fc += [x.replace('[L1]', f'[{n}:v]').replace('[L2]', f'[{n+1}:v]').replace('SECASS', sass) for x in OVL]
    fc.append("[ov]setpts=PTS-STARTPTS[vout]")
    ff([*inputs, '-filter_complex', ';'.join(fc), '-map', '[vout]', '-frames:v', str(int(round(du_ * FPS))), '-r', str(FPS),
        '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p', '-an', out])
    return out, True

with ThreadPoolExecutor(3) as ex:
    res = list(ex.map(section, groups))
print('sections:', ' '.join(('NEW' if new else 'cached') for _, new in res), flush=True)
out = 'out/UnitedSets-TeamTennis-3-qa-30s.mp4'
open(f'{SEGD}/list.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p, _ in res))
ff(['-f', 'concat', '-safe', '0', '-i', f'{SEGD}/list.txt', '-i', 'mix.wav', '-map', '0:v', '-map', '1:a',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL:.3f}', '-movflags', '+faststart', out])
print('wrote', out, TOTAL)

json.dump({
    'video': out, 'aspect': '9:16', 'width': OW, 'height': OH, 'fps': FPS, 'duration': TOTAL,
    'target_duration': [28, 31],
    'shots': [{'t0': x['at'], 'd': x['d'], 'kind': x['k'], 'trans': x['tr'][0]} for x in S],
    'vo': [{'line': nm, 'at': round(t_, 3), 'dur': d_, 'file': f'vo/lines/{nm}.wav'} for nm, _s, _a, d_, t_ in NAT[:1]] +
          [{'line': key, 'at': TL[key]['t'], 'dur': TL[key]['d'], 'file': f'vo/lines/{key}.wav'} for key, *_ in LINES] +
          [{'line': nm, 'at': round(t_, 3), 'dur': d_, 'file': f'vo/lines/{nm}.wav'} for nm, _s, _a, d_, t_ in NAT[1:]],
    'end_card': [e0, TOTAL],
    'ass': os.path.abspath('promo.ass'),
    'safe_zone': {'top': 280, 'bottom': 1500, 'side': 60},
    'logo_until': e0,
    'surface': 'hard',
}, open(out.replace('.mp4', '.qc.json'), 'w'), indent=1)
