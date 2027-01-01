"""UnitedSets 2026 Wrapped, v2 motion edit: every champion of the year in ~95 s (9:16), Brian's voice-over, no music.
usage: python3.13 wrapped_2026_v2.py <work_dir>         full render (4 processes)
       PREVIEW=t1,t2,... python3.13 wrapped_2026_v2.py <work_dir>   stills only
work_dir holds cards.py (CARDS, SPORTSMANSHIP, PHOTOS, PHOTO_TAG), canva/*.png, big/<n>.jpg, fix/ph_<n>.jpg,
vo/v1..v13.wav (one Brian take) and extra Brian lines vo/<key>.wav with word timings in vo/x_words.json. Names live only in cards.py, never in the repo.
Pacing: cards come two at a time (1.75 s) or four at a time (3 s) so every player has time to find their own card, and
the voice runs through the whole film with no long silences. Motion language: 3D card swings with a whip blur, a kinetic name block under every champion (clip-up name, lime bar
wipe, typed division line), photos dropped in like prints, striped-slam transitions into season titles over
scrolling walls of that season's cards, a glitch-strobe cold open, and kinetic stat and end cards."""
import os, sys, math, json, subprocess, numpy as np
from multiprocessing import Pool
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
WD = sys.argv[1]; os.chdir(WD)
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ANTON = f'{REPO}/assets/story/fonts/Anton-Regular.ttf'; MONT = f'{REPO}/assets/story/fonts/Montserrat-800.ttf'
W, H, FPS = 1080, 1920, 30
NAVY, LIME, WHITE, BLACK, TEAL = (8, 24, 48), (212, 240, 60), (255, 255, 255), (0, 0, 0), (1, 74, 98)
SEASON = {'spring': ((40, 120, 60), (212, 240, 60)), 'summer': ((200, 120, 20), (255, 214, 90)), 'fall': ((150, 60, 20), (255, 170, 70))}
exec(open('cards.py').read())
PH = PHOTOS; TAG = globals().get('PHOTO_TAG') or {}
MONTHS = {'jan': 'JANUARY', 'apr': 'APRIL', 'may': 'MAY', 'aug': 'AUGUST', 'oct': 'OCTOBER'}
# ---- small helpers -------------------------------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)
def eout(x): x = clamp(x); return 1 - (1 - x) ** 3
def ein(x): x = clamp(x); return x ** 3
def eob(x):                                            # ease-out-back: overshoots a little, then settles
    x = clamp(x); c = 1.70158; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2
_F = {}
def font(path, size):
    if (path, size) not in _F: _F[(path, size)] = ImageFont.truetype(path, size)
    return _F[(path, size)]
_I = {}
def img(p):
    if p not in _I: _I[p] = Image.open(p).convert('RGB')
    return _I[p]
def cover(im, w, h, z=1.0, cx=0.5, cy=0.5):
    s = max(w / im.width, h / im.height) * z; nw, nh = int(im.width * s + 1), int(im.height * s + 1)
    im = im.resize((nw, nh), Image.LANCZOS if s < 1 else Image.BICUBIC); x = int((nw - w) * cx); y = int((nh - h) * cy); return im.crop((x, y, x + w, y + h))
_B = {}
def blurbg(p, dark=0.3):
    if (p, dark) not in _B:
        b = cover(img(p), W // 8, H // 8).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC); _B[(p, dark)] = ImageEnhance.Brightness(b).enhance(dark)
    return _B[(p, dark)].copy()
def photo_path(n): return f'fix/ph_{n}.jpg' if os.path.exists(f'fix/ph_{n}.jpg') else f'big/{n}.jpg'
LOGO = Image.open(f'{REPO}/assets/brand/unitedsets-logo.png').convert('RGBA')
def logo(im, size, cx, cy):
    lg = LOGO.resize((size, int(size * LOGO.height / LOGO.width)), Image.LANCZOS); im.paste(lg, (cx - lg.width // 2, cy - lg.height // 2), lg)
# moving diagonal lines and a vignette, laid over every background so all scenes share one texture
PER = 150
_st = Image.new('L', (W + PER, H), 0); _d = ImageDraw.Draw(_st)
for k in range(-16, 20): x = k * PER; _d.line([(x, H), (x + H * 0.45, 0)], fill=22, width=26)
STRIPES = _st
_yy, _xx = np.mgrid[0:H, 0:W]; _r = np.sqrt(((_xx - W / 2) / (W * 0.62)) ** 2 + ((_yy - H / 2) / (H * 0.62)) ** 2)
VIG = Image.fromarray((np.clip((_r - 0.55) / 0.6, 0, 1) * 150).astype(np.uint8)); del _yy, _xx, _r
def texture(im, t, color=LIME):
    off = int(t * 55) % PER; im.paste(Image.new('RGB', (W, H), color), (0, 0), STRIPES.crop((off, 0, off + W, H)))
    im.paste(Image.new('RGB', (W, H), BLACK), (0, 0), VIG)
def header(im):
    d = ImageDraw.Draw(im); f = font(MONT, 34); txt = 'UNITEDSETS · 2026 WRAPPED'
    tw = d.textlength(txt, font=f); x0 = (W - tw) / 2 - 26; d.rounded_rectangle([x0, 70, x0 + tw + 52, 128], radius=26, fill=LIME); d.text((W / 2, 99), txt, font=f, fill=TEAL, anchor='mm')
def smear(im, amt):                                    # horizontal whip blur, amt 0..1
    if amt <= 0.02: return im
    s = im.resize((max(8, int(W / (2 + 26 * amt))), H), Image.BILINEAR).resize((W, H), Image.BILINEAR); return Image.blend(im, s, min(0.92, amt))
def flash(im, a):
    return Image.blend(im, Image.new('RGB', (W, H), WHITE), clamp(a)) if a > 0.01 else im
# ---- kinetic type ----------------------------------------------------------------------------------------------
_TL = {}
def tlayer(txt, f, fill, stroke=0):
    key = (txt, f.path, f.size, fill, stroke)
    if key not in _TL:
        l, t, r, b = f.getbbox(txt, stroke_width=stroke); L = Image.new('RGBA', (r - l + 6, b - t + 6), (0, 0, 0, 0))
        ImageDraw.Draw(L).text((3 - l, 3 - t), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=BLACK); _TL[key] = L
    return _TL[key]
def rise(im, txt, f, fill, cx, cy, p, stroke=0):
    """clip-up reveal: the line slides up out of an invisible slot at its own baseline"""
    if p <= 0: return
    L = tlayer(txt, f, fill, stroke); w, h = L.size; dy = int((1 - eout(p)) * h)
    if h - dy <= 0: return
    c = L.crop((0, 0, w, h - dy)); im.paste(c, (int(cx - w / 2), int(cy - h / 2 + dy)), c)
def letters(im, txt, f, fill, cx, cy, u, stag=0.045, dur=0.24, stroke=10, track=0):
    """letter-by-letter slam: each letter drops in big and settles, staggered left to right"""
    adv = [f.getlength(txt[:i]) + track * i for i in range(len(txt) + 1)]; x0 = cx - adv[-1] / 2
    for i, ch in enumerate(txt):
        p = (u - i * stag) / dur
        if p <= 0 or ch == ' ': continue
        L = tlayer(ch, f, fill, stroke); s = 1.9 - 0.9 * eob(p)
        if abs(s - 1) > 0.01: L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.BILINEAR)
        if p < 0.35:
            L = L.copy(); L.putalpha(L.getchannel('A').point(lambda v, a=p / 0.35: int(v * a)))
        cxx = x0 + (adv[i] + adv[i + 1]) / 2 - track / 2; im.paste(L, (int(cxx - L.width / 2), int(cy - L.height / 2)), L)
def typed(dr, txt, f, fill, cx, cy, p, stroke=4):
    n = int(round(len(txt) * clamp(p)))
    if n: dr.text((cx - f.getlength(txt) / 2, cy), txt[:n], font=f, fill=fill, anchor='lm', stroke_width=stroke, stroke_fill=BLACK)
def nameblock(im, name, sub, u, num=None, y=1478):
    """the same name treatment under every champion: counter, clip-up name, lime bar wipe, typed division line"""
    if u <= 0: return
    dr = ImageDraw.Draw(im); nm = name.upper(); fs = 104
    while fs > 44 and font(ANTON, fs).getlength(nm) > 990: fs -= 4
    f = font(ANTON, fs)
    if num: rise(im, f'CHAMPION #{num}', font(MONT, 32), WHITE, W // 2, y - fs * 0.5 - 40, u / 0.2, stroke=3)
    rise(im, nm, f, WHITE, W // 2, y, (u - 0.04) / 0.24, stroke=5)
    tw = f.getlength(nm); p = eout((u - 0.14) / 0.26); yb = y + fs * 0.5 + 8
    if p > 0: dr.rectangle([W / 2 - tw / 2, yb, W / 2 - tw / 2 + tw * p, yb + 9], fill=LIME)
    typed(dr, sub, font(MONT, 40), LIME, W / 2, yb + 44, (u - 0.2) / 0.22)
# ---- perspective card swing --------------------------------------------------------------------------------------
def coeffs(dst, src):
    A = []
    for (x, y), (X, Y) in zip(dst, src): A += [[x, y, 1, 0, 0, 0, -X * x, -X * y], [0, 0, 0, x, y, 1, -Y * x, -Y * y]]
    return np.linalg.solve(np.array(A, float), np.array(src, float).reshape(8)).tolist()
def swing(im, L, theta, scale, cx, cy):
    """paste RGBA L rotated by theta (radians) about its vertical axis, scaled, centred on (cx, cy)"""
    w, h = L.width * scale, L.height * scale; f = 1.7 * w; q = []
    for x0 in (-w / 2, w / 2):
        X, Z = x0 * math.cos(theta), x0 * math.sin(theta); s = f / (f + Z); q.append((cx + X * s, h / 2 * s))
    quad = [(q[0][0], cy - q[0][1]), (q[1][0], cy - q[1][1]), (q[1][0], cy + q[1][1]), (q[0][0], cy + q[0][1])]
    x0, y0 = int(min(p[0] for p in quad)), int(min(p[1] for p in quad)); x1, y1 = int(max(p[0] for p in quad)) + 1, int(max(p[1] for p in quad)) + 1
    rel = [(px - x0, py - y0) for px, py in quad]
    out = L.transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, coeffs(rel, [(0, 0), (L.width, 0), (L.width, L.height), (0, L.height)]), Image.BILINEAR)
    im.paste(out, (x0, y0), out)
CARD_H, CARD_CY = 1150, 762
_C = {}
def cardL(p, hgt=CARD_H):
    if (p, hgt) not in _C:
        c = img(p); _C[(p, hgt)] = c.resize((int(hgt * c.width / c.height), hgt), Image.LANCZOS).convert('RGBA')
    return _C[(p, hgt)]
_SH = {}
def shadow(w, h, r=28):
    if (w, h) not in _SH:
        s = Image.new('L', (w + 4 * r, h + 4 * r), 0); ImageDraw.Draw(s).rectangle([2 * r, 2 * r, 2 * r + w, 2 * r + h], fill=170); _SH[(w, h)] = s.filter(ImageFilter.GaussianBlur(r))
    return _SH[(w, h)]
def drop(im, L, x, y, r=28):
    s = shadow(L.width, L.height, r); im.paste(Image.new('RGB', s.size, BLACK), (x - 2 * r + 14, y - 2 * r + 22), s); im.paste(L, (x, y), L)
def gloss(im, x, y, w, h, p):                          # a soft light band sweeping across a card
    if not 0 < p < 1: return
    band = Image.new('L', (w, h), 0); d = ImageDraw.Draw(band); bx = -w * 0.6 + p * w * 2.2
    for k, a in ((0, 34), (40, 52), (80, 34)): d.polygon([(bx + k, 0), (bx + k + 70, 0), (bx + k + 70 - h * 0.35, h), (bx + k - h * 0.35, h)], fill=a)
    im.paste(Image.new('RGB', (w, h), WHITE), (x, y), band)
PAIR_W, PAIR_H, PAIR_X, PAIR_Y = 508, 904, (W // 2 - 270, W // 2 + 270), (760, 900)   # the right card sits a little lower
_PC = {}
def pair_card(p):                                      # a card fitted into one half of the frame
    if p not in _PC:
        c = img(p); s = min(PAIR_W / c.width, PAIR_H / c.height); _PC[p] = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS).convert('RGBA')
    return _PC[p]
def minblock(im, name, sub, cx, u, y):
    """the name block at half width, for cards shown two at a time"""
    if u <= 0: return
    dr = ImageDraw.Draw(im); nm = name.upper(); fs = 66
    while fs > 34 and font(ANTON, fs).getlength(nm) > 496: fs -= 2
    f = font(ANTON, fs); rise(im, nm, f, WHITE, cx, y, u / 0.24, stroke=4)
    tw = f.getlength(nm); p = eout((u - 0.1) / 0.26); yb = y + fs * 0.5 + 6
    if p > 0: dr.rectangle([cx - tw / 2, yb, cx - tw / 2 + tw * p, yb + 7], fill=LIME)
    sf = font(MONT, 30)
    while sf.size > 20 and sf.getlength(sub) > 500: sf = font(MONT, sf.size - 2)
    typed(dr, sub, sf, LIME, cx, yb + 34, (u - 0.16) / 0.2, stroke=3)
def badge(dr, x, y, num, fg):
    dr.rounded_rectangle([x, y, x + 120, y + 52], radius=14, fill=fg); dr.text((x + 60, y + 26), f'#{num}', font=font(MONT, 32), fill=NAVY, anchor='mm')
# ---- timeline ----------------------------------------------------------------------------------------------------
S = []
BPM = float(os.environ.get('BPM', '96'))                             # every cut lands on a beat of a song at this tempo (0 = no snapping)
BEAT = 60 / BPM if BPM else 0                                        # 96 = Good as Hell, 103 = Levitating; the film starts on a beat
def q(d): return max(2, round(d / BEAT)) * BEAT if BEAT else d       # a segment lasts a whole number of beats, at least two
def add(d, kind, data=None): d = q(d); t0 = S[-1][0] + S[-1][1] if S else 0.0; S.append((t0, d, kind, data)); return t0
NUM = [0]
def nextnum(): NUM[0] += 1; return NUM[0]
def photo_data(n, nm, mo, tilt): return dict(path=photo_path(n), name=nm, sub=f"{TAG.get(n, 'CHAMPION')} · {mo} 2026", num=nextnum(), tilt=tilt)
TILT = [-2.2, 1.8, -1.4, 2.4, -1.9, 1.5]
PHOTO_D, PAIR_D, GRID_D, SOLO_D, SPORTS_D = map(q, (1.3, 1.75, 3.0, 1.3, 1.7))
INTRO = 3.7
add(INTRO, 'intro')
early = [(n, nm, 'JANUARY') for n, nm in PH['jan']] + [(n, nm, 'APRIL') for n, nm in PH['apr']]
t_early = S[-1][0] + S[-1][1]
for i, (n, nm, mo) in enumerate(early): add(PHOTO_D, 'photo', photo_data(n, nm, mo, TILT[i % 6]))
VEN = [(photo_path(PH['jan'][0][0]), 'OAK LANE'), ('canva/DAHJlkLgZNY_0001.png', 'CHELSEA PIERS'), ('canva/DAHO5WNbxqE_0005.png', 'VIP COUNTRY CLUB'), ('canva/DAHO5WNbxqE_0002.png', 'PELHAM BAY PARK'), ('canva/DAHZ50_qPB8_0019.png', 'MAMARONECK')]
t_ven = S[-1][0] + S[-1][1]
VEN_AT = [0.0, 1.28, 2.8, 4.6, 5.96, 7.26]                           # when vo/w3 names each venue (the year opened at Oak Lane), and its end
snap = (lambda x: round(x / BEAT) * BEAT) if BEAT else (lambda x: x)    # each venue card starts on the beat nearest its name
for k, (p, lab) in enumerate(VEN): add(snap(VEN_AT[k + 1]) - snap(VEN_AT[k]), 'venue', dict(path=p, name=lab, sub='2026 HOST VENUE', dir=1 if k % 2 == 0 else -1))
GRIDS = {'spring': (6, 16), 'summer': (3,), 'fall': (2, 14)}          # card index where a 2x2 grid of four begins; the rest come in pairs
MARK = {}
UNITS = {}                                                          # start time of every pair, grid or card, per season (the sportsmanship card is not one)
_may30 = [c for c in CARDS if c[1] == 'spring' and c[3].endswith('May 30–31')]
def sports(c): return bool(_may30) and c is _may30[-1]     # the sportsmanship award follows the last May 30–31 champion
def add_sports(name, dirn): add(SPORTS_D, 'card', dict(path=SPORTSMANSHIP[0], name=SPORTSMANSHIP[1], sub='SPORTSMANSHIP AWARD · MAY 30–31', num=None, dir=dirn, season=name))
def season(name, lead=(), tail=(), mark_grid=None, mark_tail=False):
    t0 = add(1.6, 'title', name); MARK[name] = t0
    for i, (n, nm, mo) in enumerate(lead): add(PHOTO_D, 'photo', photo_data(n, nm, mo, TILT[i % 6]))
    cs = [c for c in CARDS if c[1] == name]; i = 0; g = 0; dirn = 1; UNITS[name] = []
    while i < len(cs):
        UNITS[name].append(S[-1][0] + S[-1][1])
        if i in GRIDS[name] and i + 4 <= len(cs):
            tg = add(GRID_D, 'grid', dict(season=name, cards=[(c[0], nextnum()) for c in cs[i:i + 4]])); g += 1
            if mark_grid == g: MARK[name + '_grid'] = tg
            if any(sports(c) for c in cs[i:i + 4]): add_sports(name, 1)
            i += 4; continue
        nxt_grid = min([gi for gi in GRIDS[name] if gi > i] + [len(cs)])
        if i + 1 < nxt_grid:                                             # two cards side by side
            two = cs[i:i + 2]; add(PAIR_D, 'pair', dict(season=name, cards=[(c[0], c[2], c[3].upper(), nextnum()) for c in two]))
            if any(sports(c) for c in two): add_sports(name, dirn)
            i += 2; continue
        c = cs[i]; add(SOLO_D, 'card', dict(path=c[0], name=c[2], sub=c[3].upper(), num=nextnum(), dir=dirn, season=name)); dirn = -dirn
        if sports(c): add_sports(name, dirn); dirn = -dirn
        i += 1
    if mark_tail: MARK[name + '_tail'] = S[-1][0] + S[-1][1]
    for i, (n, nm, mo) in enumerate(tail): add(PHOTO_D, 'photo', photo_data(n, nm, mo, TILT[(i + 2) % 6]))
season('spring', lead=[(n, nm, 'MAY') for n, nm in PH['may']], mark_grid=1)
season('summer', tail=[(n, nm, 'AUGUST') for n, nm in PH['aug']], mark_tail=True)
season('fall', tail=[(n, nm, 'OCTOBER') for n, nm in PH['oct']], mark_grid=2, mark_tail=True)
t_spring, t_summer, t_fall = MARK['spring'], MARK['summer'], MARK['fall']
t_stat = add(4.0, 'stat'); t_fin = add(4.7, 'finale'); t_end = add(2.9, 'end')
TOTAL = S[-1][0] + S[-1][1]
# ---- voice ---------------------------------------------------------------------------------------------------------
TAKE = [('v1', 0.12, "This was UnitedSets... twenty twenty-six.", [(0.16, 0.32), (0.4, 0.48), (0.56, 1.8), (2.0, 2.24), (2.32, 3.32)]),
        ('v2', 3.56, "It started in January... and it never stopped.", [(3.6, 3.68), (3.76, 4.08), (4.16, 4.24), (4.32, 5.12), (5.28, 5.36), (5.44, 5.6), (5.76, 6.0), (6.08, 6.72)]),
        ('v3', 6.98, "Chelsea Piers. VIP Country Club. Pelham Bay Park. Mamaroneck.", [(7.04, 7.36), (7.52, 8.24), (8.48, 8.96), (9.04, 9.28), (9.36, 9.88), (10.08, 10.4), (10.48, 10.64), (10.72, 11.32), (11.52, 12.4)]),
        ('v4', 13.08, "Spring.", [(13.13, 13.44)]),
        ('v5', 13.84, "Every weekend, a new name on the board.", [(13.893, 14.0), (14.08, 14.6), (14.72, 14.8), (14.96, 15.04), (15.12, 15.28), (15.36, 15.44), (15.48, 15.52), (15.6, 16.16)]),
        ('v6', 16.44, "Summer.", [(16.48, 16.88)]),
        ('v7', 17.28, "The heat was on... and the trophies kept coming.", [(17.333, 17.36), (17.44, 17.6), (17.68, 17.84), (17.92, 18.48), (18.52, 18.56), (18.6, 18.64), (18.72, 19.2), (19.28, 19.44), (19.52, 19.92)]),
        ('v8', 20.56, "Fall.", [(20.64, 21.2)]),
        ('v9', 21.245, "And they finished strong.", [(21.26, 21.28), (21.36, 21.44), (21.68, 22.0), (22.24, 22.56)]),
        ('v10', 23.08, "More than fifty champions.", [(23.097, 23.12), (23.2, 23.44), (23.52, 23.76), (23.92, 24.88)]),
        ('v11', 24.935, "One community.", [(24.96, 25.12), (25.2, 26.16)]),
        ('v12', 26.86, "Congratulations to every champion... and every player who stepped on court this year.", [(26.93, 27.04), (27.12, 27.28), (27.36, 27.6), (27.68, 28.4), (28.52, 28.64), (28.72, 28.96), (29.04, 29.28), (29.36, 29.52), (29.6, 29.76), (29.84, 30.0), (30.12, 30.24), (30.32, 30.4), (30.48, 31.04)]),
        ('v13', 31.1, "See you in twenty twenty-seven.", [(31.12, 31.28), (31.32, 31.36), (31.44, 31.52), (31.6, 31.76), (31.84, 32.72)])]
EXTRA = [('w3', "Oak Lane... Chelsea Piers... VIP Country Club... Pelham Bay Park... Mamaroneck."), ('x1', "Match after match... title after title."), ('x2', "Singles. Doubles. Every draw."), ('x3', "Every single one of them... earned it."),
         ('y1', "The first champions of the year."), ('y3', "And one award for how you play the game."), ('y4', "Find your name. Find your friends."),
         ('y5', "The weekday summer series at VIP Country Club."), ('y7', "All the way into late October."),
         ('z1', "May and June... weekend after weekend."), ('z2', "From twelve and under... to eighteen and under."), ('z3', "Keep watching. Your card is coming."),
         ('z4', "And in August... even more trophies."), ('z6', "Pelham Bay Park in September."), ('z7', "Four flights... four champions."),
         ('z8', "Even the green ball players got their moment."), ('z9', "Pause it... and find yourself."), ('z10', "And October... closed out the season in style.")]
# every extra line is tied to what is on screen: the summer cards say VIP Club Weekday Summer Series, the first fall pair is at Pelham Bay
# Park, the first fall grid is the four L5 U14 flights, the next fall pairs hold the U10 green ball draws, the last fall pairs are October
XW = json.load(open('vo/x_words.json'))                 # word timings returned with each extra line
for k, txt in EXTRA: TAKE.append((k, 0.0, txt, [tuple(w) for w in XW[k]]))
DUR = {k: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'vo/{k}.wav'], capture_output=True, text=True).stdout) for k, *_ in TAKE}
SP, SU, FA = UNITS['spring'], UNITS['summer'], UNITS['fall']; t_tail_su, t_tail_fa = MARK['summer_tail'], MARK['fall_tail']
VO_AT = {'v1': 0.25, 'v2': t_early + 0.1, 'y1': t_early + 3.5, 'w3': t_ven + 0.02,
         'v4': t_spring + 0.08, 'v5': t_spring + 0.95, 'y4': SP[0] + 0.85, 'x1': SP[3] + 0.15, 'z1': SP[4] + 0.8, 'z2': SP[6] + 1.0, 'y3': SP[7] + GRID_D + 0.15, 'z3': SP[8] + 1.55,
         'v6': t_summer + 0.08, 'v7': t_summer + 0.95, 'y5': SU[1] + 0.55, 'z4': t_tail_su - 0.35, 'x2': t_tail_su + 2.7,
         'v8': t_fall + 0.08, 'v9': t_fall + 0.72, 'z6': FA[0] + 0.72, 'z7': FA[1] + 1.2, 'z8': FA[3] + 0.25, 'x3': FA[5] + 0.25, 'y7': FA[7] + 0.2, 'z9': FA[8] + 0.8, 'z10': t_tail_fa + 0.05,
         'v10': t_stat + 0.2, 'v11': t_stat + 2.25, 'v12': t_fin + 0.1, 'v13': t_end + 0.35}
order = sorted(VO_AT, key=VO_AT.get)
for a, b in zip(order, order[1:]): assert VO_AT[a] + DUR[a] <= VO_AT[b] + 0.05, (a, b, VO_AT[a] + DUR[a], VO_AT[b])
assert VO_AT['v13'] + DUR['v13'] <= TOTAL
WORDS = []
for k, st, txt, ws in TAKE:
    if k not in VO_AT: continue                                          # v3 (four venues) is replaced by w3 (five, from Oak Lane)
    for (a, b), w in zip(ws, txt.split()): WORDS.append((VO_AT[k] + a - st, VO_AT[k] + b - st, w, k))
def caption(im, t):
    cur = [w for w in WORDS if w[0] - 0.05 <= t < w[1] + 0.35]
    if not cur: return
    k = cur[-1][3]; line = [w for w in WORDS if w[3] == k]; i = max(j for j, w in enumerate(line) if w[0] - 0.05 <= t)
    d = ImageDraw.Draw(im); f = font(MONT, 56); sp = d.textlength(' ', font=f)
    def width(ws): return sum(d.textlength(w[2].upper(), font=f) for w in ws) + sp * (len(ws) - 1)
    a = max(0, min(i - 1, len(line) - 3)); win = line[a:a + 3]
    while len(win) > 1 and width(win) > 1000: win = win[1:] if win[0] is not line[i] else win[:-1]
    if width(win) > 1000: f = font(MONT, int(56 * 1000 / width(win)))
    x = (W - width(win)) / 2
    for w in win:
        d.text((x, 1800), w[2].upper(), font=f, fill=LIME if w is line[i] else WHITE, stroke_width=7, stroke_fill=BLACK, anchor='lm'); x += d.textlength(w[2].upper(), font=f) + sp
# ---- scenes ----------------------------------------------------------------------------------------------------------
ALL = [c[0] for c in CARDS] + [photo_path(n) for v in PH.values() for n, _ in v]
def collage(z, dark=0.55, cols=6, t=0.0):
    cw = W // cols; ch = int(cw * 1.5); rows = H // ch + 3; base = Image.new('RGB', (W, rows * ch), NAVY)
    for i in range(cols * rows):
        c = cover(img(ALL[(i * 7) % len(ALL)]), cw - 6, ch - 6, cy=0.3); base.paste(c, ((i % cols) * cw + 3, (i // cols) * ch + 3))
    return base
_COL = {}
def collage_frame(z, dark, t=0.0):
    if 'base' not in _COL: _COL['base'] = collage(1)
    base = _COL['base']; yoff = int(t * 40) % (int(W // 6 * 1.5)); b = base.crop((0, yoff, W, yoff + H))
    zw, zh = int(W / z), int(H / z); x0, y0 = (W - zw) // 2, (H - zh) // 2
    return ImageEnhance.Brightness(b.crop((x0, y0, x0 + zw, y0 + zh)).resize((W, H), Image.BILINEAR)).enhance(dark)
_WALL = {}
def wall(season, t):
    """three columns of the season's cards scrolling in alternate directions"""
    if season not in _WALL:
        cs = [c[0] for c in CARDS if c[1] == season]; cw, chh, gap = 352, 626, 14; cols = []
        for k in range(3):
            mine = cs[k::3] or cs; strip = Image.new('RGB', (cw, (chh + gap) * len(mine) * 2), NAVY)
            for j, p in enumerate(mine * 2): strip.paste(cover(img(p), cw, chh), (0, j * (chh + gap)))
            cols.append((strip, (chh + gap) * len(mine)))
        _WALL[season] = cols
    im = Image.new('RGB', (W, H), NAVY)
    for k, (strip, period) in enumerate(_WALL[season]):
        off = int((t * 260 * (1 if k % 2 else -1) + k * 211) % period)
        im.paste(strip.crop((0, off, 352, off + H)), (6 + k * 359, 0))
    return im
def slam_bars(im, p, color, n=8, out=False):
    """striped slam: bars race in from alternate sides (p 0->1); out=True retracts them the way they came"""
    if p <= 0 or p >= 1 and out: return im
    d = ImageDraw.Draw(im); bh = H / n
    for i in range(n):
        q = clamp((p - (n - 1 - i if out else i) * 0.045) / (1 - 0.045 * (n - 1))); e = ein(q) if out else eout(q)
        cov = W * (1 - e) if out else W * e; left = i % 2 == 0; col = color if i % 2 else NAVY
        if cov <= 0: continue
        d.rectangle([0, i * bh, cov, (i + 1) * bh + 1] if left else [W - cov, i * bh, W, (i + 1) * bh + 1], fill=col)
    return im
_PH = {}
def print_layer(path, tilt):
    """a photo as a print: white border, slight tilt, fitted to 900x1120"""
    if (path, tilt) not in _PH:
        ph = ImageEnhance.Color(img(path)).enhance(1.08); s = min(880 / ph.width, 1110 / ph.height)
        ph = ph.resize((int(ph.width * s), int(ph.height * s)), Image.LANCZOS); b = 14
        fr = Image.new('RGB', (ph.width + 2 * b, ph.height + 2 * b), WHITE); fr.paste(ph, (b, b))
        _PH[(path, tilt)] = fr.convert('RGBA').rotate(tilt, Image.BICUBIC, expand=True)
    return _PH[(path, tilt)]
def next_kind(seg):
    i = S.index(seg); return S[i + 1][2] if i + 1 < len(S) else None
def prev_seg(seg):
    i = S.index(seg); return S[i - 1] if i > 0 else None
STROBE = [photo_path(n) for n, _ in (PH['aug'] + PH['apr'] + PH['oct'])][:3] + [c[0] for c in CARDS[::9]][:4]
def render(t):
    seg = next((s for s in S if s[0] <= t < s[0] + s[1]), S[-1]); t0, d, kind, data = seg; u = t - t0
    if kind == 'intro':
        if u < 1.05:                                    # glitch strobe of champions
            k = min(int(u / 0.15), len(STROBE) - 1); lu = u - k * 0.15; c = img(STROBE[k])
            im = ImageEnhance.Brightness(cover(c, W, H, z=1.25 + 0.06 * lu / 0.15, cy=0.42)).enhance(0.9)
            if lu < 0.07:
                r, g, b = im.split(); sh = int(40 * (1 - lu / 0.07)); im = Image.merge('RGB', (r.transform(im.size, Image.AFFINE, (1, 0, sh, 0, 1, 0)), g, b.transform(im.size, Image.AFFINE, (1, 0, -sh, 0, 1, 0))))
                im = flash(im, 0.45 * (1 - lu / 0.07))
            im = smear(im, 0.5 * (1 - lu / 0.06) if lu < 0.06 else 0)
        else:
            v = u - 1.05; im = collage_frame(1.35 - 0.2 * ease(v / 2.6), 0.33, t); texture(im, t)
            logo(im, int(200 * eob(clamp(v / 0.35))) or 1, W // 2, 420) if v > 0 else None
            letters(im, 'UNITEDSETS', font(ANTON, 150), WHITE, W // 2, 1060, v, stag=0.035, stroke=8)
            letters(im, '2026', font(ANTON, 380), LIME, W // 2, 770, v - 1.25, stag=0.08, dur=0.3, stroke=12)
            rise(im, 'W R A P P E D', font(MONT, 80), WHITE, W // 2, 1235, (v - 1.85) / 0.3, stroke=6)
            im = flash(im, 0.6 * (1 - v / 0.1)) if v < 0.1 else im
            if v > 2.45: im = slam_bars(im, (v - 2.45) / 0.2, TEAL)
    elif kind == 'photo':
        bg = blurbg(data['path'], 0.3); texture(bg, t); im = bg
        if prev_seg(seg)[2] == 'intro' and u < 0.22: im = slam_bars(im, u / 0.22, TEAL, out=True)
        L = print_layer(data['path'], data['tilt']); p = clamp(u / 0.32); sc = (0.9 + 0.1 * eout(p)) * (1 + 0.03 * u / d)
        if abs(sc - 1) > 0.004: L = L.resize((int(L.width * sc), int(L.height * sc)), Image.BILINEAR)
        x = W // 2 - L.width // 2; y = 760 - L.height // 2 + int((1 - eout(p)) * 340)
        drop(im, L, x, y, r=26)
        nameblock(im, data['name'], data['sub'], u - 0.18, data['num'])
        im = flash(im, 0.35 * (1 - u / 0.07)) if u < 0.07 else im
    elif kind in ('card', 'venue'):
        im = blurbg(data['path'], 0.28); texture(im, t, SEASON.get(data.get('season'), (TEAL, LIME))[1])
        pv = prev_seg(seg); L = cardL(data['path']); dirn = data['dir']
        if pv and pv[2] in ('card', 'venue') and u < 0.16:   # previous card whips out the other way
            PL = cardL(pv[3]['path']); x = W // 2 - PL.width // 2 - int(dirn * ein(u / 0.16) * 1000); im.paste(PL, (x, CARD_CY - CARD_H // 2), PL)
        p = clamp(u / 0.3); e = eout(p)
        if p < 1: swing(im, L, dirn * (1 - e) * math.radians(78), 0.84 + 0.16 * e, W / 2 + dirn * (1 - e) * 460, CARD_CY)
        else:
            sc = 1 + 0.035 * (u - 0.3) / d; LL = L.resize((int(L.width * sc), int(L.height * sc)), Image.BILINEAR) if sc > 1.004 else L
            x, y = W // 2 - LL.width // 2, CARD_CY - LL.height // 2; drop(im, LL, x, y); gloss(im, x, y, LL.width, LL.height, (u - 0.32) / 0.4)
        if kind == 'venue':
            f = font(ANTON, 118); letters(im, data['name'], f, WHITE, W // 2, 1490, u - 0.12, stag=0.03, stroke=9)
            typed(ImageDraw.Draw(im), data['sub'], font(MONT, 40), LIME, W / 2, 1590, (u - 0.35) / 0.3)
        else: nameblock(im, data['name'], data['sub'], u - 0.16, data['num'])
        im = smear(im, 0.9 * (1 - u / 0.12)) if u < 0.12 else im
    elif kind == 'pair':
        bg, fg = SEASON[data['season']]; im = blurbg(data['cards'][0][0], 0.26); texture(im, t, fg)
        pv = prev_seg(seg)
        if pv and pv[2] == 'pair' and u < 0.16:            # the last pair lifts away as the new one swings in
            for k, (pp, *_r) in enumerate(pv[3]['cards']):
                L = pair_card(pp); im.paste(L, (PAIR_X[k] - L.width // 2, PAIR_Y[k] + (PAIR_H - L.height) * 2 // 5 - L.height // 2 - int(ein(u / 0.16) * 1500)), L)
        dr = ImageDraw.Draw(im)
        for k, (pp, nm, sub, num) in enumerate(data['cards']):
            pu = u - 0.1 * k
            if pu <= 0: continue
            L = pair_card(pp); cx, cy = PAIR_X[k], PAIR_Y[k] + (PAIR_H - L.height) * 2 // 5; dirn = -1 if k == 0 else 1; p = clamp(pu / 0.28); e = eout(p)   # shorter cards sit lower
            if p < 1: swing(im, L, dirn * (1 - e) * math.radians(70), 0.86 + 0.14 * e, cx + dirn * (1 - e) * 320, cy)
            else:
                sc = 1 + 0.03 * (pu - 0.28) / d; LL = L.resize((int(L.width * sc), int(L.height * sc)), Image.BILINEAR) if sc > 1.004 else L
                x, y = cx - LL.width // 2, cy - LL.height // 2; drop(im, LL, x, y, r=22); gloss(im, x, y, LL.width, LL.height, (pu - 0.3) / 0.4)
            if pu > 0.25: badge(dr, cx - L.width // 2 - 8, cy - L.height // 2 - 8, num, fg)
            minblock(im, nm, sub, cx, pu - 0.14, cy + L.height // 2 + 78)
        im = smear(im, 0.6 * (1 - u / 0.1)) if u < 0.1 else im
    elif kind == 'grid':
        bg, fg = SEASON[data['season']]; im = Image.new('RGB', (W, H), tuple(int(v * 0.45) for v in bg)); texture(im, t, fg)
        cw = 440; chh = int(cw * 1672 / 941); xs = (W // 2 - cw - 14, W // 2 + 14); ys = (190, 190 + chh + 28)
        dr = ImageDraw.Draw(im)
        for i, (p, num) in enumerate(data['cards']):
            pu = u + 0.06 - i * 0.17
            if pu <= 0: continue
            s = eob(clamp(pu / 0.32)); L = cardL(p, chh)
            if s < 0.995: L = L.resize((max(1, int(L.width * s)), max(1, int(L.height * s))), Image.BILINEAR)
            cx, cy = xs[i % 2] + cw // 2, ys[i // 2] + chh // 2; drop(im, L, cx - L.width // 2, cy - L.height // 2, r=20)
            if pu > 0.25:
                bx, by = xs[i % 2] - 8, ys[i // 2] - 8; dr.rounded_rectangle([bx, by, bx + 120, by + 52], radius=14, fill=fg); dr.text((bx + 60, by + 26), f'#{num}', font=font(MONT, 32), fill=NAVY, anchor='mm')
        z = 1.0 + 0.05 * u / d; zw, zh = int(W / z), int(H / z)            # slow push so the grid never sits still
        im = im.crop(((W - zw) // 2, (H - zh) // 2, (W - zw) // 2 + zw, (H - zh) // 2 + zh)).resize((W, H), Image.BILINEAR)
        im = flash(im, 0.4 * (1 - u / 0.08)) if u < 0.08 else im
    elif kind == 'title':
        bg, fg = SEASON[data]; im = Image.blend(wall(data, t), Image.new('RGB', (W, H), bg), 0.72); texture(im, t, fg)
        z = 1.0 + 0.04 * u / d
        if z > 1.004: zw, zh = int(W / z), int(H / z); im = im.crop(((W - zw) // 2, (H - zh) // 2, (W - zw) // 2 + zw, (H - zh) // 2 + zh)).resize((W, H), Image.BILINEAR)
        letters(im, data.upper(), font(ANTON, 300), fg, W // 2, 880, u - 0.12, stag=0.05, stroke=12)
        rise(im, '2026 CHAMPIONS', font(MONT, 70), WHITE, W // 2, 1110, (u - 0.5) / 0.25, stroke=6)
        im = slam_bars(im, u / 0.3, fg, out=True)
    elif kind == 'stat':
        im = collage_frame(1.0 + 0.05 * u / d, 0.26, t); texture(im, t)
        n = int(round(50 * ease(u / 1.1))); dr = ImageDraw.Draw(im); dr.text((W // 2, 760), f'{n}+', font=font(ANTON, 420), fill=LIME, stroke_width=12, stroke_fill=BLACK, anchor='mm')
        letters(im, 'CHAMPIONS', font(ANTON, 160), WHITE, W // 2, 1010, u - 0.9, stag=0.04, stroke=8)
        letters(im, 'ONE COMMUNITY', font(ANTON, 120), LIME, W // 2, 1250, u - 2.05, stag=0.035, stroke=7)
        if u < 0.3: im = slam_bars(im, u / 0.3, TEAL, out=True)
    elif kind == 'finale':
        im = collage_frame(1.9 - 0.9 * ease(u / d), 0.55 + 0.2 * ease(u / d), t); texture(im, t)
        a = eout((u - 0.2) / 0.3)
        if a > 0: band = Image.new('L', (W, 300), int(170 * a)); im.paste(Image.new('RGB', (W, 300), BLACK), (0, 770), band.filter(ImageFilter.GaussianBlur(0)))
        rise(im, 'CONGRATULATIONS', font(ANTON, 130), WHITE, W // 2, 860, (u - 0.35) / 0.3, stroke=8)
        rise(im, 'TO EVERY CHAMPION', font(MONT, 64), LIME, W // 2, 990, (u - 0.75) / 0.3, stroke=6)
    else:
        im = Image.new('RGB', (W, H), NAVY); dr = ImageDraw.Draw(im)
        for k in range(14): dr.line([(-300 + k * 150 + u * 120, 0), (k * 150 - 1100 + u * 120, H)], fill=(14, 34, 64), width=36)
        logo(im, int(420 * eob(clamp(u / 0.4)) + 40 * u / d) or 1, W // 2, 640)
        rise(im, 'SEE YOU IN', font(ANTON, 130), WHITE, W // 2, 1080, (u - 0.3) / 0.25)
        letters(im, '2027', font(ANTON, 260), LIME, W // 2, 1260, u - 0.55, stag=0.07, stroke=0)
        typed(ImageDraw.Draw(im), 'unitedsets.com', font(MONT, 56), WHITE, W / 2, 1480, (u - 1.0) / 0.4, stroke=0)
        im = flash(im, 0.5 * (1 - u / 0.1)) if u < 0.1 else im
    nk = next_kind(seg)
    if nk == 'title' and kind != 'intro' and u > d - 0.3: im = slam_bars(im, (u - (d - 0.3)) / 0.3, SEASON[S[S.index(seg) + 1][3]][1])
    if nk == 'stat' and u > d - 0.3: im = slam_bars(im, (u - (d - 0.3)) / 0.3, TEAL)
    header(im); caption(im, t); return im
if __name__ == '__main__':
    if os.environ.get('PREVIEW'):
        for x in os.environ['PREVIEW'].split(','): render(float(x)).save(f'pv_{float(x):05.2f}.jpg', quality=88)
        print('TOTAL', round(TOTAL, 2), {k: round(v, 2) for k, v in MARK.items()}, 'stat', round(t_stat, 2), 'champions numbered', NUM[0]); sys.exit()
    if os.environ.get('PLAN'):
        for s in S: print(f'{s[0]:6.2f} {s[1]:4.2f} {s[2]:7} ' + (s[3] if isinstance(s[3], str) else str((s[3] or {}).get('num', '')) if isinstance(s[3], dict) else ''))
        print('VO', {k: round(v, 2) for k, v in VO_AT.items()})
        ends = sorted((VO_AT[k], VO_AT[k] + DUR[k], k) for k in VO_AT); gaps = [(round(b[0] - a[1], 2), a[2], b[2]) for a, b in zip(ends, ends[1:])]
        print('longest silences', sorted(gaps, reverse=True)[:6], 'voice covers', round(sum(e - s0 for s0, e, _ in ends) / TOTAL * 100), '%'); sys.exit()
    os.makedirs('out2', exist_ok=True); NF = int(round(TOTAL * FPS)); K = 4; cuts = [NF * k // K for k in range(K + 1)]
    def chunk(k):
        ff = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                               '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-threads', '2', f'out2/seg{k}.mp4'], stdin=subprocess.PIPE)
        for i in range(cuts[k], cuts[k + 1]): ff.stdin.write(render(i / FPS).tobytes())
        ff.stdin.close(); ff.wait(); return k
    VID = 'out2/video.mp4'
    if not (os.environ.get('AUDIO_ONLY') and os.path.exists(VID)):        # AUDIO_ONLY=1 re-mixes the sound over the last picture render
        with Pool(K) as pool: pool.map(chunk, range(K))
        open('out2/list.txt', 'w').write(''.join(f"file 'seg{k}.mp4'\n" for k in range(K)))
        subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', 'out2/list.txt', '-c', 'copy', VID], check=True)
    # ---- audio: voice, whooshes on every card, pops on grid cards, riser + sub drop into each season, applause under the finale
    for k in VO_AT:                                                      # never mix a silent voice file (QC loudness can still pass on the sfx alone)
        mv = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', f'vo/{k}.wav', '-af', 'volumedetect', '-f', 'null', '-'], capture_output=True, text=True).stderr
        assert float(mv[mv.index('mean_volume:') + 12:].split()[0]) > -45, f'vo/{k}.wav is silent'
    SFX = f'{REPO}/tools/rally-short/sfx'; SFX2 = f'{REPO}/assets/story/sfx'
    ins, fc, lab = [], [], []
    for k in VO_AT: ins += ['-i', f'vo/{k}.wav']; j = len(ins) // 2 - 1; ms = int(VO_AT[k] * 1000); fc.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume=2.0,adelay={ms}|{ms}[a{j}]'); lab.append(f'[a{j}]')
    fx = [(f'{SFX}/pop.wav', k * 0.15, 0.22) for k in range(7)] + [(f'{SFX}/subdrop.wav', 1.05 + 1.25, 0.45), (f'{SFX}/subdrop.wav', 0.0, 0.3)]
    for s in S:
        if s[2] in ('card', 'venue'): fx.append((f'{SFX2}/whip.wav', s[0] - 0.03, 0.16))
        if s[2] == 'photo': fx.append((f'{SFX2}/shutter-modern.wav', s[0], 0.18))
        if s[2] == 'pair': fx += [(f'{SFX2}/whip.wav', s[0] - 0.03, 0.14), (f'{SFX2}/whip.wav', s[0] + 0.07, 0.11)]
        if s[2] == 'grid': fx += [(f'{SFX}/pop.wav', s[0] + max(0, i * 0.17 - 0.06), 0.3) for i in range(4)]
        if s[2] == 'title': fx += [(f'{SFX}/riser.wav', s[0] - 1.6, 0.18), (f'{SFX}/subdrop.wav', s[0], 0.42)]
    fx += [(f'{SFX}/ding.wav', t_stat + 1.1, 0.3), (f'{SFX}/applause.wav', t_fin + 0.4, 0.22), (f'{SFX}/whoosh.wav', t_end - 0.12, 0.45), (f'{SFX}/subdrop.wav', t_end, 0.35)]
    for path, x, g in fx:
        ins += ['-i', path]; j = len(ins) // 2 - 1; ms = int(max(0, x) * 1000); fc.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={ms}|{ms}[a{j}]'); lab.append(f'[a{j}]')
    fc.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,alimiter=limit=0.5:attack=3:release=60:level=false,apad=whole_dur={TOTAL:.3f},atrim=0:{TOTAL:.3f}[m]")
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[m]', '-ar', '48000', '-ac', '2', 'out2/mix_raw.wav'], check=True)
    # loudness: measured gain to -14 LUFS, then two limiters (the second oversampled) keep true peak under -1.5 dBTP
    m = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', 'out2/mix_raw.wav', '-af', 'ebur128', '-f', 'null', '-'], capture_output=True, text=True).stderr
    gain = -14.0 - float(m[m.rindex('I:'):].split()[1])
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', 'out2/mix_raw.wav', '-af', f'volume={gain:.2f}dB,alimiter=limit=0.79:attack=1:release=40:level=false,aresample=192000,alimiter=limit=0.8:level=false,aresample=48000', 'out2/mix.wav'], check=True)
    OUT = f'out2/UnitedSets-2026-Wrapped-{int(BPM)}bpm.mp4' if BPM else 'out2/UnitedSets-2026-Wrapped-v2.mp4'
    subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', 'out2/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', OUT], check=True)
    print('wrote', OUT, round(TOTAL, 2))
