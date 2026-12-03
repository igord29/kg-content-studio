# Short 24 "Does white shirt get there?": white shirt (blue racket, near side) v teal shirt. Round of 16, 6.14.26, tournament match camera.
# Source win2/p52.mp4 = Kiran_berg_R16 2529-2558 s. Facts, checked frame by frame (clip times):
#   white shirt serves at 10.5; forehand at 14.07; sprints right from 16.4 and hits a forehand on the run at ~18.2;
#   that ball bounces at frame 571 (19.03) deep in the far left corner, inside both lines;
#   teal lunges and reaches it at ~19.9, but the reply never comes back over: it dies at the foot of the net by the left post (~20.4).
#   White shirt stops at 19.0 and walks from 20.0. The point is over; nothing after 21.6 is used.
DIR = 'm25'; OUTNAME = 'UnitedSets-Short-24-does-white-shirt-get-there'; SRC = 'win2/p52.mp4'; PT = (8.5, 22.4)
BOUNCE = 571 / 30
SEG = [(17.25, 18.20, 0.45, 'C'),          # cold open: the sprint, cut just before the swing
       (9.75, 21.60, 1.0, 'P'),            # THE POINT, serve to the end, one take
       (17.50, 18.33, 0.35, 'R'),          # replay: the run and the forehand
       (18.33, BOUNCE, 0.35, 'R2'),        # the ball's flight to the far corner
       (BOUNCE, 1.0, 0.0, 'F'),            # freeze on the bounce
       (BOUNCE, 20.0, 0.5, 'R3')]          # teal's lunge
BALL = {int(k): tuple(v) for k, v in json.load(open('m25/ball.json')).items()}; BALL[562] = (528.0, 270.0); BALLX_UNTIL = 0
#---B---
RING = {'R2', 'F', 'R3'}; REPLAY = {'R', 'R2', 'F', 'R3'}; RINGR = 24
FLASH = [(T_P, 0.15, 0.6), (T['R'], 0.12, 0.5)]
FARC = (470.0, 330.0)                       # where the replay ends up: the far left corner
def crop_extra(S, st, u):
    k = S['k']
    if k == 'C':
        hx, hy, hh = her(st, 0.25); w = 1150 - 90 * ease(u / S['dur']); h = w * WINH / OW; return hx + 60 - w / 2, hy - 0.52 * h, w, h
    if k == 'R':
        hx, hy, hh = her(st, 0.25); w = 1000; h = w * WINH / OW; return hx + 60 - w / 2, hy - 0.55 * h, w, h
    hx, hy, hh = her(18.33, 0.25); c0 = (hx + 60, hy - 0.05 * 1014)
    p = ease((st - 18.33) / (BOUNCE - 18.33)) if k == 'R2' else 1.0
    w = 1000 + (760 - 1000) * p; h = w * WINH / OW; cx = c0[0] + (FARC[0] - c0[0]) * p; cy = c0[1] + (FARC[1] - c0[1]) * p
    if k == 'R3':
        fx, fy = far(st, 0.2); f0 = far(BOUNCE, 0.2); cx += (fx - f0[0]) * 0.8
    return cx - w / 2, cy - h / 2, w, h
TXT = {'jg': "Does white shirt get there?!", 'b4': "Now watch the whole point.", 'bc': "Comes right back!", 'b3': "Big forehand.", 'jl': "Last ball…", 'j3': "On the run!",
       'bd': "Ohh, deep in the corner!", 'b5': "And that's the point.", 'j5': "Watch it again.", 'jw': "Wide one… and gets it!", 'b6': "Rate that swing, one to ten!"}
VO_AT = [('jg', 0.08), ('b4', v_of(9.8)), ('bc', v_of(12.15)), ('b3', v_of(14.1)), ('jl', v_of(15.85)), ('j3', v_of(17.3)), ('bd', v_of(18.55)), ('b5', v_of(20.7)),
         ('j5', T['R'] + 0.35), ('jw', T['R'] + 1.55), ('b6', TOTAL - 2.5)]
FX = [(f'{SFX}/whoosh.wav', T_P - 0.12, 0.35), (f'{SFX}/pop.wav', v_of(18.25), 0.3), (f'{SFX}/whoosh.wav', T['R'] - 0.1, 0.35),
      ('m23/sfx/subdrop.wav', 0.0, 0.25), (f'{SFX}/ding.wav', T['F'], 0.25)]
SF = seg_at(T['F'] + 0.01); bx, by = to_screen(SF, BOUNCE, 0.0, BALL[571])
#---SLAMS---
slam(0.0, T_P, "DOES WHITE SHIRT", 335, 72, 0, 0); slam(0.0, T_P, f"{{\\1c{LIMEa}}}GET THERE?!", 428, 104, 0, 0)
ev.append(f"Dialogue: 2,{ts(T_P + 0.1)},{ts(T['R'])},Tag,,0,0,0,,{{\\an5\\pos({OW//2},310)\\fs40\\fad(120,80)}} FULL POINT · FROM THE SERVE ")
slam(v_of(18.25), v_of(18.25) + 1.1, f"{{\\1c{LIMEa}}}ON THE RUN!", 590, 100, 120)
slam(T['F'] + 0.05, T['R3'] + 0.4, "LANDS HERE", int(by) - 85, 54, 80)
slam(T['F'], TOTAL, f"RATE IT {{\\1c{LIMEa}}}1–10", 362, 116, 0, 0)
