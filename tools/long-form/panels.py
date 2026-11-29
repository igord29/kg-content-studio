from PIL import Image, ImageDraw, ImageFont
import json
ANTON = '../thumb/fonts/Anton-Regular.ttf'; MONT = '/home/user/kg-content-studio/assets/story/fonts/Montserrat-800.ttf'
LIME, WHITE = (212, 240, 60, 255), (255, 255, 255, 255)
PW = 656
CH = json.load(open('chapters.json'))
def wrap(d, text, font, maxw):
    out, cur = [], ''
    for w in text.split():
        t = (cur + ' ' + w).strip()
        if d.textlength(t, font=font) <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]
for n, c in enumerate(CH):
    im = Image.new('RGBA', (PW, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def ct(y, t, f, col): w = d.textlength(t, font=f); d.text(((PW - w) / 2, y), t, font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0, 200))
    ct(250, 'CHAPTER', ImageFont.truetype(MONT, 40), WHITE)
    ct(300, f'{n + 1:02d}', ImageFont.truetype(ANTON, 240), LIME)
    f = ImageFont.truetype(MONT, 52); y = 620
    for line in wrap(d, c['title'], f, PW - 90): ct(y, line, f, WHITE); y += 70
    im.save(f'panel_{n:02d}.png')
im = Image.new('RGBA', (PW, 1080), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
logo = Image.open('../us/logo.png').convert('RGBA'); logo = logo.resize((220, int(220 * logo.height / logo.width)), Image.LANCZOS); im.paste(logo, ((PW - 220) // 2, 200), logo)
def ct(y, t, f, col): w = d.textlength(t, font=f); d.text(((PW - w) / 2, y), t, font=f, fill=col, stroke_width=4, stroke_fill=(0, 0, 0, 200))
ct(520, 'NEXT TOURNAMENT', ImageFont.truetype(MONT, 40), WHITE)
ct(570, 'DEC 19', ImageFont.truetype(ANTON, 170), LIME)
ct(790, 'OAK LANE · U12 · U14 · U18', ImageFont.truetype(MONT, 38), WHITE)
ct(850, 'UNITEDSETS.COM', ImageFont.truetype(MONT, 46), LIME)
im.save('panel_right.png'); print('panels ok')
