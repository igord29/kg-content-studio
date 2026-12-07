# Rally Shorts (the Short 05 bar)

Build scripts for the UnitedSets rally Shorts. The rules live in `.claude/skills/pro-ad-video/SKILL.md`, section 0b. Read that first.

| File | What it does |
|---|---|
| `track.py` | Runs people detection every 5 frames on the rally clip and writes `t_<clip>.json`. |
| `paths.py` | Turns the detections into smoothed near-player and far-player paths (`paths.json`). Seed the far player's start position for each clip. |
| `build_short05.py` | The full edit: cold open, the point with cuts to the hitter, the wide live finish, a slow-mo with the ball ringed, a freeze and push-in with the question, word-by-word captions, voices, sound design, loudness, and the QC sidecar. |
| `rally_builder.py` | The Short 23 layout as a reusable builder: cold open, one-take point in a large match window that zooms out to hold both players, and a replay with the ball ringed. Run it with a config file (`short24_cfg.py` is the rally example; `short25_cfg.py` is a single-serve example from a 4K recording, which sets `LIVE_CUSTOM` and `NO_CLEAN`). |
| `track_both.py` | Tracks both players through a point. Seed the far player from a frame checked by eye. |
| `ballfind.py` | Refines hand-read ball positions frame by frame, for the replay ring. |
| `fetch_window.py` | Pulls a window of a Drive video in pieces, checks each piece is complete, and retries. |
| `make_sfx.py` | Synthesises the riser, sub-drop, heartbeat and applause effects. |
| `thumbs_short05.py` | Two 1080×1920 thumbnails. Run with `python3.13`: the system PIL is broken here. |

The scripts were written in a session scratchpad, so their paths point there:
- source clip `r10/r10.mp4`
- voice lines `r10/vo/*.wav` plus `words.json` (faster-whisper word timings)
- the logo and base effects in `us/`

Copy one, then change the paths, the shot list, `BALL` (the ball path read off a grid sheet), the cue sheet and the text for the next rally.
Every render goes through `tools/video-qc/qc.py` before it is shown to anyone.
