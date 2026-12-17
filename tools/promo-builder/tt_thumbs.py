# House thumbnail standard, Type 2 "event ads" (SKILL.md section 5; reference: the Dec 19 "FIRST TROPHY?" covers):
# one player close up and smiling, a 2-line Anton hook above the head (white, then lime), a teal/lime info block
# (the date on Dec 19; "STARTS / SPRING" for the spring waitlist), the logo in a corner. 9:16 and 16:9 per video,
# a different player on every video. Run with python3.13 from the Team Tennis working folder (src/ holds the photos).
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import os, sys
FD = '/home/user/kg-content-studio/assets/story/fonts'
ANTON, MONT = f'{FD}/Anton-Regular.ttf', f'{FD}/Montserrat-800.ttf'
LIME, TEAL, WHITE, INK = (212, 240, 60), (1, 74, 98), (255, 255, 255), (12, 12, 12)
LOGO = Image.open('logo.png').convert('RGBA')
OUT = sys.argv[1] if len(sys.argv) > 1 else 'out'
os.makedirs(OUT, exist_ok=True)

def crop(img, cx, face_y, w, aspect, face_at):
    """Crop around a face: cx, face_y in source px; w = crop width; face lands at face_at of the height."""
    h = int(w / aspect)
    x0 = int(max(0, min(img.width - w, cx - w / 2)))
    y0 = int(max(0, min(img.height - h, face_y - face_at * h)))
    return img.crop((x0, y0, x0 + w, y0 + h))

def finish(im):
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.10)
    return im.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))

def hook(d, lines, x, y, size, anchor='mm'):
    f = ImageFont.truetype(ANTON, size)
    for i, (txt, col) in enumerate(lines):
        yy = y + i * int(size * 1.0)
        d.text((x + 8, yy + 10), txt, font=f, fill=(0, 0, 0, 150), anchor=anchor)               # drop shadow
        d.text((x, yy), txt, font=f, fill=col, anchor=anchor, stroke_width=max(6, size // 22), stroke_fill=INK)

def block(im, x, y, w, head, body, scale=1.0):
    """The date-style block: teal header with white caps, lime body with a big teal word."""
    d = ImageDraw.Draw(im)
    hh, bh, r = int(70 * scale), int(150 * scale), int(16 * scale)
    d.rounded_rectangle([x + 8, y + 10, x + w + 8, y + hh + bh + 10], r, fill=(0, 0, 0, 120))
    d.rounded_rectangle([x, y, x + w, y + hh + bh], r, fill=LIME)
    d.rounded_rectangle([x, y, x + w, y + hh + r], r, fill=TEAL)
    d.rectangle([x, y + hh, x + w, y + hh + r], fill=LIME)
    d.text((x + w / 2, y + hh / 2), head, font=ImageFont.truetype(MONT, int(40 * scale)), fill=WHITE, anchor='mm')
    fb = ImageFont.truetype(ANTON, int(120 * scale))
    while d.textlength(body, font=fb) > w - 30 * scale: fb = ImageFont.truetype(ANTON, fb.size - 4)
    d.text((x + w / 2, y + hh + bh / 2), body, font=fb, fill=TEAL, anchor='mm')

def logo(im, x, y, h):
    lg = LOGO.resize((int(LOGO.width * h / LOGO.height), h)); im.alpha_composite(lg, (x, y))

def focus(v, x0, y0, k, sharp, head_top):
    """Portrait-mode focus: only the cover's player stays sharp (x range `sharp` in source px, below her head);
    everyone else goes soft and a little darker, so no other face is recognisable on the cover."""
    sx0, sx1 = (sharp[0] - x0) * k, (sharp[1] - x0) * k
    cut = (head_top - y0) * k - 25
    soft = ImageEnhance.Brightness(v.filter(ImageFilter.GaussianBlur(22))).enhance(0.62)
    keep = Image.new('L', v.size, 0)
    ImageDraw.Draw(keep).rounded_rectangle([sx0, cut, sx1, v.height + 200], radius=int(0.18 * (sx1 - sx0)), fill=255)
    keep = keep.filter(ImageFilter.GaussianBlur(40))
    return Image.composite(v, soft, keep), int(cut)

def make(name, src, cx, face_y, head_top, sharp, w916, w169, lines, size916=190, size169=190, info=('STARTS', 'SPRING'), cx169=None, pad_top=0):
    img = Image.open(src).convert('RGB')
    if pad_top:   # player near the top edge: extend upward with a blurred stretch of the top strip (it sits in the soft zone anyway)
        top = img.crop((0, 0, img.width, 160)).resize((img.width, pad_top + 160)).filter(ImageFilter.GaussianBlur(30))
        ext = Image.new('RGB', (img.width, img.height + pad_top)); ext.paste(top, (0, 0)); ext.paste(img, (0, pad_top))
        img, face_y, head_top = ext, face_y + pad_top, head_top + pad_top
    # 9:16: player fills the frame, hook above the head, block lower right, logo lower left
    # grid-safe: Instagram's grid shows the centre 1080x1350 (y 285-1635), so the hook starts at y 320
    # and the player's head goes just under it; pad the top with soft background when the photo runs out
    h916 = int(w916 * 16 / 9); k = 1920 / h916
    cut_want = 320 + int(2.05 * size916) + 30
    y0 = head_top - (cut_want + 25) / k
    if y0 < 0:
        need = int(-y0) + 10
        top = img.crop((0, 0, img.width, 160)).resize((img.width, need + 160)).filter(ImageFilter.GaussianBlur(30))
        ext = Image.new('RGB', (img.width, img.height + need)); ext.paste(top, (0, 0)); ext.paste(img, (0, need))
        img, face_y, head_top, y0 = ext, face_y + need, head_top + need, y0 + need
    y0 = max(0, min(img.height - h916, y0))
    x0c = int(max(0, min(img.width - w916, cx - w916 / 2)))
    c = img.crop((x0c, int(y0), x0c + w916, int(y0) + h916))
    x0 = max(0, min(img.width - c.width, cx - c.width / 2))
    v = finish(c.resize((1080, 1920), Image.LANCZOS)).convert('RGBA')
    v, cut = focus(v, x0, y0, k, sharp, head_top); d = ImageDraw.Draw(v)
    hook(d, lines, 540, 320 + size916 // 2, size916)
    block(v, 700, 1300, 330, *info)
    logo(v, 40, 1440, 170)
    v.convert('RGB').save(f'{OUT}/{name}-9x16.jpg', quality=92)
    # 16:9: teal panel with the hook and block on the left, the player on the right
    hz = Image.new('RGBA', (1920, 1080), TEAL + (255,))
    c2 = crop(img, cx169 or cx, face_y, w169, 960 / 1080, 0.36); k2 = 1080 / c2.height
    hx0 = max(0, min(img.width - c2.width, (cx169 or cx) - c2.width / 2)); hy0 = max(0, min(img.height - c2.height, face_y - 0.36 * c2.height))
    ph, _ = focus(finish(c2.resize((960, 1080), Image.LANCZOS)).convert('RGBA'), hx0, hy0, k2, sharp, head_top)
    hz.alpha_composite(ph, (960, 0))
    d = ImageDraw.Draw(hz)
    d.rectangle([952, 0, 966, 1080], fill=LIME)
    hook(d, lines, 90, 150, size169, anchor='lt')
    block(hz, 110, 600, 420, *info, scale=1.35)
    logo(hz, 760, 860, 170)
    hz.convert('RGB').save(f'{OUT}/{name}-16x9.jpg', quality=92)

if __name__ == '__main__':
    # face centre, head top and the player's own x range (all in source px); one player per video, never on two covers,
    # boys and girls both represented
    make('TeamTennis-1', 'src/p3853.jpg', 600, 964, 872, (445, 800), 600, 760, [('YOUR FIRST', WHITE), ('TEAM?', LIME)])
    make('TeamTennis-2', 'src/p3863.jpg', 1120, 520, 368, (935, 1335), 600, 760, [('PARENTS,', WHITE), ('READY?', LIME)])
    make('TeamTennis-3', 'src2/p3289.jpg', 640, 273, 160, (545, 775), 600, 760, [('WHAT IS', WHITE), ('TEAM TENNIS?', LIME)],
         size916=165, size169=140, pad_top=260)
