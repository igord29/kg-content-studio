---
name: film-brief
description: Working rules for rendered films, animations and motion pieces (WebGL, three.js, Blender, Unreal, Cesium, GSAP, Lottie, physics sims), plus a library of 18 reference briefs. Use when asked to make a film or motion piece, or when a brief is called by number or name (e.g. "rings", "last tram", "brief 7").
argument-hint: "[brief number or name]"
---

# Film brief

If an argument was given (`$ARGUMENTS`), open `briefs.md` in this folder, find the brief whose number or name matches (the index table at the top lists all 18), and carry out that brief under the rules below. If no brief matches, show the index and ask which one. With no argument, apply the rules to the film the user describes.

## Rules

1. **Preflight before installing or cloning.** State the licence (flag noncommercial ones), any token or key needed (the user supplies it), credits that must stay on screen, install size, and whether the machine (GPU, VRAM, Python, OS) can run it. If it cannot, say so and propose the smallest working setup.
2. **Test tools, do not guess.** With an MCP-driven app, list the tools actually available and run one round trip (create, read back, delete). If it fails, stop and report.
3. **Stay in scope.** Work in one named collection or folder and leave everything else alone. Save a new versioned file after each stage.
4. **Gates.** Grey blockout, then light on grey, then final look. Stop at each gate and show stills. Write what an expert in the subject would laugh at, then fix the worst first, in order.
5. **Deterministic.** Everything depends on `t` alone: fixed timestep, seeded random, paused timelines moved by frame. Simulate once, bake to files, render from the baked data. Loops: first and last frame match.
6. **Real physics.** True sizes in metres, real masses and densities. No keyframed stand-ins for things that should be simulated. Drive effects from physical quantities (speed, depth), never from a timer.
7. **Measure, do not estimate.** Print the numbers with a threshold and pass/fail: per-frame checks, fps, energy, overlap, foot slide, file size, triangles, frame time, audio-to-picture sync (max one frame).
8. **Budget the render.** Time one clean full-size frame and multiply before committing. Over budget: give options first.
9. **Plain light first, effects last.** The scene must work with no post. Add effects one at a time with a before/after still, tone mapping last. Keep a setting only if it does something for the story.
10. **Critique own frames.** Render named stills and 100% crops, say what gives it away as fake or copied, fix the worst, repeat.
11. **Light and camera are specified.** Few motivated sources, every visible lamp really lights something, limited palette. Real focal length, height and move.
12. **Sound is part of the job.** Every film gets designed sound layers tied to on-screen events.
13. **Original only.** Invented names, signs and characters, no bought assets, no fake reviews or numbers.
14. **Deliver.** The named `.mp4` at the exact size, fps and length, plus the rebuild script or project folder and a list of what was faked.
