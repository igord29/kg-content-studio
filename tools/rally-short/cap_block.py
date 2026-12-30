# Caption block for rally_builder.py: exec'd inside the builder (needs WORDS, TXT, VO, VO_AT, TOTAL, OW, WD).
# Word-by-word captions under the match window, then the config's slam lines (the SLAMS marker), then the .ass file.
def ts(x): x = max(0, x); return f"{int(x // 3600)}:{int(x % 3600 // 60):02d}:{x % 60:05.2f}"
LIMEa, WHITE, CORAL = '&H3CF0D4&', '&HFFFFFF&', '&H597AFF&'; WHO = {'b': ('BRIAN', LIMEa), 'j': ('JESSICA', CORAL)}
ev = []
def line_words(key, t0):
    W = WORDS[key]; S_ = TXT[key].split()
    if len(S_) == len(W): W = [(a, b, s) for (a, b, _), s in zip(W, S_)]
    else: a0, a1 = W[0][0], W[-1][1]; st_ = (a1 - a0) / len(S_); W = [(a0 + i * st_, a0 + (i + 1) * st_, w) for i, w in enumerate(S_)]
    return [(t0 + a, t0 + b, w) for a, b, w in W]
for n, (k, t0) in enumerate(VO_AT):
    nxt = VO_AT[n + 1][1] if n + 1 < len(VO_AT) else TOTAL; t1 = min(t0 + VO[k] + 0.25, nxt - 0.02); y = 1425
    name, col = WHO[k[0]]
    wl = line_words(k, t0); chunks = []; cur = []
    for w in wl:
        if cur and (len(' '.join(x[2] for x in cur + [w])) > 16 or cur[-1][2][-1] in '.,!?…'): chunks.append(cur); cur = [w]
        else: cur.append(w)
    chunks.append(cur)
    for ci, chn in enumerate(chunks):
        c0 = chn[0][0] if ci else t0; c1 = chunks[ci + 1][0][0] if ci + 1 < len(chunks) else t1
        for wi, (a, b, w) in enumerate(chn):
            w0 = c0 if wi == 0 else a; w1 = chn[wi + 1][0] if wi + 1 < len(chn) else c1
            parts = [f"{{\\1c{col}\\fscx112\\fscy112}}{x.upper()}{{\\1c{WHITE}\\fscx100\\fscy100}}" if j == wi else x.upper() for j, (_, _, x) in enumerate(chn)]
            ev.append(f"Dialogue: 2,{ts(w0)},{ts(w1)},Word,,0,0,0,,{{\\an5\\pos({OW//2},{y})\\fs92}}{' '.join(parts)}")
def slam(t0, t1, txt, y, fs, fo=60, fi=10): ev.append(f"Dialogue: 1,{ts(t0)},{ts(t1)},Slam,,0,0,0,,{{\\an5\\pos({OW//2},{y})\\fs{fs}\\fscx150\\fscy150\\t(0,110,\\fscx100\\fscy100)\\fad({fi},{fo})}}{txt}")
#SLAMS#
ass = f"""[Script Info]
ScriptType: v4.00+
PlayResX: {OW}
PlayResY: {OH}
WrapStyle: 2
ScaledBorderAndShadow: yes

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Word,Montserrat ExtraBold,92,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,1,0,1,8,5,5,60,60,0,1
Style: Who,Montserrat ExtraBold,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H80000000,0,0,0,0,100,100,4,0,1,5,2,5,60,60,0,1
Style: Slam,Montserrat ExtraBold,100,&H00FFFFFF,&H00FFFFFF,&H00101010,&H90000000,0,0,0,0,100,100,1,0,1,6,8,5,60,60,0,1
Style: Pill,Montserrat ExtraBold,40,&H00624A01,&H00624A01,&H003CF0D4,&H003CF0D4,0,0,0,0,100,100,3,0,3,18,0,5,60,60,0,1
Style: Tag,Montserrat ExtraBold,46,&H00FFFFFF,&H00FFFFFF,&H001E1EE6,&H001E1EE6,0,0,0,0,100,100,6,0,3,16,0,5,60,60,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
""" + '\n'.join(ev) + '\n'
open(f'{WD}/text.ass', 'w').write(ass)
