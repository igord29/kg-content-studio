# Short 25 "Rate this serve": grey shirt, green racket (near side), 6.14.26 finalist match recording, file t=2584.5-2593.5 s in 4K.
# Source m27/src/serve4k.mp4 (9.1 s). Checked frame by frame (clip time): ready stance 0-2.4, ball toss from 2.88, load (knees bent, racket back) 3.2-3.4,
# unwind 3.47-3.6, CONTACT with the racket at full stretch overhead ~3.75, BOTH FEET OFF THE GROUND 3.65-3.82, landing 3.87, she runs in from 3.9.
# The ball's flight and landing are NOT visible, so nothing is said about where the serve went.
DIR = 'm27'; OUTNAME = 'UnitedSets-Short-25-rate-this-serve'; SRC = 'm27/src/serve4k.mp4'; PT = (0.0, 9.0)
LIVE_CUSTOM = True; NO_CLEAN = True
SEG = [(3.45, 3.95, 0.25, 'C'),            # hook: the load and contact in slow motion
       (0.80, 5.30, 1.0, 'P'),             # the whole serve at real speed
       (3.00, 4.10, 0.35, 'R'),            # replay, slowed, framed on the feet
       (3.75, 2.4, 0.0, 'F')]              # freeze on contact
BALL = {}; BALLX_UNTIL = 0
#---B---
RING = set(); REPLAY = {'R', 'F'}
FLASH = [(T_P, 0.15, 0.6), (T['R'], 0.12, 0.5)]
def crop_extra(S, st, u):
    k = S['k']; hx, hy, hh = her(st, 0.25)
    if k == 'C': h = 800; return hx - h * OW / WINH / 2, hy - 0.60 * h, h * OW / WINH, h
    if k == 'P': h = 1000; return hx - h * OW / WINH / 2, hy - 0.58 * h, h * OW / WINH, h
    if k == 'R': h = 720; return hx - h * OW / WINH / 2, hy - 0.40 * h, h * OW / WINH, h
    h = 860 - 90 * ease(u / S['dur']); return hx - h * OW / WINH / 2, hy - 0.58 * h, h * OW / WINH, h
TXT = {'jh': "Rate this serve, one to ten!", 'bt': "Okay, watch the toss.", 'jc': "Here it comes!", 'bf': "Oh, feet off the ground!",
       'be': "Rate that serve, one to ten!", 'ja': "Watch it again."}
TB = T['P']; CONTACT_B = TB + (3.75 - 0.80); FEET_R = T['R'] + (3.65 - 3.00) / 0.35
VO_AT = [('jh', 0.08), ('bt', TB + 0.2), ('jc', CONTACT_B - 0.75), ('ja', T['R'] + 0.02), ('bf', FEET_R - 0.9), ('be', T['F'] + 0.05)]
FX = [(f'{SFX}/whoosh.wav', T_P - 0.12, 0.35), (f'{SFX}/pop.wav', CONTACT_B, 0.3), (f'{SFX}/whoosh.wav', T['R'] - 0.1, 0.35),
      ('m23/sfx/subdrop.wav', 0.0, 0.25), (f'{SFX}/ding.wav', T['F'], 0.25)]
#---SLAMS---
slam(0.0, T['P'], "RATE THIS", 335, 84, 0, 0); slam(0.0, T['P'], f"{{\\1c{LIMEa}}}SERVE 1–10", 428, 104, 0, 0)
ev.append(f"Dialogue: 2,{ts(T['P'] + 0.1)},{ts(T['R'])},Tag,,0,0,0,,{{\\an5\\pos({OW//2},310)\\fs42\\fad(120,80)}} FULL SERVE · REAL SPEED ")
slam(CONTACT_B - 0.1, CONTACT_B + 1.0, f"{{\\1c{LIMEa}}}FULL STRETCH!", 1235, 96, 120)
slam(FEET_R - 0.15, FEET_R + 1.3, f"{{\\1c{LIMEa}}}FEET OFF THE GROUND", 1235, 66, 120)
slam(T['F'], TOTAL, f"RATE IT {{\\1c{LIMEa}}}1–10", 362, 116, 0, 0)
