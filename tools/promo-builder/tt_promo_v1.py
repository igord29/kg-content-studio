# UnitedSets USTA Junior Team Tennis promo, video 1 of 3: "Tennis is a team sport now" (60 s, 9:16).
# Built on tools/ad-builder/build_ad.py (same grade, cards, xfade sections, ASS overlays, loudnorm chain).
# Run from a working folder that holds:
#   src/  event clips from the "Team Tennis Nov 11 2026" Drive folder, transcoded upright 1080x1920 (m6593.mp4 ...)
#   sv/   licensed stock video (Mixkit mx*.mp4, Coverr cv*.mp4)      st/ licensed Unsplash stills
#   vo/   vo_raw.wav + vo2.wav (ElevenLabs, Jessica) and words.py (word timings from the generation)
#   sfx/  logo.png (UnitedSets badge)
# usage: python3.13 tt_promo_v1.py  -> out/UnitedSets-TeamTennis-1-team-sport-9x16.mp4 + .qc.json
# Then: python3.13 tools/video-qc/qc.py <video>  and review frame by frame (SKILL.md).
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

# ---- voice: cut the two ElevenLabs takes into lines --------------------------------------------
sys.path.insert(0, 'vo'); from words import W1, W2, W3  # noqa: E402
TAKES = {1: (W1, 'vo/vo_raw.wav'), 2: (W2, 'vo/vo2.wav'), 3: (W3, 'vo/vo3.wav')}
# key, take, in, out (seconds in the take; cuts sit in the silences between sentences)
LINES = [('a', 1, 0.00, 2.00), ('b', 1, 2.00, 3.22), ('c', 1, 3.22, 7.50), ('d', 1, 7.50, 9.27), ('e', 1, 9.27, 10.90),
         ('f', 1, 10.90, 12.32), ('g', 1, 12.32, 13.90), ('h', 3, 0.00, 2.40), ('i', 1, 17.82, 19.10),
         ('j', 1, 19.10, 21.62), ('k1', 2, 0.00, 1.42), ('k2', 2, 1.42, 3.40), ('k3', 2, 3.40, 5.04),
         ('l', 1, 21.62, 24.04), ('m', 1, 24.04, 25.79), ('n', 1, 25.79, 29.86), ('o1', 1, 29.86, 32.26),
         ('o2', 1, 32.26, 33.72), ('p', 1, 33.72, 35.77), ('q', 1, 35.77, 37.60), ('r', 1, 37.60, 40.36)]
# pause before each line (seconds), scaled once below to land the cut near 60 s
GAP = dict(a=0.15, b=0.05, c=0.35, d=0.55, e=0.10, f=0.45, g=0.10, h=0.55, i=0.45, j=0.15, k1=0.55, k2=0.15, k3=0.15,
           l=0.65, m=0.40, n=0.40, o1=0.55, o2=0.10, p=0.70, q=0.45, r=0.55)
SCALE = 1.58
TL, t = {}, 0.0
for key, take, a, b in LINES:
    t += GAP[key] * (SCALE if key != 'a' else 1.0)
    words = [(w, s - a, e - a) for (w, s, e) in TAKES[take][0] if s >= a - 0.01 and s < b]
    TL[key] = dict(t=round(t, 3), d=round(b - a, 3), take=take, a=a, b=b, words=words)
    t += b - a
VO_END = t
TOTAL = round(VO_END + 2.75, 3)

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
# clip: src, inp, cx/cy subject centre (0-1 of source), h crop height / source height, z push-in, own=True for event footage
OWN6593, OWN6596, OWN6601 = 'src/m6593.mp4', 'src/m6596.mp4', 'src/m6601.mp4'
S = [
    dict(at=0.0, k='clip', src='sv/mx876.mp4', inp=1.45, cx=0.42, cy=0.5, h=1.0, z=1.10, tr=('fadewhite', 0.14)),     # hook: one player, alone
    dict(at=L('b', -0.08), k='clip', src=OWN6601, inp=9.5, cx=0.5, cy=0.5, h=1.0, z=1.04, own=True, tr=('zoomin', 0.20)),  # the team
    dict(at=L('c', -0.12), k='card', name='usta', bg=(OWN6601, 2.0), tr=('slideup', 0.20)),
    dict(at=L('c', 3.00), k='card', name='brand', bg=(OWN6596, 6.0), tr=('circleopen', 0.25)),
    dict(at=L('d', -0.12), k='clip', src=OWN6593, inp=0.0, cx=0.5, cy=0.5, h=1.0, z=1.08, own=True, tr=('cut', 0)),    # alone with a racket
    dict(at=L('e', -0.05), k='clip', src=OWN6596, inp=3.9, cx=0.5, cy=0.5, h=1.0, z=1.08, own=True, tr=('slideleft', 0.18)),  # for your team
    dict(at=L('f', -0.10), k='clip', src='sv/mx23639.mp4', inp=3.05, cx=0.40, cy=0.5, h=1.0, z=1.06, tr=('cut', 0)),  # every point: ball, racket
    dict(at=L('g', -0.05), k='clip', src='sv/mx875.mp4', inp=0.2, cx=0.45, cy=0.5, h=1.0, z=1.06, tr=('fadewhite', 0.14)),  # every match: feet
    dict(at=L('h', -0.12), k='still', img='st/teammates.jpg', cx=0.5, tr=('slideleft', 0.18)),
    dict(at=L('i', -0.10), k='still', img='st/coach.jpg', cx=0.5, tr=('zoomin', 0.20)),
    dict(at=L('j', -0.05), k='clip', src='sv/mx880.mp4', inp=0.0, cx=0.5, cy=0.5, h=1.0, z=1.12, rot=True, tr=('cut', 0)),  # aerial match, court turned upright
    dict(at=L('k1', -0.10), k='clip', src='sv/cv2617.mp4', inp=0.3, cx=0.55, cy=0.5, h=1.0, z=1.06, tr=('cut', 0)),
    dict(at=L('k2', -0.05), k='clip', src='sv/cv4193.mp4', inp=6.4, cx=0.45, cy=0.5, h=1.0, z=1.06, tr=('cut', 0)),
    dict(at=L('k3', -0.05), k='clip', src='sv/cv6890.mp4', inp=12.0, cx=0.5, cy=0.5, h=1.0, z=1.06, tr=('fadewhite', 0.14)),
    dict(at=L('l', -0.15), k='card', name='vip', bg=(OWN6593, 2.6), tr=('zoomin', 0.20)),
    dict(at=L('m', -0.12), k='still', img='st/age1.jpg', cx=0.5, tr=('cut', 0)),
    dict(at=L('m', 0.58), k='still', img='st/age2.jpg', cx=0.55, tr=('cut', 0)),
    dict(at=L('m', 1.28), k='still', img='st/age3.jpg', cx=0.5, tr=('slideup', 0.20)),
    dict(at=L('n', -0.12), k='card', name='utr', bg=(OWN6601, 5.0), tr=('circleopen', 0.25)),
    dict(at=W('n', 4), k='clip', src=OWN6596, inp=0.8, cx=0.5, cy=0.5, h=1.0, z=1.08, own=True, tr=('cut', 0)),
    dict(at=L('o1', -0.10), k='clip', src='sv/cv1836.mp4', inp=0.0, cx=0.5, cy=0.5, h=1.0, z=1.06, tr=('cut', 0)),
    dict(at=W('o1', 3, -0.05), k='clip', src='sv/cv6890.mp4', inp=4.1, cx=0.5, cy=0.5, h=1.0, z=1.06, tr=('slideleft', 0.18)),
    dict(at=L('o2', -0.05), k='still', img='st/boycourt.jpg', cx=0.5, tr=('cut', 0)),
    dict(at=L('p', -0.12), k='still', img='st/girlswing.jpg', cx=0.55, cap_low=True, tr=('fadewhite', 0.14)),
    dict(at=L('q', -0.12), k='card', name='spots', bg=(OWN6596, 1.0), tr=('zoomin', 0.25)),
    dict(at=L('r', -0.10), k='card', name='end', bg=(OWN6601, 6.0), tr=('cut', 0)),
]
for s in S:
    s['at'] = round(s['at'], 3)
for k in range(len(S)):
    S[k]['d'] = round((S[k + 1]['at'] if k + 1 < len(S) else TOTAL) - S[k]['at'], 3)
    assert S[k]['d'] > 0.3, (k, S[k])
    if S[k]['k'] != 'card' or S[k]['name'] != 'end':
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
    vf = (f"{pre}fps={FPS},crop={cw}:{ch}:{x}:{y},scale={OW*3//2}:{OH*3//2}:flags=lanczos,"
          f"zoompan=z='1+({z}-1)*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={OW}x{OH}:fps={FPS},"
          f"{GRADE_OWN if s.get('own') else GRADE},format=yuv420p")
    ff(['-ss', str(s['inp']), '-t', f'{d:.3f}', '-i', src, '-vf', vf, '-frames:v', str(n), '-an',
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

def build(i):
    s = S[i]
    fn = {'clip': build_clip, 'card': build_card, 'still': build_still}[s['k']]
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
CAP_LOW = [(s['at'], s['at'] + s['d']) for s in S if s.get('cap_low')]
def cap_y(t_): return 1440 if any(a <= t_ < b for a, b in CAP_LOW) else CAP_Y
NO_CAP = {'c', 'l', 'm', 'q', 'r'}           # those lines are carried by a full-screen card
NO_CAP_WORDS = {'n': range(0, 4)}             # "Three levels, by UTR," is on the UTR card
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
        for wi, (w, s0, e0) in enumerate(ch):
            w_end = ch[wi + 1][1] if wi + 1 < len(ch) else c_end
            txt = ' '.join((r"{\1c" + LIME + r"\fscx112\fscy112}" + x + r"{\1c" + WHITE + r"\fscx100\fscy100}") if k == wi else x
                           for k, (x, _, _) in enumerate(ch))
            pop = r"{\fscx128\fscy128\t(0,110,\fscx100\fscy100)}" if wi == 0 else ''
            fs = CAP_FS + 18 if key == 'a' else CAP_FS
            ev.append(f"Dialogue: 3,{ts(s0 if wi else s0 - 0.04)},{ts(w_end)},Cap,,0,0,0,,{{\\an5\\pos({cx},{cap_y(s0)})\\fs{fs}}}{pop}{txt}")

# --- cards
c = L('c')
line(c + 0.05, S[3]['at'], 'THIS IS', 64, 640)
slam(W('c', 2), S[3]['at'], 'USTA', 220, 830, LIME)
slam(W('c', 3), S[3]['at'], 'JUNIOR TEAM', 120, 1020)
slam(W('c', 5), S[3]['at'], 'TENNIS', 170, 1170)
b0 = S[3]['at']
line(b0 + 0.05, shot_end(3), 'WITH', 64, 1150)
slam(W('c', 7), shot_end(3), 'UNITEDSETS', 130, 1270, LIME)

# VIP: a map pin drops in, then the venue
v0 = S[14]['at']; v1 = shot_end(14)
PIN = (r"{\an7\p1\1c" + LIME + r"\3c&H101010&\bord4\shad6}"
       r"m 0 -70 b 39 -70 70 -39 70 0 b 70 45 22 75 0 130 b -22 75 -70 45 -70 0 b -70 -39 -39 -70 0 -70 "
       r"m 0 -28 b -16 -28 -28 -16 -28 0 b -28 16 -16 28 0 28 b 16 28 28 16 28 0 b 28 -16 16 -28 0 -28{\p0}")
ev.append(f"Dialogue: 2,{ts(v0+0.10)},{ts(v1)},Slam,,0,0,0,,{{\\move({cx},{560},{cx},{700},0,180)\\fad(60,100)}}" + PIN)
line(L('l', 0.05), v1, 'MATCH PLAY AT', 70, 960)
slam(W('l', 3), v1, 'VIP', 230, 1130, LIME)
slam(W('l', 4), v1, 'COUNTRY CLUB', 120, 1300)

# ages 8-18 over three fast stills
a1 = shot_end(17)
line(L('m', 0.0), a1, 'AGES', 96, 1080)
ev.append(f"Dialogue: 2,{ts(W('m', 1))},{ts(a1)},Slam,,0,0,0,,{{\\an5\\pos({cx},1290)\\fs{300}\\1c{LIME}}}"
          r"{\fscx170\fscy170\t(0,160,\fscx100\fscy100)\fad(0,100)}8–18")

# UTR levels
u0, u1 = S[18]['at'], shot_end(18)
slam(W('n', 0), u1, f'3 {Lc}LEVELS', 170, 620)
line(W('n', 2), u1, 'BY UTR', 96, 790)
for k, (lab, yy) in enumerate([('UTR 1–3', 1000), ('UTR 3–5', 1190), ('UTR 5–8', 1380)]):
    box(W('n', 1) + 0.18 * k, u1, f' {lab} ', yy, 104)

# spots limited
s0_, s1_ = S[24]['at'], shot_end(24)
line(s0_ + 0.05, s1_, 'SPRING SEASON', 80, 760, LIME)
slam(W('q', 1), s1_, 'SPOTS', 220, 970)
slam(W('q', 3), s1_, 'LIMITED', 200, 1190, LIME)

# end card
e0 = S[25]['at']
line(e0 + 0.25, TOTAL, 'JOIN THE', 90, 960)
slam(W('r', 2), TOTAL, 'INTEREST LIST', 124, 1080, LIME)
line(e0 + 0.9, TOTAL, 'USTA JUNIOR TEAM TENNIS · AGES 8–18', 50, 1195)
line(e0 + 1.0, TOTAL, 'SPRING SEASON · SPOTS LIMITED', 50, 1260)
line(e0 + 1.1, TOTAL, 'unitedsets.com', 60, 1340, WHITE, style='Url')
ev.append(f"Dialogue: 2,{ts(W('r', 5))},{ts(TOTAL)},Pill,,0,0,0,,{{\\an5\\pos({cx},1432)\\fs{64}\\fad(120,0)}}"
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
SFX = [('pop', L('a', 0.0), 0.7),
       ('boom', S[1]['at'], 0.9), ('whip', S[1]['at'] - 0.10, 0.7),
       ('whoosh', S[2]['at'] - 0.12, 0.6), ('pop', W('c', 2), 0.8), ('pop', W('c', 5), 0.6),
       ('whoosh', S[3]['at'] - 0.10, 0.5), ('boom', W('c', 7), 0.7),
       ('whip', S[5]['at'] - 0.08, 0.6), ('clack', W('f', 2), 0.7), ('whoosh', S[7]['at'] - 0.1, 0.5),
       ('shutter-modern', S[8]['at'] + 0.05, 0.5), ('pop', W('h', 1), 0.5),
       ('whip', S[9]['at'] - 0.10, 0.6), ('whoosh', S[10]['at'] - 0.12, 0.6),
       ('pop', S[11]['at'] + 0.05, 0.5), ('pop', S[12]['at'] + 0.05, 0.5), ('boom', S[13]['at'] + 0.05, 0.6),
       ('whoosh', S[14]['at'] - 0.12, 0.6), ('pop', S[14]['at'] + 0.20, 0.8), ('boom', W('l', 3), 0.7),
       ('shutter-modern', S[15]['at'], 0.6), ('shutter-modern', S[16]['at'], 0.6), ('shutter-modern', S[17]['at'], 0.6),
       ('boom', W('m', 1), 0.7),
       ('whoosh', S[18]['at'] - 0.12, 0.6)] + [('pop', W('n', 1) + 0.18 * k, 0.7) for k in range(3)] + [
       ('whip', S[19]['at'] - 0.06, 0.5), ('pop', S[20]['at'] + 0.05, 0.4), ('whip', S[21]['at'] - 0.08, 0.5),
       ('whoosh', S[22]['at'] - 0.08, 0.5), ('whoosh', S[23]['at'] - 0.1, 0.5),
       ('boom', W('q', 1), 0.7), ('boom', W('q', 3), 0.8)] + [('tick', W('q', 3) + 0.35 + 0.3 * k, 0.6) for k in range(3)] + [
       ('whoosh', e0 - 0.15, 0.6), ('boom', e0 + 0.05, 0.9), ('ding', W('r', 5), 0.6)]

ins, fca, labels = [], [], []
for k, (key, *_r) in enumerate(LINES):
    ins += ['-i', f'vo/lines/{key}.wav']
    fca.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(TL[key]['t']*1000)}:all=1[vo{k}]"); labels.append(f'[vo{k}]')
for j, (name, at, vol) in enumerate(SFX):
    n = len(LINES) + j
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
BIG_ON = [(S[3]['at'] + 0.05, shot_end(3)), (e0 + 0.05, TOTAL)]   # big logo on the brand card and the end card
big_en = '+'.join(f"between(t,{a:.2f},{b:.2f})" for a, b in BIG_ON)
OVL = [
    f"[L1]scale=-1:150,format=rgba[lg]",
    f"[L2]scale=-1:500,format=rgba[bl]",
    f"[base][lg]overlay=60:290:enable='not({big_en})*lt(t,{e0:.2f})'[a]",
    f"[a][bl]overlay=x=(W-w)/2:y='{S[3]['at']+0.05:.2f}*0+if(lt(t,{e0:.2f}),430,330)-60*max(0,1-(t-if(lt(t,{e0:.2f}),{S[3]['at']+0.05:.2f},{e0+0.05:.2f}))/0.3)':enable='{big_en}'[b]",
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
out = 'out/UnitedSets-TeamTennis-1-team-sport-9x16.mp4'
open(f'{SEGD}/list.txt', 'w').write(''.join(f"file '{os.path.abspath(p)}'\n" for p, _ in res))
ff(['-f', 'concat', '-safe', '0', '-i', f'{SEGD}/list.txt', '-i', 'mix.wav', '-map', '0:v', '-map', '1:a',
    '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', f'{TOTAL:.3f}', '-movflags', '+faststart', out])
print('wrote', out, TOTAL)

json.dump({
    'video': out, 'aspect': '9:16', 'width': OW, 'height': OH, 'fps': FPS, 'duration': TOTAL,
    'target_duration': [55, 61],
    'shots': [{'t0': x['at'], 'd': x['d'], 'kind': x['k'], 'trans': x['tr'][0]} for x in S],
    'vo': [{'line': key, 'at': TL[key]['t'], 'dur': TL[key]['d'], 'file': f'vo/lines/{key}.wav'} for key, *_ in LINES],
    'end_card': [e0, TOTAL],
    'ass': os.path.abspath('promo.ass'),
    'safe_zone': {'top': 280, 'bottom': 1500, 'side': 60},
    'logo_until': e0,
    'surface': 'hard',
}, open(out.replace('.mp4', '.qc.json'), 'w'), indent=1)
