# Short 26 "Watch the last ball": teal shirt (near side) v black shirt (far side). Round of 16, 6.14.26, tournament match camera.
# Source m29/src.mp4 = Dev_Daniel_R16__6.14.26_UnitedSets.mp4 (Drive 1itvwDoF_gL2FyBKUzajFnBkXjzdIP0zK), clip t=318 (d=20, starts 316.446)
# joined to clip t=336 (starts 333.127); file time = 316.446 + clip time. Facts, checked frame by frame (clip times):
#   black shirt's first serve (~9.0) is not played; second serve: toss 11.55, contact ~12.35; teal's forehand return ~13.45.
#   baseline rally; teal sprints right and hits a forehand on the run at ~22.25; black shirt hits a forehand at ~23.6.
#   teal forehand 25.15; black shirt moves forward to around the service line and hits a low ball at the feet at f802 (26.73);
#   the ball drops into the net (f803-f808, lowest at f808 = 26.93) and stays there. Teal stops and walks off from 27.1;
#   black shirt picks the ball out of the net at ~29.3. The point is over at 26.93; nothing after 28.95 is used in the live take.
DIR = 'm29'; OUTNAME = 'UnitedSets-Short-26-watch-the-last-ball'; SRC = 'm29/src.mp4'; PT = (11.0, 29.0)
WMAX = 2850; HMARG = 405; FMARG = 165; NO_CLEAN = True
NET = 808 / 30
SEG = [(25.85, 26.75, 0.55, 'C'),          # cold open: black shirt moves in, cut just before the swing
       (11.15, 28.95, 1.0, 'P'),           # THE POINT, second serve to the end, one take
       (25.60, 26.75, 0.35, 'R'),          # replay: black shirt moves in and swings
       (26.75, NET, 0.30, 'R2'),           # the ball into the net, ringed
       (NET, 1.0, 0.0, 'F'),               # freeze: in the net
       (NET, 28.60, 0.6, 'R3')]            # teal stops; the ball stays in the net
BALL = {803: (1875.0, 985.0), 804: (1884.2, 994.2), 805: (1888.5, 999.5), 806: (1893.2, 1009.8), 807: (1896.5, 1016.9), 808: (1900.0, 1026.5),
        809: (1906.0, 1013.0), 810: (1904.0, 1007.0), 811: (1906.0, 1020.0), 812: (1909.5, 1014.5), 813: (1909.5, 1006.5), 814: (1910.8, 1000.5),
        815: (1912.5, 996.5)}
for _k in range(816, 870): BALL[_k] = BALL[815]          # it stays in the net
BALLX_UNTIL = 0
#---B---
RING = {'R2', 'F', 'R3'}; REPLAY = {'R', 'R2', 'F', 'R3'}; RINGR = 30
FLASH = [(T_P, 0.15, 0.6), (T['R'], 0.12, 0.5)]
ZC = (1870.0, 950.0)                         # where the replay ends up: black shirt and the ball in the net
def _box(cx, cy, w): h = w * WINH / OW; return cx - w / 2, cy - h / 2, w, h
def crop_extra(S, st, u):
    k = S['k']
    if k == 'C':
        fx, fy = far(st, 0.25); return _box(fx, fy + 120, 1250 - 120 * ease(u / S['dur']))
    if k == 'R':
        fx, fy = far(st, 0.25); return _box(fx, fy + 90, 950)
    if k in ('R2', 'F'):
        fx, fy = far(26.75, 0.25); p = ease((st - 26.75) / (NET - 26.75)) if k == 'R2' else 1.0
        return _box(fx + (ZC[0] - fx) * p, fy + 90 + (ZC[1] - fy - 90) * p, 950 + (680 - 950) * p)
    p = ease((st - NET) / (28.60 - NET)); return _box(ZC[0], ZC[1] + 260 * p, 680 + (1700 - 680) * p)
TXT = {'jg': "Watch the last ball of this one!", 'b4': "Second serve, here we go.", 'jr': "Good return from teal.", 'b2': "They're trading from the baseline.",
       'j3': "Nobody's missing!", 'b3': "Teal shirt, on the run!", 'jf': "Gets there!", 'bm': "Black shirt moves in… low ball…", 'jn': "Into the net!",
       'b5': "Point, teal shirt!", 'j5': "Watch it again.", 'bw': "Low ball, right at the feet… and into the net.", 'b6': "Rate that rally, one to ten!"}
VO_AT = [('jg', 0.08), ('b4', v_of(11.55)), ('jr', v_of(13.75)), ('b2', v_of(15.6)), ('j3', v_of(18.6)), ('b3', v_of(20.75)), ('jf', v_of(22.45)),
         ('bm', v_of(24.65)), ('jn', v_of(27.0)), ('b5', v_of(28.12)), ('j5', T['R'] + 0.45), ('bw', T['R'] + 1.55), ('b6', TOTAL - 1.95)]
FX = [(f'{SFX}/whoosh.wav', T_P - 0.12, 0.35), (f'{SFX}/pop.wav', v_of(22.25), 0.3), (f'{SFX}/whoosh.wav', T['R'] - 0.1, 0.35),
      (f'{SFX}/subdrop.wav', 0.0, 0.25), (f'{SFX}/ding.wav', T['F'], 0.25)]
SF = seg_at(T['F'] + 0.01); bx, by = to_screen(SF, NET, 0.0, BALL[808])
#---SLAMS---
slam(0.0, T_P, "WATCH THE", 335, 72, 0, 0); slam(0.0, T_P, f"{{\\1c{LIMEa}}}LAST BALL…", 428, 104, 0, 0)
ev.append(f"Dialogue: 2,{ts(T_P + 0.1)},{ts(T['R'])},Tag,,0,0,0,,{{\\an5\\pos({OW//2},310)\\fs40\\fad(120,80)}} FULL POINT · FROM THE SERVE ")
slam(v_of(22.25), v_of(22.25) + 1.1, f"{{\\1c{LIMEa}}}ON THE RUN!", 590, 100, 120)
slam(T['F'] + 0.05, T['R3'] + 0.6, f"{{\\1c{LIMEa}}}INTO THE NET", int(by) - 150, 86, 80)
slam(T['R3'] + 0.7, TOTAL, f"RATE IT {{\\1c{LIMEa}}}1–10", 362, 116, 0, 0)
# Voices (ElevenLabs, eleven_v4): Jessica cgSgspJ2msm6clMCkdW9 one take "Watch the last ball of this one! ... Good return from teal. ...
# Nobody's missing! ... Gets there! ... Into the net! ... Watch it again."; Brian nPczCjzI2devNBz1zQrb one take "Second serve. Here we go. ...
# They're trading from the baseline. ... Teal shirt, on the run! ... Black shirt moves in... low ball... ... Point, teal shirt! ...
# Rate that rally, one to ten!" plus "Low ball, right at the feet... and into the net." Split at the gaps, then vofetch.py.
