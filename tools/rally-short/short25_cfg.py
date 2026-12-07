# Short 25 v2 "Which serve is best?": grey shirt, white shorts (near side), finalist match 6.14.26, one recording (win2/q15.mp4 = file t=2516-2592 s).
# Four serves, each checked frame by frame (clip clock): toss -> trophy -> load -> contact (racket at full height) -> landing.
#   serve 1: toss 29.55, load 30.15-30.35, contact ~30.70, landed 30.8     serve 2: toss 44.6, load 45.2-45.4, contact ~45.73, landed 45.9
#   serve 3: toss 50.8, load 51.2-51.4, contact ~51.70, landed 51.85       serve 4: toss 71.4, contact 72.25, BOTH FEET OFF THE GROUND 72.15-72.32
# Only serve 4 was checked for "feet off the ground"; nothing is said about where any ball went (the camera loses it).
DIR = 'm28'; OUTNAME = 'UnitedSets-Short-25-which-serve-is-best'; SRC = 'win2/q15.mp4'; PT = (29.0, 32.0)
LIVE_CUSTOM = True; NO_CLEAN = True
SEG = [(72.00, 72.50, 0.25, 'C'),          # hook: serve 4 at contact, quarter speed
       (28.95, 31.15, 1.0, 'P'),           # serve 1, real speed
       (30.30, 31.00, 0.28, 'R'),          # serve 1, slow motion
       (44.30, 46.20, 1.0, 'P2'),
       (45.30, 46.00, 0.28, 'R2'),
       (50.30, 52.10, 1.0, 'P3'),
       (51.25, 51.95, 0.28, 'R3'),
       (71.00, 72.90, 1.0, 'P4'),
       (71.80, 72.60, 0.28, 'R4'),
       (72.25, 4.6, 0.0, 'F')]             # freeze at serve 4 contact for the question
BALL = {}; BALLX_UNTIL = 0
#---B---
RING = set(); REPLAY = {'R', 'R2', 'R3', 'R4', 'F'}
FLASH = [(T[k], 0.15 if k == 'P' else 0.12, 0.6 if k == 'P' else 0.5) for k in ('P', 'R', 'P2', 'R2', 'P3', 'R3', 'P4', 'R4')]
def crop_extra(S, st, u):
    k = S['k']; hx, hy, hh = her(st, 0.25)
    if k == 'C': h = 680
    elif k in ('P', 'P2', 'P3', 'P4'): h = 780
    elif k == 'F': h = 700 - 60 * ease(u / S['dur'])
    else: h = 600
    return hx - h * OW / WINH / 2, hy - (0.56 if k in ('R', 'R2', 'R3', 'R4') else 0.66 if k == 'F' else 0.62) * h, h * OW / WINH, h
TXT = {'jq': "Four serves. Which one is the best?", 'b1': "Serve number one.", 'j2': "Serve two!", 'b3': "Serve three!", 'j4': "And serve four!",
       'bw': "Watch the contact.", 'je': "Which serve was the best? Comment one, two, three or four!", 'bf': "Oh, feet off the ground!",
       'ja': "Watch it again.", 'bb': "Big swing."}
VO_AT = [('jq', 0.08), ('b1', T['P'] + 0.75), ('bw', T['R'] + 0.15), ('j2', T['P2'] + 0.1), ('bb', T['R2'] + 0.15),
         ('b3', T['P3'] + 0.1), ('ja', T['R3'] + 0.15), ('j4', T['P4'] + 0.1), ('bf', T['R4'] + (72.12 - 71.80) / 0.28 - 0.8), ('je', T['F'] + 0.1)]
CT = {'P': 30.70, 'P2': 45.73, 'P3': 51.70, 'P4': 72.25}
FX = [(f'{SFX}/whoosh.wav', T[k] - 0.1, 0.35) for k in ('P', 'P2', 'P3', 'P4')] + [(f'{SFX}/pop.wav', v_of(CT[k], k), 0.28) for k in CT] + \
     [(f'{SFX}/whoosh.wav', T[k] - 0.1, 0.3) for k in ('R', 'R2', 'R3', 'R4')] + [('m23/sfx/subdrop.wav', 0.0, 0.25), (f'{SFX}/ding.wav', T['F'], 0.25)]
#---SLAMS---
slam(0.0, T['P'], "WHICH SERVE", 335, 84, 0, 0); slam(0.0, T['P'], f"{{\\1c{LIMEa}}}IS BEST?", 428, 104, 0, 0)
for n, (a, b) in enumerate((('P', 'P2'), ('P2', 'P3'), ('P3', 'P4'), ('P4', 'F')), 1):
    k1, k2 = a, ('R' if a == 'P' else 'R' + str(n)); end = T[b]
    ev.append(f"Dialogue: 2,{ts(T[a] + 0.05)},{ts(end - 0.02)},Tag,,0,0,0,,{{\\an5\\pos({OW//2},310)\\fs46}} SERVE {n} OF 4 ")
slam(v_of(72.12, 'R4') - 0.3, v_of(72.12, 'R4') + 1.3, f"{{\\1c{LIMEa}}}FEET OFF THE GROUND", 1235, 66, 120)
slam(T['F'], TOTAL, f"PICK {{\\1c{LIMEa}}}1, 2, 3 OR 4", 362, 100, 0, 0)
