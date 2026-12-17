# UnitedSets USTA Junior Team Tennis promo, video 1 of 3, 30 s cut: "Tennis is a team sport now" (9:16).
# The client asked for 30 s ("more condensed"). Same engine as tt_promo_v1.py (60 s), rebuilt entirely on the
# team's own photos and clips (no stock).
# Working folder: src/ (Nov 11 clips, m*.mp4), src2/ ("Additional team photos": m1814/m1817/m2309.mp4, p*.jpg),
#   sv/ (stock), vo/ (vo30.wav + words.py), sfx/, logo.png
# usage: python3.13 tt_promo_v1_30.py -> out/UnitedSets-TeamTennis-1-team-sport-30s.mp4 + .qc.json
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

# ---- voice: one ElevenLabs take (Jessica), cut into lines at the pauses ----------------------------
sys.path.insert(0, 'vo'); from words import W1, W2, W3  # noqa: E402
TAKES = {1: (W1, 'vo/vo30.wav'), 2: (W2, 'vo/vip.wav'), 3: (W3, 'vo/wait.wav')}   # take 2: the venue line, re-recorded with member clubs
LINES = [('c', 1, 3.21, 7.40), ('d', 1, 7.40, 8.78), ('e', 1, 8.78, 10.70),
         ('f', 1, 10.70, 11.99), ('h', 2, 0.00, 4.72), ('i', 1, 15.76, 19.19),
         ('j', 1, 19.19, 22.45), ('k', 3, 0.00, 2.56)]   # take 3: "Join the waitlist. Link in bio."
# the video opens on the team's own chant (6599, ~2.7 s of real sound) and the UnitedSets chant (6601) plays
# between "spots are limited" and the call to action, so those two gaps hold the chants
OPEN_CHANT = ('src/m6599.mp4', 2.45, 3.50)     # "1, 2, 3, team tennis!" and the cheer dying away under the first line
END_CHANT = ('src/m6601.mp4', 8.05, 2.55)      # "1, 2, 3... UnitedSets!"
GAP = dict(c=3.00, d=0.27, e=0.06, f=0.27, h=0.20, i=0.27, j=0.25, k=END_CHANT[2] + 0.15)
SCALE = 1.0
TL, t = {}, 0.0
for key, take, a, b in LINES:
    t += GAP[key] * SCALE
    words = [(w, s - a, e - a) for (w, s, e) in TAKES[take][0] if s >= a - 0.01 and s < b]
    TL[key] = dict(t=round(t, 3), d=round(b - a, 3), take=take, a=a, b=b, words=words)
    t += b - a
VO_END = t
TOTAL = round(VO_END + 1.20, 3)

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
WALK, PIZZA = 'src2/m1814.mp4', 'src2/m1817.mp4'
S = [
    dict(n='open', at=0.0, k='clip', src=OPEN_CHANT[0], inp=OPEN_CHANT[1], cx=0.5, cy=0.5, h=0.72, z=1.10, own=True, tr=('zoomin', 0.20)),  # the team chants "team tennis!"
    dict(n='usta', at=L('c', -0.12), k='card', bg=('src/m6599.mp4', 6.0), tr=('slideup', 0.20)),
    dict(n='brand', at=W('c', 6), k='card', bg=(PIZZA, 3.0), tr=('circleopen', 0.25)),
    dict(n='walk', at=L('d', -0.10), k='clip', src=WALK, inp=0.85, cx=0.5, cy=0.5, h=1.0, z=1.06, own=True, tr=('cut', 0)),  # the team walks out
    dict(n='backs', at=L('e', -0.05), k='framed', img='src2/p1767.jpg', ang=-2, fy=880, fh=840, own=True, tr=('slideleft', 0.18)),
    dict(n='coach', at=L('f', -0.10), k='framed', img='src2/p3289.jpg', ang=2, own=True, tr=('cut', 0)),
    dict(n='vip', at=L('h', -0.12), k='card', bg=(OWN6593, 2.6), tr=('fadewhite', 0.14)),
    dict(n='member', at=W('h', 6, -0.05), k='clip', src='src2/m2309.mp4', inp=1.9, cx=0.5, cy=0.42, h=0.85, z=1.08, own=True, tr=('zoomin', 0.20)),  # the team at a club, USTA backdrop
    dict(n='age_a', at=L('i', -0.10), k='framed', img='src2/p7442.jpg', ang=-2, fy=790, fh=740, cap_y=None, own=True, tr=('cut', 0)),
    dict(n='age_b', at=W('i', 2, -0.05), k='framed', img='src2/p2350.jpg', ang=2, fy=790, fh=740, cap_y=None, own=True, tr=('slideup', 0.20)),
    dict(n='utr', at=W('i', 4, -0.05), k='card', bg=(OWN6596, 5.0), tr=('circleopen', 0.25)),
    dict(n='season', at=L('j', -0.10), k='framed', img='src2/p3282.jpg', ang=-2, own=True, tr=('cut', 0)),  # players on court
    dict(n='spots', at=W('j', 5, -0.05), k='card', bg=('src/m6599.mp4', 1.0), tr=('fadewhite', 0.14)),
    dict(n='cheer', at=L('j', TL['j']['d'] + 0.15), k='clip', src=END_CHANT[0], inp=END_CHANT[1], cx=0.5, cy=0.5, h=0.85, z=1.12, own=True, tr=('cut', 0)),  # "1, 2, 3... UnitedSets!"
    dict(n='end', at=L('k', -0.10), k='card', bg=(WALK, 0.5), tr=('cut', 0)),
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
NO_CAP = {'c', 'h', 'i', 'k'}               # those lines are carried by a card or the ages title
NO_CAP_WORDS = {'j': range(5, 9)}             # "and spots are limited" is on the spots card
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

# --- the two real chants
o0, o1 = SH('open')['at'], SH('usta')['at']
line(o0 + 0.08, o1, '1, 2, 3…', 96, 470)
slam(o0 + (4.48 - OPEN_CHANT[1]), o1 + 0.05, f'{Lc}TEAM TENNIS!', 140, 600)
h0 = SH('cheer')['at']; h1 = h0 + SH('cheer')['d']
line(h0 + (8.22 - END_CHANT[1]), h1, '1, 2, 3…', 96, 470)
slam(h0 + (9.84 - END_CHANT[1]), h1, f'{Lc}UNITEDSETS!', 140, 600)

# --- cards
c0, c1 = SH('usta')['at'], SH('brand')['at']
line(c0 + 0.17, c1, 'THIS IS', 64, 640)
slam(W('c', 2), c1, 'USTA', 220, 830, LIME)
slam(W('c', 3), c1, 'JUNIOR TEAM', 120, 1020)
slam(W('c', 5), c1, 'TENNIS', 170, 1170)
b1 = SH('walk')['at']
line(c1 + 0.05, b1, 'WITH', 64, 1150)
slam(W('c', 7), b1, 'UNITEDSETS', 130, 1270, LIME)

v0 = SH('vip')['at']; v1 = v0 + SH('vip')['d']
PIN = (r"{\an7\p1\1c" + LIME + r"\3c&H101010&\bord4\shad6}"
       r"m 0 -70 b 39 -70 70 -39 70 0 b 70 45 22 75 0 130 b -22 75 -70 45 -70 0 b -70 -39 -39 -70 0 -70 "
       r"m 0 -28 b -16 -28 -28 -16 -28 0 b -28 16 -16 28 0 28 b 16 28 28 16 28 0 b 28 -16 16 -28 0 -28{\p0}")
ev.append(f"Dialogue: 2,{ts(v0+0.10)},{ts(v1)},Slam,,0,0,0,,{{\\move({cx},{560},{cx},{700},0,180)\\fad(60,100)}}" + PIN)
line(L('h', 0.05), v1, 'MATCH PLAY AT', 70, 960)
slam(W('h', 3), v1, 'VIP', 230, 1130, LIME)
slam(W('h', 4), v1, 'COUNTRY CLUB', 120, 1300)
m0 = SH('member')['at']; m1 = m0 + SH('member')['d']
line(m0 + 0.08, m1, 'AND AT', 80, 1110)
slam(W('h', 8), m1, f'{Lc}MEMBER CLUB', 130, 1240)
slam(W('h', 10), m1, 'ORGANIZATIONS', 100, 1365)

# ages 8-18 under the two team photos (youngest group, then the teens)
a0, a1 = SH('age_a')['at'], SH('utr')['at']
line(a0 + 0.08, a1, 'AGES', 80, 1255)
ev.append(f"Dialogue: 2,{ts(W('i', 1))},{ts(a1)},Slam,,0,0,0,,{{\\an5\\pos({cx},1375)\\fs{180}\\1c{LIME}}}"
          r"{\fscx170\fscy170\t(0,160,\fscx100\fscy100)\fad(0,100)}8–18")

u0 = SH('utr')['at']; u1 = u0 + SH('utr')['d']
slam(W('i', 5), u1, f'3 {Lc}LEVELS', 170, 620)
line(W('i', 6), u1, 'BY UTR', 96, 790)
for k, (lab, yy) in enumerate([('UTR 1–3', 1000), ('UTR 3–5', 1190), ('UTR 5–8', 1380)]):
    box(W('i', 6) + 0.16 * k, u1, f' {lab} ', yy, 104)

s0_ = SH('spots')['at']; s1_ = s0_ + SH('spots')['d']
line(s0_ + 0.05, s1_, 'SPRING SEASON', 80, 760, LIME)
slam(W('j', 6), s1_, 'SPOTS', 220, 970)
slam(W('j', 8), s1_, 'LIMITED', 200, 1190, LIME)

e0 = SH('end')['at']
line(e0 + 0.25, TOTAL, 'JOIN THE', 90, 960)
slam(W('k', 2), TOTAL, 'WAITLIST', 140, 1080, LIME)
line(e0 + 0.9, TOTAL, 'USTA JUNIOR TEAM TENNIS · AGES 8–18', 50, 1195)
line(e0 + 1.0, TOTAL, 'SPRING SEASON · SPOTS LIMITED', 50, 1260)
line(e0 + 1.1, TOTAL, 'unitedsets.com', 60, 1340, WHITE, style='Url')
ev.append(f"Dialogue: 2,{ts(W('k', 3))},{ts(TOTAL)},Pill,,0,0,0,,{{\\an5\\pos({cx},1432)\\fs{64}\\fad(120,0)}}"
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
SFX = [('boom', at('open') + (4.48 - OPEN_CHANT[1]), 0.6),
       ('whoosh', at('usta') - 0.12, 0.6), ('pop', W('c', 2), 0.8), ('pop', W('c', 5), 0.6),
       ('whoosh', at('brand') - 0.10, 0.5), ('boom', W('c', 7), 0.7),
       ('whip', at('walk') - 0.08, 0.6), ('whip', at('backs') - 0.08, 0.6), ('shutter-modern', at('backs') + 0.05, 0.6),
       ('shutter-modern', at('coach') + 0.03, 0.6),
       ('whoosh', at('vip') - 0.12, 0.6), ('pop', at('vip') + 0.20, 0.8), ('boom', W('h', 3), 0.7), ('whoosh', at('member') - 0.12, 0.5), ('boom', W('h', 8), 0.6),
       ('shutter-modern', at('age_a') + 0.03, 0.6), ('shutter-modern', at('age_b') + 0.03, 0.6), ('boom', W('i', 1), 0.7),
       ('whoosh', at('utr') - 0.12, 0.6)] + [('pop', W('i', 6) + 0.16 * k, 0.7) for k in range(3)] + [
       ('shutter-modern', at('season') + 0.03, 0.6), ('whoosh', at('spots') - 0.1, 0.5),
       ('boom', W('j', 6), 0.7), ('boom', W('j', 8), 0.8), ('boom', at('cheer') + (9.84 - END_CHANT[1]), 0.6),
       ('whoosh', e0 - 0.15, 0.6), ('boom', e0 + 0.05, 0.9), ('ding', W('k', 3), 0.6)]

ins, fca, labels = [], [], []
for k, (key, *_r) in enumerate(LINES):
    ins += ['-i', f'vo/lines/{key}.wav']
    fca.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(TL[key]['t']*1000)}:all=1[vo{k}]"); labels.append(f'[vo{k}]')
# the team's own chants, with their real sound
NAT = [('nat_open', *OPEN_CHANT, at('open')), ('nat_cheer', *END_CHANT, at('cheer'))]
for name, src_, a_, d_, t_ in NAT:
    ff(['-ss', f'{a_}', '-t', f'{d_}', '-i', src_, '-vn', '-af', 'afade=t=in:d=0.03,areverse,afade=t=in:d=0.45,areverse', '-ar', '48000', '-ac', '1', f'vo/lines/{name}.wav'])
    k = len(labels)
    ins += ['-i', f'vo/lines/{name}.wav']
    fca.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,loudnorm=I=-16:TP=-3,adelay={int(t_*1000)}:all=1[n{k}]"); labels.append(f'[n{k}]')
for j, (name, at, vol) in enumerate(SFX):
    n = len(LINES) + len(NAT) + j
    ins += ['-i', f'sfx/{name}.wav']
    fca.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol*0.55},adelay={int(max(0,at)*1000)}:all=1[s{j}]"); labels.append(f'[s{j}]')
fca.append(''.join(labels) + f"amix=inputs={len(labels)}:normalize=0:duration=longest,apad,atrim=duration={TOTAL},alimiter=limit=0.85[aout]")
ff([*ins, '-filter_complex', ';'.join(fca), '-map', '[aout]', '-ar', '48000', '-ac', '2', 'raw.wav'])
meas = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', 'raw.wav', '-af', 'loudnorm=I=-14:TP=-2:LRA=11:print_format=json',
                       '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(meas[meas.rindex('{'):meas.rindex('}') + 1])
ff(['-i', 'raw.wav', '-af', f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
    f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true",
    '-ar', '48000', '-ac', '2', 'mix.wav'])

# ---- composite: sections split at hard cuts, cached by content ---------------------------------------
BIG_ON = [(SH('brand')['at'] + 0.05, SH('brand')['at'] + SH('brand')['d']), (e0 + 0.05, TOTAL)]   # big logo on the brand card and the end card
big_en = '+'.join(f"between(t,{a:.2f},{b:.2f})" for a, b in BIG_ON)
OVL = [
    f"[L1]scale=-1:150,format=rgba[lg]",
    f"[L2]scale=-1:500,format=rgba[bl]",
    f"[base][lg]overlay=60:290:enable='not({big_en})*lt(t,{e0:.2f})'[a]",
    f"[a][bl]overlay=x=(W-w)/2:y='{SH('brand')['at']+0.05:.2f}*0+if(lt(t,{e0:.2f}),430,330)-60*max(0,1-(t-if(lt(t,{e0:.2f}),{SH('brand')['at']+0.05:.2f},{e0+0.05:.2f}))/0.3)':enable='{big_en}'[b]",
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
out = 'out/UnitedSets-TeamTennis-1-team-sport-30s.mp4'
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
