"""Rally Short covers (house Type 1): a real match-window frame between lime rules, huge Anton lines, boxed lines, a pill and the logo.
Run with python3.13 (Pillow). Usage: from cover_lib import *; im = wide('frame.png', 620); big_line(...); im.save(...)"""
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..'))
W, H = 1080, 1920
ANTON = f'{REPO}/assets/story/fonts/Anton-Regular.ttf'; MONT = f'{REPO}/assets/story/fonts/Montserrat-800.ttf'
LIME, WHITE, BLACK, RED = (212, 240, 60), (255, 255, 255), (0, 0, 0), (235, 40, 40)
def logo(size):
    lg = Image.open(f'{REPO}/assets/brand/unitedsets-logo.png').convert('RGBA'); return lg.resize((size, int(size * lg.height / lg.width)), Image.LANCZOS)
def wide(fn, y0):
    """the 1080-wide match window at y0 on a blurred, darkened copy of itself, with lime rules and the logo"""
    win = Image.open(fn).convert('RGB'); win = ImageEnhance.Contrast(ImageEnhance.Color(win).enhance(1.12)).enhance(1.05)
    bg = win.resize((int(1920 * win.width / win.height), 1920)).crop((0, 0, W, H)).filter(ImageFilter.GaussianBlur(40)); bg = ImageEnhance.Brightness(bg).enhance(0.35)
    bg.paste(win, (0, y0)); d = ImageDraw.Draw(bg); d.rectangle([0, y0 - 6, W, y0 - 1], fill=LIME); d.rectangle([0, y0 + win.height, W, y0 + win.height + 5], fill=LIME)
    lg = logo(110); bg.paste(lg, (W - 30 - lg.width, y0 + 70), lg); return bg
def big_line(im, y, parts, size, shear=0.16):
    """one centred line of italic Anton made of (text, colour) parts, black stroke and a soft drop shadow"""
    f = ImageFont.truetype(ANTON, size); d0 = ImageDraw.Draw(im)
    tw = sum(d0.textlength(t, font=f) for t, _ in parts); lh = int(size * 1.35); pad = int(size * 0.4)
    lay = Image.new('RGBA', (int(tw) + 2 * pad, lh + pad), (0, 0, 0, 0)); d = ImageDraw.Draw(lay); x = pad
    for t, c in parts: d.text((x, pad // 2), t, font=f, fill=c, stroke_width=max(4, size // 28), stroke_fill=BLACK); x += d.textlength(t, font=f)
    lay = lay.transform(lay.size, Image.AFFINE, (1, shear, -shear * lay.height / 2, 0, 1, 0), resample=Image.BICUBIC)
    sh = Image.new('RGBA', lay.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel('A').point(lambda a: int(a * 0.75))); sh = sh.filter(ImageFilter.GaussianBlur(size // 18))
    x0 = (W - lay.width) // 2; im.paste(sh, (x0 + size // 20, y + size // 16), sh); im.paste(lay, (x0, y), lay)
def boxed(im, y, text, size, fg, bg):
    """a centred Anton line in a solid box"""
    d = ImageDraw.Draw(im); f = ImageFont.truetype(ANTON, size); bb = d.textbbox((0, 0), text, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
    px, py = int(size * 0.18), int(size * 0.14); x0 = (W - tw) // 2 - px
    d.rectangle([x0, y, x0 + tw + 2 * px, y + th + 2 * py], fill=bg, outline=BLACK, width=6); d.text((x0 + px - bb[0], y + py - bb[1]), text, font=f, fill=fg)
def pill(im, y, text, size=52, fg=(1, 74, 98), bg=LIME):
    d = ImageDraw.Draw(im); f = ImageFont.truetype(MONT, size); tw = d.textlength(text, font=f)
    x0 = (W - tw) / 2 - 34; d.rounded_rectangle([x0, y, x0 + tw + 68, y + size + 40], radius=22, fill=bg); d.text((x0 + 34, y + 14), text, font=f, fill=fg)
def ring(im, x, y, r=34, w=8):
    ImageDraw.Draw(im).ellipse([x - r, y - r, x + r, y + r], outline=LIME, width=w)
