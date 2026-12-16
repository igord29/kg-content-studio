# Promo builder (program promos, 60 s, 9:16)

`tt_promo_v1.py` builds the UnitedSets USTA Junior Team Tennis promo 1 of 3 ("Tennis is a team sport now").
It follows `tools/ad-builder/build_ad.py` (grade, cards, xfade sections cached by hash, ASS overlays,
loudnorm to -14 LUFS, QC sidecar) and adds:

- voice cut from ElevenLabs takes into lines, placed with scaled pauses; shot cuts anchored to line or word times
- word-by-word captions (active word lime), suppressed where a full-screen card carries the line,
  never two caption chunks on screen at once
- `GRADE_OWN`: pulls highlights down for blown-out phone footage from the event
- a "REAL UNITEDSETS PLAYERS" tag on event footage only, so stock is never passed off as our players
- `rot=True` turns a 16:9 aerial court upright to fill 9:16

Working folder layout is in the header of the script. `tt_promo_v1_words.py` holds the word timings
returned by the ElevenLabs generations (copy it to `vo/words.py`).

Run: `python3.13 tt_promo_v1.py`, then `python3.13 tools/video-qc/qc.py out/<video>.mp4` and review frame by frame.
