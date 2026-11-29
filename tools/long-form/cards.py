from PIL import Image, ImageDraw, ImageFont, ImageFilter
W, H = 1920, 1080
ANTON = '../thumb/fonts/Anton-Regular.ttf'; MONT = '/home/user/kg-content-studio/assets/story/fonts/Montserrat-800.ttf'
LIME, WHITE, NAVY, TEAL = (212, 240, 60), (255, 255, 255), (8, 24, 48), (1, 74, 98)
logo = Image.open('../us/logo.png').convert('RGBA')
def bg():
    im = Image.new('RGB', (W, H), NAVY); d = ImageDraw.Draw(im)
    for y in range(H): d.line([(0, y), (W, y)], fill=(8 + y * 10 // H, 24 + y * 30 // H, 48 + y * 40 // H))
    g = Image.new('L', (W, H), 0); ImageDraw.Draw(g).ellipse([W * 0.15, -H * 0.3, W * 0.85, H * 0.9], fill=90); g = g.filter(ImageFilter.GaussianBlur(200))
    return Image.composite(Image.new('RGB', (W, H), TEAL), im, g)
def ctext(d, y, text, font, fill):
    w = d.textlength(text, font=font); d.text(((W - w) / 2, y), text, font=font, fill=fill)
def put_logo(im, size, y):
    l = logo.resize((size, int(size * logo.height / logo.width)), Image.LANCZOS); im.paste(l, ((W - size) // 2, y), l)
# title card for the cold open
im = bg(); d = ImageDraw.Draw(im); put_logo(im, 220, 120)
ctext(d, 400, 'THE BEST POINTS OF', ImageFont.truetype(MONT, 64), WHITE)
ctext(d, 480, 'THANKSGIVING', ImageFont.truetype(ANTON, 230), LIME)
ctext(d, 760, 'JUNIOR TOURNAMENT · ALL THE RALLIES IN ONE VIDEO', ImageFont.truetype(MONT, 44), WHITE)
im.save('card_title.png')
# "before we start" card
im = bg(); d = ImageDraw.Draw(im); put_logo(im, 200, 150)
ctext(d, 420, 'BEFORE WE START…', ImageFont.truetype(ANTON, 170), WHITE)
ctext(d, 660, 'OUR NEXT TOURNAMENT IS ALMOST HERE', ImageFont.truetype(MONT, 60), LIME)
im.save('card_before.png')
# all-divisions card
def dec19(sub):
    im = bg(); d = ImageDraw.Draw(im); put_logo(im, 200, 70)
    ctext(d, 300, 'SATURDAY', ImageFont.truetype(MONT, 64), WHITE)
    ctext(d, 370, 'DECEMBER 19', ImageFont.truetype(ANTON, 220), LIME)
    ctext(d, 640, 'OAK LANE · INDOOR CLAY · USTA LEVEL 6', ImageFont.truetype(MONT, 54), WHITE)
    f = ImageFont.truetype(ANTON, 110); labels = ['U12', 'U14', 'U18']; gap = 60
    ws = [d.textlength(t, font=f) + 80 for t in labels]; x = (W - sum(ws) - gap * 2) / 2
    for t, w in zip(labels, ws):
        d.rounded_rectangle([x, 740, x + w, 890], radius=24, fill=LIME); d.text((x + 40, 752), t, font=f, fill=NAVY); x += w + gap
    ctext(d, 940, sub, ImageFont.truetype(MONT, 58), WHITE)
    return im
dec19('ENTER NOW AT UNITEDSETS.COM').save('card_dec19.png')
dec19('SEE YOU THERE · ENTER AT UNITEDSETS.COM').save('card_outro.png')
print('cards ok')
