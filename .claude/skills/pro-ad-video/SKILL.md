---
name: pro-ad-video
description: Make a professional short-form ad or social video (Reels/TikTok/Shorts 9:16 plus 16:9) that meets the house quality floor set by the UnitedSets Thanksgiving all-ages pilot, using the build -> QC gate -> review -> fix loop. Use for any tournament ad, program promo, recap or donor video before it is shown to the user or posted.
---

# Pro ad video: the floor and the loop

## 0. How this client wants to work (read first, every time)

These are standing instructions from the UnitedSets owner (Nov 2026). They override any habit of batching.

- **Pilot first, then the batch.** Send ONE finished video. Make it the best you can, QC'd and reviewed with your own eyes. Wait for approval before building the rest. Never render a whole set from an unapproved concept.
- **Every video is its own idea.** Don't run a set through one template. Shape each video around its specific moment: what happens in it, who is in it, why it's interesting. Vary the hook, the structure, the rhythm, the graphics, the transitions and the payoff from video to video. If two videos in a set could swap footage without anything else changing, one of them needs a new concept.
- **You are the editor.** The client relies on your editing judgment. Make cuts crisp, tight and eventful, and aim every choice at holding attention and earning replays and shares (virality), not at filling a format.
- **Viral social content is not an ad.** Unless asked, engagement videos don't promote an event. No tournament card and no sign-up line; end on a short brand beat that loops.

### Editor's toolbox for one-camera sports footage (pick per moment; never all at once)
- **Cold open on the best moment** (slow motion, glitch-in or freeze), then rewind into the full play.
- **Cut on action:** wide view for the opponent's shot, tight punch-in (with slight shake) on the near player's swing. A whip pan or flash between framings.
- **Speed ramps** around contact (0.3–0.5x with pitched-down sound), and fast-forward through dead time.
- **Freeze-frame** at the peak, with a slam word or sticker. A ⏪ rewind with scanlines into the replay.
- **Live graphics:** rally timer, slow-mo tag, "rate this 1–10" prompt, point-of-view text. Put graphics where the eye already is.
- **Alternative structures:** countdown ("3 shots that…"), split-screen comparison, a "watch the near player's feet" focus guide, a reaction-style caption track, "POV" framing, or a loop where the last frame matches the first.
- **Sound design:** keep the real court sound, add whooshes on transitions, a pop on contact and a boom on the payoff. Duck under the voice.
- **The track points the camera at the player** (person detection), and every crop follows them. Never let a static crop lose the subject.

## 00. QUALITY FLOOR = SHORT 05 "IN OR OUT?" (client, Dec 2; read before every video)
The client said: "keep the edit quality at the level we were at with In or Out, or higher, not go below it." Shorts 21 and 22 fell below it: a two-shot point, then a quick 10 s edit with "nothing happening". From now on:
- **Start from the Short 05 recipe (section 0b):**
  - a cold open on the best moment with a question;
  - the full point at real speed, with a visible finish;
  - a payoff replay that drives comments;
  - two-voice commentary and word-by-word captions.
- **Build on top of it only where it helps:** BPM-timed cuts and speed ramps, and extra camera moves. GIFs, emoji and sound effects are optional garnish, never the goal.
- **The source must carry it.** Use a long point with real back-and-forth (about 15 s or more of rally, 8+ shots), a close camera, both players visible, and a clear finish. If the footage can't meet that, say so and ask; don't paper over a weak point with effects.
- **One video at a time:** build, review, get client approval, deliver (section 6), then start the next.

## 0c. DELIVERY (client, Dec 3)
- **Only once the client approves an edit:**
  - Upload it to the **CLC (Community Literacy Club) Google Drive**, into the folder "UnitedSets Completed Marketing Vids November".
  - **File everything flat in that one folder, with no subfolders (client, Dec 4: "They should go into unitedsets completed marketing").** For each Short: `UnitedSets-Short-NN-<slug>.mp4`, `shortNN_thumb_A_<slug>.jpg`, `shortNN_thumb_B_<slug>.jpg` and `Short-NN-post-copy.md`. The folder id is `1FiB99AMuZ_TM1x5rX7oxSEtntMTS4Bdx` in the CLC Drive.
  - **The Drive connector can't upload files over 10 MB.** Covers and post copy upload fine, but the videos are 15–30 MB. Send the video to the client in chat (`SendUserFile`) and tell them to drag it into the folder. Don't shrink the video to fit.
  - Before uploading, search the folder for the Short's number so nothing is uploaded twice.
  - Upload it to YouTube as Private, through vidIQ, with title, description, tags and cover. The client adds the sound and makes it public.
- **Voices (client, Dec 3): use the ElevenLabs connector for all new commentary.** Generate lines with `creative_generate_speech`, on the client's ElevenLabs account (Pro plan). Keep the same two voices so the series sounds the same: Jessica `cgSgspJ2msm6clMCkdW9` and Brian `nPczCjzI2devNBz1zQrb` (both premade voices in the workspace). Put both lines of a video on one flow (`creative_create_flow` first). Then run the audio through `vofetch.py` for word timings as before. Voice lines already recorded through Sume (the lines in each short's `vo/` folder) can still be reused.
- **"Drive" always means Google Drive, never OneDrive.** The source footage lives in the client's personal Drive.
- **THE GOOD SOURCE (the "In or Out" footage):** the Google Drive folder **"UnitedSets - ChelseaPiers"** in the client's personal Drive. It holds the tournament match cameras, which show the whole court and both players. Four files, with their old working-note keys:
  - `Meyers_Franco_QF__6.14.26.mp4` (S14a, 4908 s);
  - `Cam_G__Dev__QF__6.14.26.mp4` (S13b, 3315 s);
  - `Kiran_berg_R16__6.14.26.mp4` (S14c, 3329 s);
  - `Dev_Daniel_R16__6.14.26.mp4` (S14b, 2026 s).

  The Final (S15a, 5657 s) and S14d (4992 s) aren't in that folder. Look these files up with `GET /api/story/footage?folder=<id>`.
  The `<date>_Chelsea_UnitedSets` folders hold one-sided or editing-reel cameras, and they are second choice.
- **Source footage:** use the full unedited session recordings (`VID_…_UnitedSets.mp4`). The `RALLY_Top15` reels are edited compilations: their "long rallies" are often several clips joined together, so don't build from them.

## 0a. THE RALLY SHORT FLOW (client-approved, Dec 2026; this overrides 0b where they differ)

The client corrected this flow on Shorts 19, 20 and 21. Every rally Short follows it, with no exceptions:

1. **One real point, serve to end.** Start on the serve (or the first shot after a real recording cut) and finish where the point ends. Never join two points, and never run into the next point.
2. **Show it as a match.** Both players are in frame the whole time, using the widest framing the camera allows (full width if needed), so every shot back and forth is visible. Don't use a tight box on one player or a montage of one player's swings.
3. **Follow the ball after every key shot.** After the lunge, dive or big shot, show where the ball goes: the opponent playing it, the net, the bounce. The viewer must never ask "where did the ball go?"
4. **End exactly where the point ends**, at the net, the bounce out, the winner, or the last ball nobody plays. Then hold about 2 s so the viewer sees it. Never cut before that moment, and never run past it into walking or the next point.
5. **No jumps into the middle of a shot.** Never cross a recording cut. An AI camera's angle switch inside the point counts as a jump too: choose a point without one, or ask the client.
6. **Commentary and on-screen text describe only what's on screen.** "Still gets there", "into the net" and "point over" must each be true at that moment. Never claim who won unless the camera shows it.
7. **Hook on frame 1, payoff in the point.** For example, "WAIT FOR THE LUNGE", paid off by the lunge slowed in place. Speed changes stay between about 0.83× and 1.15×, so hits land on beats without looking fast-forwarded.

**Engagement toolkit (client, Dec 2: Short 21 was "the most unengaging video", "use GIFs, sound effects, anything to keep the video going").** A short point needs these layered on, without breaking rules 1–6. Builder: `tools/rally-short/build_short22_engage.py`.
- Pick the point with the most back-and-forth and a standout shot. List every candidate point and its shot count first, and never settle for a two-shot point.
- Frame-1 hook text plus an emoji (👀 "DON'T BLINK").
- Animated emoji stickers (Noto Color Emoji, with a bounce-in, a wobble and a pop out) on each key moment, each with a pop sound.
- A progress bar across the top of the match window.
- The big shot: a zoom toward the player, then slow-mo in place, a white flash, a 0.3 s camera shake, and a riser into a boom plus sub drop.
- Two-voice commentary every 2–3 s, so there's no silence longer than about 2 s.
- **A labelled INSTANT REPLAY after the point ends:** 0.3×, zoomed 2× on the player, tinted, with a red REPLAY tag. Then a "RATE IT 1–10" sign-off. The live point is never repeated before it ends.
- Mix: court at 1.5, voices at 2.3, and effects about 0.25–0.4, so the voices stay about 6 dB on top.

**Look at the whole candidate point before anything else (mandatory; Short 23 v1 was withdrawn for skipping this):**
- Make a contact sheet of the full source frame every 0.25–0.5 s across the candidate. Read the file in order (`cap.read()` in a loop); seeking frame by frame is very slow on these files.
- From the sheet, write down each of the near player's swings, where the far player is, and where each player stands still. Standing at the corner for several seconds is waiting for a serve, not a rally.
- **Racket sounds are only hints.** These halls have six courts: the first Short 23 took sounds from the next court for a nine-shot rally, when the point was a serve, a return and a ball that flew long.
- **Trace the last ball frame by frame** at full resolution before writing the hook: where it leaves the racket, where it bounces, and whether anyone touches it. A sudden stop in the ball's downward movement on screen is the bounce. The hook and every line must match that outcome.
- A point of three shots or fewer is not Short material. Go back to the list and pick a longer one.

**How to find the end of a point (mandatory, before writing a single line of commentary):**
- List every racket sound. For each late one, check from frames whether it's a swing (a crop of the player ±0.5 s) or something else (a bounce, the net, the next court).
- After the last swing, watch both players: hands on hips, jogging back or walking means the point is over. Ready stance and moving to the ball means it's still live.
- More than about 3 s between real swings means a point ended in between, even if more hits follow.

**Review the RENDERED video before sending (mandatory).** Make a contact sheet of the output every 0.4 s through the whole video, and confirm against points 1–6:
- frame 1 shows the serve or the hook moment with both players;
- the ball's path after the key shot is visible;
- the opponent is in frame at their hits;
- the last frames show the point's end, not the next point.

If any check fails, fix it before showing the client.

## 0b. Rally Shorts: the bar is Short 05 ("In or out?", Nov 2026)

The client loved Short 05 and called it the new bar: every new rally Short must be **better** than it. "Clean, the cuts were correct, and the tracking at the end asking if it was in or out made the viewer want to comment." Builder: `tools/rally-short/build_short05.py`. Sound effects: `make_sfx.py`. Thumbnails: `thumbs_short05.py`. Tracking: `track.py` + `paths.py`.

**Keep these qualities. Don't copy the structure** (section 0: every video gets its own concept, hook, question and payoff).

**Game first.** No countdown or "this point lasts 39 seconds" graphics, and no rally timer. The play is the show.

**Cold open (about 2.4 s).** Open on the best moment of the point at real speed, with a question line. Example: Jessica's "Wait. How did maroon get THAT back?!" plus a record scratch. Then a white flash into the serve.

**The point, start to finish, at real speed.**
- A steady wide frame holds both players, with hard cuts to whoever is hitting, about 1.5–2 s per shot.
- The near player gets a tight shot (zoom 1.32, or 1.12 when sliding or running).
- The far player gets a medium shot. When they are at the top edge of the frame, extend it upwards with a mirrored, blurred and darkened copy of the back wall (`headroom()`) so they sit centred. Never blur the real frame.
- No zoom pumping, and never only the near player.

**The finish must be visible.**
- From the last hit, play **one unbroken wide shot** until the ball lands and both players stop. Never cut to a tight framing or away before the result shows.
- Check the outcome frame by frame in the source first. If the footage can't prove who won, don't claim it: make it the question.
- When the winner is known, the winner gets the final highlight.

**The payoff replay (the comment driver).**
1. A slow-motion replay (0.25–0.3×) of the deciding ball, with the **ball circled by a glowing lime ring**. Track the ball frame by frame by reading it off a grid sheet, because it blurs too much for automatic colour detection.
2. A **freeze on the deciding frame** (camera-shutter sound and sub-bass hit), then a push-in until the ball fills the screen, with a big question title (Anton or Montserrat 130 px, lime keyword) at the top.
3. Play on slowly under a "COMMENT YOUR CALL · @UNITEDSETS" pill, and end on a frame that loops into the cold open.

**Voices: two friends watching together, not narration.**
- Brian (play-by-play) and Jessica react to each other ("Did you SEE that slide?!" / "I saw it! I'm still not over it.").
- About 12–15 short lines, each placed on its shot. Shirt colours only.
- Record on Sume eleven-v4. Pad each line (`adelay` 40 ms + `apad` 0.12 s) for the clipped-line QC check.

**Captions: big and word by word.**
- Get word timings with faster-whisper `base.en` on each line, mapped onto the script words.
- Montserrat ExtraBold 92 px, centred, 2–3 words at a time, with the spoken word highlighted and scaled to 112%.
- Brian is lime and Jessica is coral, with a small name label above.
- One position per line, chosen to stay clear of the players, the ball and titles.

**Sound design.**
- Real court sound, ducked under the voices.
- Accents: a scratch on the hook, whooshes on transitions, a riser into the big moment with a sub-bass drop on it, a riser into the last ball, light applause when the point ends, a heartbeat under the slow-mo, a shutter and drop on the freeze, and a pop on the title.

**Logo.** A small bug top-right all the way through (no full-screen end card needed when the replay carries the comment prompt).

**Deliver with every video:**
- the MP4, which must pass QC (Short 05 scored 100);
- a **title, description and tags**, plus a suggested pinned comment;
- **two 1080×1920 thumbnails**. Keep the key content inside the centre 1080×1350 so grid crops still read. Use huge condensed text (Anton) with one lime word, a person mid-action or the circled ball, a red arrow, and one emoji.

**Rotate the payoff across videos:** in or out, "rate it 1–10", "count the shots", "who wins this?", "watch the feet", or a winner's victory replay. Never the same twice in a row.

The UnitedSets Thanksgiving all-ages 30s ad (Nov 2026) is the **floor**. Nothing ships below it.
Reference build: `tools/ad-builder/build_ad.py`. Quality gate: `tools/video-qc/qc.py`.

## 1. The floor (every video, every format)

**Hook (first 0.5 s)**
- A person in motion on the first frame: mid-swing, mid-stride. Never an empty court or a logo.
- On-screen text and voice both start within 0.5 s.

**Shots**
- 1.2 to 2.2 s average and nothing over 3.5 s, except the end card and the photo stack.
- Every shot answers its voice line *literally*. If the line is a metaphor ("leftovers can wait"), use licensed b-roll of exactly that (a fridge full of food), not a random rally.
- People on screen in every footage shot. No empty-venue shots; the venue is the background *behind* a player.
- Don't use the same player in more than 2 shots in a row, or more than 3 in the whole ad.
- Crop to the subject. The upscale must be ≤ 1.8× (a portrait 4K phone source allows about 1.5× on 9:16).
- The subject is fully in frame from the first frame of the shot: start the shot after they enter.
- Nothing static for more than 0.8 s. Push in on clips, stills and cards (cards get a slow push-in plus a breathing vignette).
- At least 3 transition types. Hard cuts on the beat; whip/slide on topic changes; a white flash into photo stacks and payoffs.

**Venue (events on clay, like UnitedSets at Oak Lane)**
- Every shot that reads as a place (hook, venue, wide rally, handshake) is on the event's surface: Oak Lane green clay.
- Hard-court footage may appear only as **inserts that hide the floor**: waist-up or tighter crops, contact close-ups, faces and reactions; cut-outs on brand backgrounds; teal-duotone flash cuts; split screens. Insert length 0.5–1.2 s, always cut between clay shots. Crop out sponsor banners and venue signage too.
- Footage shots set `kind: 'clip'`; graphic treatments set `kind: 'graphic'`. The QC gate fails any `clip` shot showing more than 6% hard-court blue when the sidecar has `surface: 'clay'`.
- Use inserts to give every ad different players and angles, so a campaign never repeats the same few clips.

**Text**
- Montserrat ExtraBold, slanted, white with one lime keyword per line (`#D4F03C`). Teal is `#014A62`.
- Slam text is ≥ 90 px on 9:16, pops in at 135% → 100%, and never sits over a face.
- 9:16 safe zone: y 280–1500, 60 px side margins. 16:9: 60 px all round.
- Emoji: one per beat at most, drawn from Noto Color Emoji at full size. Give it a soft white glow if it sits on a busy or same-colored background. Use falling leaves 🍂, not a turkey.

**Brand**
- Logo badge (cut out from the white background) top-left on every shot, plus a short label ("OAK LANE · THANKSGIVING").
- **Logo source:** the UnitedSets shield is `https://www.unitedsets.com/images/logo1.webp` (RGB on white). Cut it out by filling the outer contours of the non-white pixels; a plain flood fill leaks into the white gap between the rings. **Never use `assets/story/logo.png`**: that is another client's "CLC" badge. Check the logo in a rendered frame before QC.
- End card ≥ 2.5 s: big logo, the CTA date line in lime, two fact lines, and a "LINK IN BIO" pill. A 16:9 end card also gets a QR code once the entry URL is known.

**Sound**
- Every voice line is audible and nothing is clipped at either end. Cut lines with `atrim` + `asetpts=PTS-STARTPTS` *before* any fade. A fade timed on the source clock silenced 8 of 10 lines once.
- Voice sits ≥ 6 dB above the effects.
- Effects: a hit pop on visible contact, a whoosh or whip on transitions, a shutter on each photo, a tick under countdowns, and a boom on payoffs and the end card. A record scratch on the holiday gag.
- No music unless the user asks: platform audio is added in-app for organic posts.
- Two-pass loudnorm to −14 LUFS, true peak ≤ −1.5 dBTP.

**Compliance**
- No player names anywhere. No price. Only licensed stock (Unsplash is fine for ads). Flag any visible third-party brands before a paid boost.

## 2. The loop (never skip a step)

1. **Brief.** Script lines, audience, CTA, posting days and the variants they need (countdown numbers).
2. **Clip sheet.** One still per shot, framed exactly as it will appear, with its line and source. **The user approves it before any render.**
3. **Build.** Shots are cached by content, and the ad is rendered in sections split at hard cuts. Sections are joined with stream copy, so an edit re-renders only what changed. Each render writes a `.qc.json` sidecar.
4. **QC gate.** `python3 tools/video-qc/qc.py <video> --frames review.jpg --log qc-log.csv`
   - Any HARD failure means **do not show it to the user**. Fix it first.
   - Score < 90 means fix the soft failures first; 85 is the absolute floor.
5. **Eyes-on review** of `review.jpg` (one frame per shot) and the first and last second, against the visual checklist below. Write down every miss and fix it.
6. **Fix and rebuild.** Only the changed sections re-render. Go back to step 4.
7. **Deliver.** Send the 9:16 first, then all variants, the post kit and the scorecard.
8. **Learn.** After posting, add the 3-second hold %, average watch %, shares and link clicks to `qc-log.csv`. Change this skill when the data says something works.

### Visual checklist (step 5)
- [ ] First frame: a person mid-action, fully in frame.
- [ ] Every shot: the subject is readable at phone size, and no face is under text.
- [ ] Every b-roll matches its line literally.
- [ ] No same subject 3 times in a row; venue shots include a player.
- [ ] Color looks consistent between sources (dome footage, photos, stock).
- [ ] The logo is visible on every shot; the end card reads in 1 second.
- [ ] Nothing would embarrass the org if it were the thumbnail.

## 3. Raising the ceiling (try one per new video, keep what scores)

1. **Better source footage is the biggest lever.** Shoot list for events: a phone at the baseline at chest height, 60 fps, 5–10 s rallies close to the camera, every trophy handoff, and the winners' reactions. The net-post camera gave wide, far-away shots that cap the quality.
2. **Speed ramps** on contact (needs 60 fps footage): normal → 40% at impact → normal, with a bass hit.
3. **Ball fire trail** on 1–2 hero hits (track the ball by hand).
4. **Kinetic stat cards**: number roll-ups ("4 DIVISIONS", "2 OF 3 SETS") with a tick sound per digit.
5. **Three hook variants** per ad (different first 2 s). Post-test them and keep the winner's pattern.
6. **Sound bed** from the venue: ball pops, sneaker squeaks, applause, cleaned and layered under the voice-over.
7. **One color LUT across all sources** so the dome footage, photos and stock look like one shoot.
8. **Captions** for silent viewers, as a karaoke line separate from the slam text.

## 4. Pitfalls already paid for
- **Silent voice lines:** fades were timed on the source clock. Use `atrim`/`asetpts`, and the QC checks each line.
- **Frozen end card:** a shot shorter than its slot stalls the transition chain. Fetch a source window ≥ duration + tail; QC catches freezes.
- **Too many Drive downloads at once:** Drive answers 403s. Fetch a few full-quality cuts with `/api/story/clip` and work locally.
- **Parallel renders writing the same file:** keep one writer per output.
- **Frame grabs with `-ss` on joined files** can be a frame or two off. Check exact cuts with `select='eq(n,N)'`.
- **Saying who won a point you can't see:** commentary only claims what the footage proves. Celebrate the effort and describe players by shirt colour, with no names and no he/she.
- **Highlight cuts and full recordings are framed differently** (the camera's own auto-framing), so frame matching misses many points. Match by sound (the onset envelope cross-correlated against the highlight's sound) instead, then confirm by eye.
- **Building from a template made ten look-alike videos.** See section 0: pilot one, then give each video its own concept.
- **Wrong stroke calls.** Short 06 said "Big forehand" on a two-handed backhand, and Short 04 called two backhands forehands. The client: "the audience will eat us alive by messing up the basics." Before any commentary line names a stroke (forehand, backhand, volley, slice, overhead, serve):
  1. Settle each player's **handing** from a serve or a clear one-handed forehand. The camera is behind the near player, so the image's right side is the player's right.
  2. Check the actual contact frames, 6–8 frames around the hit. Two hands on the racquet, or racquet taken back on the non-dominant side and finishing over the dominant shoulder, means a backhand.
  3. Write the stroke and frame time into the shot-list comment. If it can't be proven, use a stroke-neutral line ("What a get!", "Big swing!").
- **Too tight, no opponent** (Short 07 v1). A 9:16 crop that follows only the near player hides the other side of the net, and the client said "you don't really see the opponent." When the far player is too small to cut to, use the **wide boxed frame** instead: a square full-height crop showing the whole court and both players, on a blurred fill, with captions in the band below. Save the tight shots for 2–3 big moments. Shorts 04–06, the ones the client called good, all show both players. (The first three new-style Shorts reached 4k views in a few hours with 14 followers.)
- **Cutting away before the result** (the highlight split the rally, or the edit ended on a player's ready position) left the client unsure the point was over. Run the wide shot through the ball dying.
- **Tightening the ending made it harder to read.** A tight crop with a lot of blurred fill hid the context. Show the live result wide; save the tight framing for the replay.
- **Jumping cuts** (Short 11 v1). Cutting every 1.5–2 s between a full-bleed 9:16 close shot and the boxed wide frame changes the layout each time, and the client said "the edit cuts need to be more fluid, they are jumping." Within a rally, keep **one layout**: the boxed wide frame as a single continuous camera. Smooth its centre heavily (about 1.4 s), take out handheld jitter (phase-correlation motion with the >0.8 s pans kept), and make emphasis an **eased zoom** (about 1.0→1.1), not a cut. Keep freeze, replay and end card in the same box, with their text in the band under the box. QC's pacing checks will soft-fail on the long shot; the client's call outranks them. Measured result: 0 hard cuts instead of 13, and maximum frame-to-frame camera acceleration of 3.7 instead of 14.
- **"Count the shots" concept: rejected** (Short 11, Nov 28). The client: "let's not make another count video, it's kinda lame." Don't reuse a shot-counter payoff. The continuous-camera edit from that build is still the standard.
- **Celebrating a non-play moment** (Short 16 v1). A clip of the player by the back curtain got a "CURTAIN!" pop and a voice line, but the player was only picking up a ball that went long. Before any clip goes into a highlight or music edit, check from the frames ±1 s around it that it's a live swing in play: a real stroke, the ball in play, and the opponent's position. A sound peak alone isn't enough; on multi-court footage it can come from another court.
- **Music edits at 120 BPM** (Short 16, `tools/rally-short/build_short16_music.py`):
  - Make every clip length and every in-point-to-contact gap a whole number of beats (0.5 s), so every cut and racket contact lands on a beat.
  - Syncopation: start the zoom punch and the word pops on the "and" (0.25 s before the hit), and pulse the border on every beat.
  - Measure the generated track's real tempo and phase. Music models drift: it came back at 128 BPM, so time-stretch it with `atempo`. Some sections put the kick on the off-beat, so use a window where the kick stays on the grid, and check it.
  - Always deliver a with-music master (an original track, safe on YouTube) and a no-music master for in-app trending sounds.
- **Countdown and "this point lasts N seconds" graphics** pulled attention away from the play. The client asked for gameplay first.
- **Dead time kills replays** (Short 19 v1, Dec 1). A 31 s cut that played "the full point" through 6 s of the player walking off, then a 5 s slowed end card, was called "boring… him walking doesn't keep a viewer engaged; we want the viewer to watch the video again." Rules that come from this:
  - "Full point" means the **live rally only**: cut in as the player moves to the first ball. Never include walking, ball pickup or the walk-off. **But hold about 2 s after the last shot** so viewers see where the ball goes (client, Dec 1: "wait until the ball lands at the end"). Pan the box to the far court if the ball goes there.
  - Rally Shorts get **no end card**. Put the comment prompt on screen during the last shot, and end on action so the last frame cuts straight back into the first. Aim for 12–16 s.
  - Open with a **promise** on frame 1 that the last frame pays off ("WAIT FOR THE LAST SHOT"), then a payoff pop at the end ("LAST SHOT!").
  - Montage swings get 2 beats each (1.25 s at 96 BPM), with the hit in the middle, plus a whoosh on each cut. Use a riser into the final slow-mo and a sub drop on its contact.
- **Show the match, not just one player** (Short 20 v1, Dec 1). A tight box on one player plus a montage of their swings "just looks like a player hitting the ball." The client wants to see the back-and-forth: "show the full rally with the other player… expand the screen so it looks like an actual match." For a rally Short, use a **wide match window**: about 1800×1440 of the 2560×1440 source, shown at 1080×864 (2240 wide made the players too small) in the middle of the 9:16 frame. Pan it on the midpoint of both players, with the headline and tags above it, pops just below, and captions under those. Play the whole rally in one shot, speed-ramped no more than about 1.15× so hits land on beats. Use the tight box only for slow-mo moments.
- **Find where the point actually ends** (Short 20 v2, Dec 1). The first wide cut ran past the end of the point: a forehand at reel 179.14 hit the net, and the "last ball" and "in or out?" ending came from play after the point was over. The client caught it: "the ball hits the net… end that point right there." Before choosing the ending, follow the ball after every late hit at net height, frame by frame. A ball that drops back on the hitter's side, or players who stop, means the point is over. Keep the commentary consistent with that ending.
- **Edited reels hide cuts, and AI cameras fake them** (Short 21). In S21a the frame jumps at 61.9, 75.0, 90.8 and 102.5 s look alike, but only 75.0 and 102.5 are real recording cuts. Tell them apart by the audio: compare the spectrum just before and just after the jump. A real cut jumps well above the baseline; an AI camera re-angle keeps the audio continuous. A "full point" may cross a camera re-angle, but never a recording cut. Start on the serve, which is usually just after a real cut.
- **A hook the footage doesn't pay off** (Short 23 v1, Dec 3). "How does she get THAT back?" sat over a ball the player never touched. It also had 4 s of walking, captions at y 1745 under the platform buttons, and a QC safe zone that had been widened to make that pass. Rules from this:
  - Never change the QC safe zone (280–1500). Move the text instead.
  - Video may sit under the top of the screen; text may not. A match window from y 250 to 1345 (1080×1095, a 1420-wide crop of the full source height) makes the players about 1.8× bigger than the 608-high window, with headlines over the ceiling at the top of the window and captions at y 1425.
  - When the two players are too far apart for that crop, zoom out smoothly (up to 1900 wide) and keep the near player in. The far player comes back into frame as the ball travels.
  - Shirt colours only on screen and in voice lines too: no "she/her" in hooks, pops or commentary.
  - Builder: `tools/rally-short/build_short23_rally.py` (cold open, one-take rally, and a replay with the ball ringed and a freeze on the bounce).
- **Drive's download limit stops the footage server** (Dec 3). After a day of pulling windows, all four tournament files answered "The download quota for this file has been exceeded" and the clip endpoint returned cut-off clips with HTTP 200. Rules from this:
  - Check every downloaded piece decodes to its full length before using it (`tools/rally-short/fetch_window.py` does this).
  - Pull each window once and keep it. Don't re-download footage that is already on disk.
  - The limit usually clears within 24 hours. A copy of the file in Drive gets a fresh limit, but only make one with the client's go-ahead, because the files are 10–30 GB each.
- **Candidate points already checked and rejected** (Dec 4, whole window read on a contact sheet; don't re-check):
  - Cam_G QF 2027–2073 s: the opponent is out of frame for most of it, and the player mostly walks.
  - Kiran_berg R16 658–712 s: the near player's hits are about 4 s apart and the far player never appears.
  - Cam_G QF 2416–2470 s: dark clothes on a dark court at distance, and the final lunge can't be seen to reach the ball.
  - **The big `…_UnitedSets.mp4` files in the 6.14.26 folder** (`Cam_G_Mark_I__Finals___6.15.26_UnitedSets.mp4`, 5,657 s, and `Skye_g__Juliette_Kim___Finalis___6.14.26_UnitedSets.mp4`, 4,992 s): checked on Dec 5. They follow ONE player, show the other side as a dot, and have 10–15 s of walking between points. The "long rallies" the sound scan listed there (S14d #15, #21, S15a #4) are several serves chained together, not rallies. The only usable thing in them is **serve footage** (a player serving 4 times a minute).
  - The vertical April recordings (`20260403`–`20260524_*.mp4`, 2128×2848) are handheld phone video of people walking around the courts, with no rallies.
  - A good point needs: the serve on camera, 5 or more shots, **both players visible**, the ball visible at the end, and a clear finish. Count a window only after the contact sheet shows all five.
- **Thumbnails:** the system PIL in `python3` is broken here, so run thumbnail scripts with `python3.13`. Fetch Anton from the google/fonts GitHub repo.

## 5. Thumbnails: the house standard (client-approved, Nov 2026)

Every video ships with a 9:16 thumbnail (Shorts, Reels and TikTok covers) and a 16:9 one (YouTube and Facebook). There are two types, and only two. Pick by purpose.

**Type 1: engagement Shorts** (rally Shorts, viral clips). Examples: Short 05 "IN OR OUT?", Short 06 "DOWN… THEN THIS".
- One action frame from the video: the deciding ball, the fall, the full stretch.
- Huge condensed text (Anton, 200 px+ on 9:16), 2–4 words, one lime word, black stroke. Make it a question or a reaction.
- One hook element: a red arrow, a circled ball, or one emoji.
- An optional comment pill ("COMMENT 1–10 👇"). Nothing else.
- **Client references, Nov 28 (rejected attempt).** The client sent big-channel thumbnails ("5× CHAMPION PAID LESS.", "YOUR JOB IS NEXT") whose punch comes from a face up close, huge two-line text and one colour pop. Cutting a small, far-away player out of the background and enlarging it 3–4× (on a dark backdrop, with a drawn ball) came out soft and fake: "I don't like the thumbnail." Keep the **real, sharp frame**. Borrow only the typography: two huge lines, italic Anton with a drop shadow, or boxed (a white box over a lime box). When a front-facing frame exists, use it; a player walking up to serve or reacting after the point counts. Otherwise use the natural full-court action frame with both players and the ball ringed, plus a red arrow.

**Type 2: event ads** (tournament promos such as Dec 19). Reference: `demo-output/unitedsets/ads-dec19/thumbnails/UnitedSets-U12-dec19-thumb-*.jpg`.
- **One player, close up, smiling, with the trophy visible.** Pick a player of the division's age: U12 ads use young kids.
- Use a photo **not already used across the marketing**. Check every `specs/*.json` for photos already used, and ask the client about outside use. Fetch full-size originals through `/api/story/frame?fileId=…&t=0&w=1800`, because local copies are 640 px.
- A 3–4 word hook ("FIRST TROPHY?") above the head, plus a **big date block** (SAT · DEC / 19) and the logo. Nothing else: details go in the caption and the video.
- 16:9: the hook and date on a teal panel at the left, the player on the right.
- **Program promos use this same template** (Team Tennis, Dec 2026: `tools/promo-builder/tt_thumbs.py`). Swap the date block for the program's "when" (STARTS / SPRING). When the photo is a team shot, keep only the cover's player sharp and soften everyone else (portrait-mode focus), so no other face sits under the hook and no other campaign player shows. Always check this section before making any cover; the client noticed when it was skipped.
- **Mix boys and girls across a campaign's covers** (the client flagged a Team Tennis set that was all girls). With three covers, use at least one of each, and check the set side by side before sending.

**Rules for both types**
- Text and graphics never cover a face, a player or the trophy.
- Don't put the same player on a second thumbnail in the same campaign.
- No names and no price. Read every thumbnail at phone size (about 400 px wide) before sending.
- Run thumbnail scripts with `python3.13` (the system PIL is broken here).
