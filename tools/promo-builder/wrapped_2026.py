"""UnitedSets 2026 Wrapped: every champion of the year in ~69 s (9:16), Brian's voice-over, no music (the client adds it).
usage: python3.13 wrapped_2026.py <work_dir>
work_dir holds: cards.py (CARDS list: file, season, name, label; SPORTSMANSHIP), canva/*.png (Canva champion cards),
big/<n>.jpg (Drive "UnitedSets winners assets" photos by list number), vo/v1..v13.wav (cut from one Brian take).
Names appear because they are printed on the Canva cards (client OK, Dec 31). Nothing claims who won beyond the cards."""
import os, sys, math, json, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
WD = sys.argv[1]; os.chdir(WD)
REPO = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
ANTON = f'{REPO}/assets/story/fonts/Anton-Regular.ttf'; MONT = f'{REPO}/assets/story/fonts/Montserrat-800.ttf'
W, H, FPS = 1080, 1920, 30
NAVY, LIME, WHITE, BLACK, TEAL = (8, 24, 48), (212, 240, 60), (255, 255, 255), (0, 0, 0), (1, 74, 98)
SEASON = {'spring': ((40, 120, 60), (212, 240, 60)), 'summer': ((200, 120, 20), (255, 214, 90)), 'fall': ((150, 60, 20), (255, 170, 70))}
exec(open('cards.py').read())
F = {}
def font(path, size):
    if (path, size) not in F: F[(path, size)] = ImageFont.truetype(path, size)
    return F[(path, size)]
LOGO = Image.open(f'{REPO}/assets/brand/unitedsets-logo.png').convert('RGBA')
_img = {}
def img(p):
    if p not in _img: _img[p] = Image.open(p).convert('RGB')
    return _img[p]
# ---- voice lines: (key, start, words relative to the line) --------------------------------------------------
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
DUR = {k: float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f'vo/{k}.wav'], capture_output=True, text=True).stdout) for k, *_ in TAKE}
# ---- timeline ------------------------------------------------------------------------------------------------
S = []                                                   # (t0, dur, kind, data)
def add(d, kind, data=None): t0 = S[-1][0] + S[-1][1] if S else 0.0; S.append((t0, d, kind, data)); return t0
add(3.6, 'intro')
# photos without a Canva card: PHOTOS in cards.py gives each section's (photo number, name); names stay out of the repo.
# Every section keeps its original total time (the voice-over is keyed to section starts), shared by however many photos remain.
PH = globals().get('PHOTOS') or {'jan': [(1, ''), (4, '')], 'apr': [(n, '') for n in (5, 6, 8, 9)], 'may': [(11, ''), (16, '')],
                                 'aug': [(n, '') for n in (37, 41, 44, 47, 50, 57, 58)], 'oct': [(n, '') for n in (72, 74, 75, 76, 78, 80)]}
TAG = globals().get('PHOTO_TAG') or {}
early = [(n, nm, 'JANUARY') for n, nm in PH['jan']] + [(n, nm, 'APRIL') for n, nm in PH['apr']]
for n, nm, mo in early: add(3.5 / len(early), 'photo', (n, mo, nm))          # Drive #2 and #3 carry the phone's 'AI-generated content' label: not used
VEN = [(f'canva/DAHJlkLgZNY_0001.png', 'CHELSEA PIERS'), (f'canva/DAHO5WNbxqE_0005.png', 'VIP COUNTRY CLUB'), (f'canva/DAHO5WNbxqE_0002.png', 'PELHAM BAY PARK'), (f'canva/DAHZ50_qPB8_0019.png', 'MAMARONECK')]
t_ven = add(1.46, 'venue', VEN[0]); add(1.6, 'venue', VEN[1]); add(1.44, 'venue', VEN[2]); add(1.25, 'venue', VEN[3])
count = 0
def run(season, extra_photos=(), lead_photos=(), photo_time=None):
    global count
    add(1.0, 'title', season)
    for n, lab, nm in lead_photos: add(0.9 / len(lead_photos), 'photo', (n, lab, nm))
    cs = [c for c in CARDS if c[1] == season]
    for i, c in enumerate(cs):
        count += 1; add(0.6, 'card', (c, count))
        if season == 'spring' and c[3].endswith('May 30–31') and c[2] == 'Isabella Rios': add(0.6, 'card', ((SPORTSMANSHIP[0], season, SPORTSMANSHIP[1], SPORTSMANSHIP[2]), None))
    for n, lab, nm in extra_photos: add(photo_time / len(extra_photos), 'photo', (n, lab, nm))
# section lengths as first cut: fall held 23 cards + 3.15 s of photos; extra fall cards come out of the photo time
FALL_CARDS0 = 23
t_spring = S[-1][0] + S[-1][1]; run('spring', lead_photos=[(n, 'MAY', nm) for n, nm in PH['may']])
t_summer = S[-1][0] + S[-1][1]; run('summer', [(n, 'AUGUST', nm) for n, nm in PH['aug']], photo_time=4.05)   # 36/53 repeat a champion shown in 37/47
t_fall = S[-1][0] + S[-1][1]; run('fall', [(n, 'OCTOBER', nm) for n, nm in PH['oct']],
                                  photo_time=3.15 - 0.6 * (sum(c[1] == 'fall' for c in CARDS) - FALL_CARDS0))   # 77 repeats the champion in 78
t_stat = add(3.9, 'stat'); t_col = add(4.4, 'collage'); t_end = add(2.4, 'end')
TOTAL = t_end + 2.4
VO_AT = {'v1': 0.25, 'v2': 3.75, 'v3': t_ven + 0.02, 'v4': t_spring + 0.08, 'v5': t_spring + 1.35, 'v6': t_summer + 0.08, 'v7': t_summer + 1.3,
         'v8': t_fall + 0.08, 'v9': t_fall + 1.3, 'v10': t_stat + 0.2, 'v11': t_stat + 2.25, 'v12': t_col + 0.1, 'v13': t_end + 0.35}
keys = [k for k, *_ in TAKE]
for a, b in zip(keys, keys[1:]): assert VO_AT[a] + DUR[a] <= VO_AT[b] + 0.05, (a, b)
assert VO_AT['v13'] + DUR['v13'] <= TOTAL
WORDS = []                                             # (t0, t1, word, line) on the output clock
for k, st, txt, ws in TAKE:
    toks = txt.split()
    for (a, b), w in zip(ws, toks): WORDS.append((VO_AT[k] + a - st, VO_AT[k] + b - st, w, k))
# ---- drawing helpers -----------------------------------------------------------------------------------------
def ease(x): x = min(max(x, 0), 1); return x * x * (3 - 2 * x)
def cover(im, w, h, z=1.0, cx=0.5, cy=0.5):
    s = max(w / im.width, h / im.height) * z; nw, nh = int(im.width * s + 1), int(im.height * s + 1)
    im = im.resize((nw, nh), Image.LANCZOS if s < 1 else Image.BICUBIC); x = int((nw - w) * cx); y = int((nh - h) * cy); return im.crop((x, y, x + w, y + h))
def blurbg(im, dark=0.32):
    b = cover(im, W // 8, H // 8).filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC); return ImageEnhance.Brightness(b).enhance(dark)
def ctext(d, y, txt, f, fill, stroke=0, sf=BLACK, anchor='mm'):
    d.text((W // 2, y), txt, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)
def header(im, label=None):
    d = ImageDraw.Draw(im); f = font(MONT, 34); txt = 'UNITEDSETS · 2026 WRAPPED'
    tw = d.textlength(txt, font=f); x0 = (W - tw) / 2 - 26; d.rounded_rectangle([x0, 70, x0 + tw + 52, 128], radius=26, fill=LIME); d.text((W / 2, 99), txt, font=f, fill=TEAL, anchor='mm')
def caption(im, t):
    cur = [w for w in WORDS if w[0] - 0.05 <= t < w[1] + 0.35]
    if not cur: return
    k = cur[-1][3]; line = [w for w in WORDS if w[3] == k]; i = max(j for j, w in enumerate(line) if w[0] - 0.05 <= t)
    # show the spoken word with its neighbours, as many as fit in 1000 px (at most 3)
    d = ImageDraw.Draw(im); f = font(MONT, 60); sp = d.textlength(' ', font=f)
    def width(ws): return sum(d.textlength(w[2].upper(), font=f) for w in ws) + sp * (len(ws) - 1)
    a = max(0, min(i - 1, len(line) - 3)); win = line[a:a + 3]
    while len(win) > 1 and width(win) > 1000:
        win = win[1:] if win[0] is not line[i] else win[:-1]
    if width(win) > 1000: f = font(MONT, int(60 * 1000 / width(win)))
    x = (W - width(win)) / 2
    for w in win:
        d.text((x, 1790), w[2].upper(), font=f, fill=LIME if w is line[i] else WHITE, stroke_width=7, stroke_fill=BLACK, anchor='lm'); x += d.textlength(w[2].upper(), font=f) + sp
def logo(im, size, cx, cy):
    lg = LOGO.resize((size, int(size * LOGO.height / LOGO.width)), Image.LANCZOS); im.paste(lg, (cx - lg.width // 2, cy - lg.height // 2), lg)
ALL = [c[0] for c in CARDS]
def collage(z, dark=0.55, cols=6):
    cw = W // cols; ch = int(cw * 1.5); rows = H // ch + 2; base = Image.new('RGB', (W, rows * ch), NAVY)
    for i in range(cols * rows):
        c = cover(img(ALL[(i * 7) % len(ALL)]), cw - 6, ch - 6, cy=0.3); base.paste(c, ((i % cols) * cw + 3, (i // cols) * ch + 3))
    base = base.crop((0, 0, W, H)); zw, zh = int(W / z), int(H / z); x0, y0 = (W - zw) // 2, (H - zh) // 2
    return ImageEnhance.Brightness(base.crop((x0, y0, x0 + zw, y0 + zh)).resize((W, H), Image.BICUBIC)).enhance(dark)
_col = {}
def render(t):
    seg = next((s for s in S if s[0] <= t < s[0] + s[1]), S[-1]); t0, d, kind, data = seg; u = t - t0; p = u / d
    if kind == 'intro':
        im = collage(1.25 - 0.15 * p, 0.35); dr = ImageDraw.Draw(im)
        sc = 1 + 0.25 * (1 - ease(u / 0.5)); f = font(ANTON, int(380 * sc)); ctext(dr, 780, '2026', f, LIME, 10)
        ctext(dr, 1060, 'UNITEDSETS', font(ANTON, 150), WHITE, 8); ctext(dr, 1230, 'W R A P P E D', font(MONT, 80), WHITE, 6)
        logo(im, 200, W // 2, 420)
    elif kind == 'photo':
        # the whole photo, never cropped or stretched: fitted to the frame width over a blurred copy of itself
        n, lab, nm = data; ph = ImageEnhance.Color(img(f'fix/ph_{n}.jpg' if os.path.exists(f'fix/ph_{n}.jpg') else f'big/{n}.jpg')).enhance(1.08); im = blurbg(ph, 0.4)
        z = 1.0 + 0.03 * p; s = min(1040 / ph.width, 1440 / ph.height) * z
        pp = ph.resize((int(ph.width * s), int(ph.height * s)), Image.LANCZOS); x0, y0 = (W - pp.width) // 2, 900 - pp.height // 2
        im.paste(pp, (x0, y0)); dr = ImageDraw.Draw(im); dr.rectangle([x0 - 4, y0 - 4, x0 + pp.width + 3, y0 + pp.height + 3], outline=LIME, width=4)
        if nm:   # name bar: the champion's name, then what they won and when
            dr.rectangle([0, 1612, W, 1750], fill=(0, 0, 0)); fs = 86
            while fs > 40 and dr.textlength(nm.upper(), font=font(ANTON, fs)) > 1010: fs -= 2
            ctext(dr, 1660, nm.upper(), font(ANTON, fs), WHITE); ctext(dr, 1722, f"{TAG.get(n, 'CHAMPION')} · {lab}", font(MONT, 38), LIME)
        else: dr.rectangle([0, 1640, W, 1740], fill=(0, 0, 0)); ctext(dr, 1690, lab, font(ANTON, 96), LIME)
        header(im)
    elif kind == 'venue':
        card, lab = data; c = img(card); im = blurbg(c, 0.3); s = min(880 / c.width, 1250 / c.height) * (1.0 + 0.04 * p)
        cc = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS); im.paste(cc, ((W - cc.width) // 2, 230))
        dr = ImageDraw.Draw(im); sc = 1 + 0.3 * (1 - ease(u / 0.18)); f = font(ANTON, int(118 * sc)); ctext(dr, 1625, lab, f, WHITE, 9); header(im)
    elif kind == 'title':
        bg, fg = SEASON[data]; im = Image.new('RGB', (W, H), bg); dr = ImageDraw.Draw(im)
        for k in range(12): dr.line([(-200 + k * 160 + u * 300, 0), (k * 160 - 900 + u * 300, H)], fill=tuple(min(255, v + 18) for v in bg), width=40)
        sc = 0.8 + 0.2 * ease(u / 0.25); ctext(dr, 900, data.upper(), font(ANTON, int(300 * sc)), fg, 12); ctext(dr, 1130, '2026 CHAMPIONS', font(MONT, 70), WHITE, 6); header(im)
    elif kind == 'card':
        (cpath, season, name, lab), num = data; c = img(cpath); im = blurbg(c, 0.35); bg, fg = SEASON[season]
        sc = 1.0 + 0.10 * (1 - ease(u / 0.14)); s = min(940 / c.width, 1460 / c.height) * sc
        cc = c.resize((int(c.width * s), int(c.height * s)), Image.LANCZOS); im.paste(cc, ((W - cc.width) // 2, 960 - cc.height // 2 - 20))
        if u < 0.08: im = Image.blend(im, Image.new('RGB', (W, H), WHITE), 0.35 * (1 - u / 0.08))
        dr = ImageDraw.Draw(im); header(im)
        if num: dr.rounded_rectangle([700, 1708, 1040, 1768], radius=14, fill=fg); dr.text((870, 1738), f'CHAMPION #{num}', font=font(MONT, 34), fill=NAVY, anchor='mm')
        else: dr.rounded_rectangle([640, 1708, 1040, 1768], radius=14, fill=WHITE); dr.text((840, 1738), 'SPORTSMANSHIP', font=font(MONT, 34), fill=NAVY, anchor='mm')
    elif kind == 'stat':
        im = collage(1.0 + 0.05 * p, 0.28); dr = ImageDraw.Draw(im)
        n = int(round(50 * ease(u / 1.1))); ctext(dr, 760, f'{n}+', font(ANTON, 420), LIME, 12); ctext(dr, 1010, 'CHAMPIONS', font(ANTON, 160), WHITE, 8)
        if u > 2.0: ctext(dr, 1250, 'ONE COMMUNITY', font(ANTON, int(120 * (1 + 0.2 * (1 - ease((u - 2.0) / 0.2))))), LIME, 7)
        header(im)
    elif kind == 'collage':
        im = collage(1.9 - 0.9 * ease(p), 0.75); header(im)
    else:
        im = Image.new('RGB', (W, H), NAVY); dr = ImageDraw.Draw(im)
        for k in range(14): dr.line([(-300 + k * 150 + u * 120, 0), (k * 150 - 1100 + u * 120, H)], fill=(14, 34, 64), width=36)
        logo(im, int(420 + 40 * p), W // 2, 640)
        ctext(dr, 1080, 'SEE YOU IN', font(ANTON, 130), WHITE, 0); ctext(dr, 1260, '2027', font(ANTON, int(260 * (1 + 0.15 * (1 - ease(u / 0.3))))), LIME, 0)
        ctext(dr, 1480, 'unitedsets.com', font(MONT, 56), WHITE)
    caption(im, t); return im
if os.environ.get('PREVIEW'):
    for x in os.environ['PREVIEW'].split(','): render(float(x)).save(f'pv_{float(x):05.2f}.jpg', quality=90)
    print('TOTAL', round(TOTAL, 2), 'spring', round(t_spring, 2), 'summer', round(t_summer, 2), 'fall', round(t_fall, 2), 'stat', round(t_stat, 2)); sys.exit()
os.makedirs('out', exist_ok=True); VID = 'out/video.mp4'
ff = subprocess.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                       '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', VID], stdin=subprocess.PIPE)
for i in range(int(round(TOTAL * FPS))): ff.stdin.write(render(i / FPS).tobytes())
ff.stdin.close(); ff.wait()
# ---- audio: voice + light effects (whoosh into each season title and the stat, a soft tick per card) ----------
SFX = f'{REPO}/tools/rally-short/sfx'
ins, fc, lab = [], [], []
for k in keys: ins += ['-i', f'vo/{k}.wav']; j = len(ins) // 2 - 1; ms = int(VO_AT[k] * 1000); fc.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume=2.0,adelay={ms}|{ms}[a{j}]'); lab.append(f'[a{j}]')
fx = [(f'{SFX}/whoosh.wav', x - 0.15, 0.45) for x in (t_spring, t_summer, t_fall, t_stat, t_end)] + [(f'{SFX}/subdrop.wav', 0.0, 0.35), (f'{SFX}/ding.wav', t_stat + 1.1, 0.3)]
fx += [(f'{REPO}/assets/story/sfx/tick.wav', s[0], 0.12) for s in S if s[2] == 'card']
for path, x, g in fx:
    ins += ['-i', path]; j = len(ins) // 2 - 1; ms = int(max(0, x) * 1000); fc.append(f'[{j}:a]aresample=48000,aformat=channel_layouts=stereo,volume={g},adelay={ms}|{ms}[a{j}]'); lab.append(f'[a{j}]')
fc.append(f"{''.join(lab)}amix=inputs={len(lab)}:normalize=0,apad=whole_dur={TOTAL:.3f},atrim=0:{TOTAL:.3f}[m]")
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *ins, '-filter_complex', ';'.join(fc), '-map', '[m]', '-ar', '48000', '-ac', '2', 'out/mix_raw.wav'], check=True)
m = subprocess.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', 'out/mix_raw.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(m[m.rindex('{'):m.rindex('}') + 1])
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', 'out/mix_raw.wav', '-af', f"loudnorm=I=-14:TP=-1.5:LRA=11:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true", '-ar', '48000', 'out/mix.wav'], check=True)
OUT = 'out/UnitedSets-2026-Wrapped-champions.mp4'
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', VID, '-i', 'out/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-t', f'{TOTAL:.3f}', OUT], check=True)
print('wrote', OUT, round(TOTAL, 2))
