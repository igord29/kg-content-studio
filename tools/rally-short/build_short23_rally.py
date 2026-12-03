"""Short 23 (rebuilt on a new point) "No way this comes back?!": black tank top v red top (QF, 6.14.26, tournament match camera).
Short 05 base: cold open on the best moment + a question, flash into the rally, the rally at real speed in ONE take with both
players in frame, the finish, then a labelled slow-mo replay of the last ball with the ball ringed, ending on "IN OR OUT?".
Source win2/p29.mp4 = Meyers_Franco_QF 3091-3194 s. Facts (checked frame by frame, NOT from sound):
  - the camera loses black tank before 37.3 (she is below the frame), so the video joins the rally there: no serve is shown;
  - her shots: 38.9 forehand, 42.35 forehand, 46.3 wide forehand on the run (next to the side curtain), 49.4 (inside the baseline),
    53.1, 55.5, 57.4 (deep in the left corner);
  - red top's last ball leaves her racket ~59.2, crosses the net ~59.33, BOUNCES at frame 1792 (59.73) about half a metre inside the
    singles sideline, and is past black tank's racket by 60.1. She stops; the point is over. Nothing after 61.3 is used.
usage: python3.13 m24/build24.py   (from scratchpad/hl)   env: SKIPVID=1 re-mixes audio/text only, PREVIEW=t1,t2,.. writes stills"""
import cv2, json, math, os, subprocess, sys, numpy as np
FPS, OW, OH = 30, 1080, 1920
FONTS = '/home/user/kg-content-studio/assets/story/fonts'; US = '/tmp/claude-0/-home-user-kg-content-studio/a80d6f28-a584-5a33-8c8f-b33e0110540d/scratchpad/us'
SRC = 'win2/p29.mp4'; WD = 'm24/build'; os.makedirs(WD, exist_ok=True); os.makedirs('m24/out', exist_ok=True)
SFX = f'{US}/sfx'
cap = cv2.VideoCapture(SRC); SW, SH = int(cap.get(3)), int(cap.get(4)); NF = int(cap.get(7))
# ---- timeline: (src0, src1, rate, kind); rate 0 = freeze on src0 for src1 seconds ---------------------
BOUNCE = 1792 / 30
SEG = [(45.20, 46.20, 0.5, 'C'),            # cold open: the sprint to the wide ball, cut just before she hits it
       (37.25, 61.30, 1.0, 'P'),            # THE RALLY, one take, to the end of the point + ~1.2 s
       (59.17, BOUNCE, 0.3, 'R'),           # replay: red top's last ball, slow
       (BOUNCE, 1.10, 0.0, 'F'),            # freeze on the bounce
       (BOUNCE, 60.27, 0.3, 'R2')]          # and past her
L = []; t = 0
for a, b, r, k in SEG:
    d = b if r == 0 else (b - a) / r; L.append(dict(s0=a, rate=r, t0=t, dur=d, k=k)); t += d
TOTAL = t; T_P = L[1]['t0']; T_R = L[2]['t0']; T_F = L[3]['t0']; T_R2 = L[4]['t0']
def seg_at(t): return next((s for s in L if s['t0'] <= t < s['t0'] + s['dur']), L[-1])
def v_of(src, k='P'):
    s = next(x for x in L if x['k'] == k); return s['t0'] + (src - s['s0']) / s['rate']
# ---- layout ------------------------------------------------------------------------------------------
WINY, WINH = 250, 1095                      # the match window (video may sit under the top UI; text may not)
CW = int(round(SH * OW / WINH))             # source crop width at full source height
WMAX = 1900                                 # widest the match view zooms out
# ---- tracking ----------------------------------------------------------------------------------------
TR = np.array(json.load(open('m24/track.json')), dtype=float)       # t, hx, hy, hw, hh, fx, fy (normalised)
def sm(col, st, sig):
    w = np.exp(-((TR[:, 0] - st) / sig) ** 2); w /= w.sum(); return float((TR[:, col] * w).sum())
def her(st, sig=0.30): return sm(1, st, sig) * SW, sm(2, st, sig) * SH, sm(4, st, sig) * SH
def far(st, sig=0.45): return sm(5, st, sig) * SW, sm(6, st, sig) * SH
BALLX = {}                                                 # filled below: the last ball, so the frame holds it too
def need(st):
    """(lo, hi) source x-range the match view must hold at st: her + her racket, red top, and the last ball."""
    hx, _, _ = her(st, 0.15); fx, _ = far(st, 0.25)
    lo, hi = min(hx - 270, fx - 110), max(hx + 270, fx + 110)
    b = BALLX.get(int(round(st * FPS)))
    if b is not None: lo = min(lo, b - 110)
    return max(lo, 0), min(hi, SW)
_PT = np.arange(36.0, 62.5, 0.1)
def _env():
    N = np.array([need(x) for x in _PT]); lo, hi = N[:, 0].copy(), N[:, 1].copy(); k = 5
    lo = np.array([lo[max(0, i - k):i + k + 1].min() for i in range(len(lo))]); hi = np.array([hi[max(0, i - k):i + k + 1].max() for i in range(len(hi))])
    w = np.clip(hi - lo, CW, WMAX); c = (lo + hi) / 2
    hx = np.array([her(x, 0.15)[0] for x in _PT])                      # when both can't fit, she stays in: the far player re-enters as the ball goes back
    c = np.clip(c, hx + 250 - w / 2, hx - 250 + w / 2)
    g = np.exp(-(np.arange(-12, 13) / 5.0) ** 2); g /= g.sum()
    w = np.convolve(np.pad(w, 12, mode='edge'), g, 'valid'); c = np.convolve(np.pad(c, 12, mode='edge'), g, 'valid')
    c = np.clip(c, w / 2, SW - w / 2); return c, w
def view(st):
    c, w = float(np.interp(st, _PT, _PC)), float(np.interp(st, _PT, _PW)); hx = her(st, 0.12)[0]
    c = min(max(c, hx + 190 - w / 2), hx - 190 + w / 2); return min(max(c, w / 2), SW - w / 2), w
# ---- the last ball (source pixels), frames 1778..1805, read off the frames -------------------------------
BALL = {1778: (1778, 370), 1779: (1721, 388), 1780: (1672, 403), 1781: (1620, 417), 1782: (1571, 437), 1783: (1525, 459), 1784: (1476, 480),
        1785: (1427, 511), 1786: (1373, 541), 1787: (1319, 572), 1788: (1262, 612), 1789: (1206, 658), 1790: (1148, 696), 1791: (1094, 732),
        1792: (1033, 774), 1793: (978, 772), 1794: (922, 767), 1795: (869, 769), 1796: (816, 771), 1797: (757, 777), 1798: (699, 784),
        1799: (630, 793), 1800: (576, 806), 1801: (513, 813), 1802: (450, 821), 1803: (387, 836), 1804: (325, 862), 1805: (261, 897)}
BALLX.update({k: v[0] for k, v in BALL.items() if k <= 1800}); _PC, _PW = _env()
def ball_at(st):
    x = st * FPS; i = int(math.floor(x)); w = x - i
    if i in BALL and i + 1 in BALL: a, b = BALL[i], BALL[i + 1]; return a[0] + (b[0] - a[0]) * w, a[1] + (b[1] - a[1]) * w
    return BALL.get(i) or BALL.get(i + 1)
# ---- frames ------------------------------------------------------------------------------------------
_c = {}; _pos = [-1]
def _clean(f):
    for x0, x1, y0, y1 in ((100, 296, 1360, 1410), (2184, 2512, 1290, 1398)):          # camera clock, camera brand
        roi = f[y0:y1, x0:x1]; hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        m = ((hsv[..., 2] > 150) & (hsv[..., 1] < 70)).astype(np.uint8) * 255
        m = cv2.dilate(m, np.ones((9, 9), np.uint8)); f[y0:y1, x0:x1] = cv2.inpaint(roi, m, 5, cv2.INPAINT_TELEA)
    return f
def frame(i):
    i = max(0, min(NF - 1, int(i)))
    if i not in _c:
        if len(_c) > 60:
            for k in sorted(_c)[:30]: del _c[k]
        if i != _pos[0] + 1: cap.set(cv2.CAP_PROP_POS_FRAMES, i)
        ok, f = cap.read(); _pos[0] = i; f = _clean(f)
        top = cv2.GaussianBlur(f[:190], (0, 0), 7); a = np.clip((170 - np.arange(190)) / 40.0, 0, 1)[:, None, None]
        f[:190] = (top * a + f[:190] * (1 - a)).astype(np.uint8); _c[i] = f
    return _c[i]
def at(st):
    x = st * FPS; i = int(x); w = x - i
    return frame(i) if w < 0.15 else frame(i + 1) if w > 0.85 else cv2.addWeighted(frame(i), 1 - w, frame(i + 1), w, 0)
LUT = (np.clip((np.arange(256) / 255.0 - 0.5) * 1.10 + 0.5, 0, 1) ** 0.95 * 255).astype(np.uint8)
def grade(img, sat=1.16):
    img = cv2.LUT(img, LUT)
    h = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32); h[..., 1] = np.clip(h[..., 1] * sat, 0, 255)
    img = cv2.cvtColor(h.astype(np.uint8), cv2.COLOR_HSV2BGR)
    b = cv2.GaussianBlur(img, (0, 0), 1.4); return cv2.addWeighted(img, 1.35, b, -0.35, 0)
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
LIME = (60, 240, 212); RED = (60, 60, 230); WHITE = (255, 255, 255)
def crop_box(S, st, u):
    """source crop (x0, y0, w, h) for this moment; always the window's aspect."""
    k = S['k']
    if k == 'C':
        hx, hy, hh = her(st, 0.25); w = 1150 - 90 * ease(u / S['dur']); h = w * WINH / OW
        return hx + 40 - w / 2, hy - 0.52 * h, w, h
    if k == 'P': c, w = view(st); return c - w / 2, 0, w, SH
    # replay: push in from the match view to the landing spot
    p = ease((st - L[2]['s0']) / (BOUNCE - L[2]['s0'])) if k == 'R' else 1.0
    c0, w0 = view(L[2]['s0']); w = w0 + (880 - w0) * p; h = min(w * WINH / OW, SH)
    cx = c0 + (1010 - c0) * p; cy = SH / 2 + (860 - SH / 2) * p
    if k == 'R2': q = ease((st - BOUNCE) / (60.27 - BOUNCE)); cx -= 150 * q; cy += 40 * q
    return cx - w / 2, cy - h / 2, w, h
def render(t):
    S = seg_at(t); u = t - S['t0']; k = S['k']; st = S['s0'] + u * S['rate']
    src = frame(round(st * FPS)) if S['rate'] in (0, 1.0) else at(st)
    x0, y0, w, h = crop_box(S, st, u)
    x0 = min(max(x0, 0), SW - w); y0 = min(max(y0, 0), SH - h)
    if k in ('R', 'F', 'R2'):
        b = ball_at(st)
        if b is not None:
            src = src.copy(); r = 34 if k != 'F' else int(34 + 10 * math.sin(u * 9) ** 2)
            cv2.circle(src, (int(b[0]), int(b[1])), r + 3, (0, 0, 0), 9, cv2.LINE_AA); cv2.circle(src, (int(b[0]), int(b[1])), r, LIME, 6, cv2.LINE_AA)
    ch = min(WINH, int(round(h * OW / w))); gap = WINH - ch
    M = np.float32([[OW / w, 0, -x0 * OW / w], [0, OW / w, -y0 * OW / w]])
    img = cv2.warpAffine(src, M, (OW, ch), flags=cv2.INTER_AREA if w > OW * 1.15 else cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    img = grade(img)
    if k != 'P' and k != 'C':
        g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR); img = cv2.addWeighted(img, 0.82, g, 0.18, 0)
    win = np.empty((WINH, OW, 3), np.uint8); win[gap:] = img
    if gap: win[:gap] = cv2.resize(cv2.GaussianBlur(img[:60], (0, 0), 12), (OW, gap))
    ys = np.arange(WINH, dtype=np.float32); sh = np.clip((ys - gap) / 210.0, 0, 1) ** 1.4; sh = 0.26 + 0.74 * sh
    win = (win * sh[:, None, None]).astype(np.uint8)
    small = cv2.resize(src, (SW // 12, SH // 12)); bg = cv2.resize(cv2.GaussianBlur(small, (0, 0), 3), (OH * SW // SH, OH))
    xo = (bg.shape[1] - OW) // 2; bg = (bg[:, xo:xo + OW] * 0.28).astype(np.uint8)
    bg[WINY:WINY + WINH] = win
    col = RED if k in ('R', 'F', 'R2') else LIME
    cv2.line(bg, (0, WINY + WINH + 3), (OW, WINY + WINH + 3), (40, 40, 40), 8)
    cv2.line(bg, (0, WINY + WINH + 3), (int(OW * t / TOTAL), WINY + WINH + 3), col, 8)        # progress bar
    if k in ('R', 'F', 'R2') and not os.environ.get('CLEAN'):
        cv2.rectangle(bg, (28, WINY + 250), (292, WINY + 318), RED, -1)
        cv2.putText(bg, 'REPLAY', (46, WINY + 302), cv2.FONT_HERSHEY_DUPLEX, 1.55, WHITE, 3, cv2.LINE_AA)
    for T0, d0, a0 in ((T_P, 0.15, 0.6), (T_R, 0.12, 0.5)):
        d = t - T0
        if 0 <= d < d0: bg = cv2.addWeighted(bg, 1 - a0 * (1 - d / d0), np.full_like(bg, 255), a0 * (1 - d / d0), 0)
    return bg
def to_screen(S, st, u, p):
    x0, y0, w, h = crop_box(S, st, u); x0 = min(max(x0, 0), SW - w); y0 = min(max(y0, 0), SH - h); ch = min(WINH, int(round(h * OW / w)))
    return (p[0] - x0) * OW / w, WINY + WINH - ch + (p[1] - y0) * OW / w
bug = cv2.imread(f'{US}/logo.png', cv2.IMREAD_UNCHANGED); bug = cv2.resize(bug, (92, int(92 * bug.shape[0] / bug.shape[1])))
def paste(dst, im, cx, cy):
    h, w = im.shape[:2]; x0, y0 = cx - w // 2, cy - h // 2; a = im[:, :, 3:4] / 255.0
    dst[y0:y0 + h, x0:x0 + w] = (dst[y0:y0 + h, x0:x0 + w] * (1 - a) + im[:, :, :3] * a).astype(np.uint8)
if os.environ.get('PREVIEW'):
    for x in os.environ['PREVIEW'].split(','):
        img = render(float(x))
        if not os.environ.get('CLEAN'): paste(img, bug, 1010, WINY + 75)
        cv2.imwrite(f'{WD}/pv_{float(x):06.2f}.jpg', img, [cv2.IMWRITE_JPEG_QUALITY, 96])
    print('TOTAL', round(TOTAL, 2), 'T_P', round(T_P, 2), 'T_R', round(T_R, 2), 'T_F', round(T_F, 2), 'T_R2', round(T_R2, 2), 'CW', CW); sys.exit()
VID = f'{WD}/video.mp4'
if os.environ.get('SKIPVID') != '1':
    ff = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{OW}x{OH}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', VID], stdin=subprocess.PIPE)
    for i in range(int(round(TOTAL * FPS))):
        img = render(i / FPS); paste(img, bug, 1010, WINY + 75); ff.stdin.write(np.ascontiguousarray(img).tobytes())
    ff.stdin.close(); ff.wait()
# ---- voices + captions -------------------------------------------------------------------------------
VD = 'm24/vo'
VO = {f[:-4]: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'{VD}/{f}'], capture_output=True, text=True).stdout)
      for f in os.listdir(VD) if f.endswith('.wav')}
WORDS = json.load(open(f'{VD}/words.json'))
TXT = {'jn': "No way this one comes back!", 'br': "Now the rally.", 'jw': "Wide one… and gets it!", 'bs': "Still going.", 'jh': "This rally will not end!",
       'b3': "Big forehand.", 'j2': "Corner to corner!", 'bg': "Still gets there!", 'bt': "Ohh, that one gets through!", 'jc': "In or out? You make the call!"}
VO_AT = [('jn', 0.08), ('br', v_of(37.45)), ('bs', v_of(43.0)), ('jw', v_of(45.2)), ('jh', v_of(50.0)), ('b3', v_of(53.15)), ('j2', v_of(55.55)),
         ('bg', v_of(57.5)), ('bt', v_of(59.88)), ('jc', T_F + 0.05)]
for (a, ta), (b, tb) in zip(VO_AT, VO_AT[1:]): assert ta + VO[a] <= tb + 0.15, (a, b, ta + VO[a], tb)
assert VO_AT[-1][1] + VO['jc'] <= TOTAL - 0.05, (VO_AT[-1][1] + VO['jc'], TOTAL)
SF = seg_at(T_F + 0.01); bx, by = to_screen(SF, BOUNCE, 0.0, BALL[1792])
exec(open('m23/_cap_block.py').read().replace("WD}/text.ass", "WD}/text.ass").replace('y = 1420', 'y = 1425').replace('#SLAMS#', '''
slam(0.0, T_P, "NO WAY THIS", 335, 80, 0, 0); slam(0.0, T_P, f"{{\\\\1c{LIMEa}}}COMES BACK?!", 428, 100, 0, 0)
ev.append(f"Dialogue: 2,{ts(T_P + 0.1)},{ts(T_R)},Tag,,0,0,0,,{{\\\\an5\\\\pos({OW//2},310)\\\\fs44\\\\fad(120,80)}} ONE RALLY · NO CUTS ")
slam(v_of(46.32), v_of(46.32) + 1.2, f"{{\\\\1c{LIMEa}}}GETS IT!", 590, 100, 120)
slam(v_of(60.02), v_of(60.02) + 1.2, f"{{\\\\1c{CORAL}}}GETS THROUGH!", 590, 100, 120)
slam(T_F, TOTAL, f"IN OR {{\\\\1c{LIMEa}}}OUT?", 362, 116, 0, 0)
slam(T_F + 0.05, T_R2 + 0.3, "LANDS HERE", int(by) - 95, 56, 80)
'''))
# ---- audio ---------------------------------------------------------------------------------------------
def mix(out):
    ins, fc, ch = ['-i', SRC], [], []
    for j, s in enumerate(L):
        if s['rate'] == 0: fc.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{s['dur']:.4f}[a{j}]"); ch.append(f'[a{j}]'); continue
        a, b = s['s0'], s['s0'] + s['dur'] * s['rate']; c = f"[0:a]atrim={a:.4f}:{b:.4f},asetpts=PTS-STARTPTS,aresample=48000,aformat=channel_layouts=stereo"
        c += f",asetrate={int(48000 * s['rate'])},aresample=48000" if s['rate'] < 0.6 else (f",atempo={s['rate']:.5f}" if abs(s['rate'] - 1) > 1e-3 else '')
        vol = 1.6 if s['k'] == 'P' else 0.9
        fc.append(c + f",volume={vol},apad,atrim=0:{s['dur']:.4f}[a{j}]"); ch.append(f'[a{j}]')
    fc.append(f"{''.join(ch)}concat=n={len(ch)}:v=0:a=1[court]"); k = 1; vl = []
    for key, t0 in VO_AT:
        ins += ['-i', f'{VD}/{key}.wav']; fc.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume=2.3,adelay={int(t0*1000)}|{int(t0*1000)}[v{k}]"); vl.append(f'[v{k}]'); k += 1
    fc.append(f"{''.join(vl)}amix=inputs={len(vl)}:normalize=0,apad=whole_dur={TOTAL:.3f},asplit=2[vo][key]")
    fx = [(f'{SFX}/whoosh.wav', T_P - 0.12, 0.35), (f'{SFX}/pop.wav', v_of(46.32), 0.3), (f'{SFX}/pop.wav', v_of(60.02), 0.3), (f'{SFX}/whoosh.wav', T_R - 0.1, 0.35),
          ('m23/sfx/subdrop.wav', 0.0, 0.25), (f'{SFX}/ding.wav', T_F, 0.25)]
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
OUT = 'm24/out/UnitedSets-Short-23-no-way-this-comes-back.mp4'
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', MIX, '-vf', f"subtitles={WD}/text.ass:fontsdir={FONTS}", '-map', '0:v', '-map', '1:a',
                '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', OUT], check=True)
json.dump({'video': OUT, 'aspect': '9:16', 'width': OW, 'height': OH, 'fps': FPS, 'duration': TOTAL, 'target_duration': [12, 60],
           'shots': [{'t0': round(s['t0'], 3), 'd': round(s['dur'], 3), 'kind': 'clip', 'trans': 'flash' if s['k'] in ('P', 'R') else 'cut'} for s in L],
           'vo': [{'line': j + 1, 'at': round(t0, 3), 'dur': VO[key], 'file': os.path.abspath(f'{VD}/{key}.wav')} for j, (key, t0) in enumerate(VO_AT)],
           'end_card': [TOTAL, TOTAL], 'ass': os.path.abspath(f'{WD}/text.ass'), 'safe_zone': {'top': 280, 'bottom': 1500, 'side': 60}, 'logo_until': TOTAL, 'surface': 'hard'},
          open(OUT.replace('.mp4', '.qc.json'), 'w'), indent=1)
print('wrote', OUT, round(TOTAL, 2))
