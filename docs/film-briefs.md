# Film brief library

Eighteen reference briefs, kept verbatim. Read one only when it is called for by number or name. The working rules they share are in `AGENTS.md` under "Film and motion work".

| # | Name | Stack | Output |
|---|------|-------|--------|
| 1 | Glass buoy in a green swell | WebGL2 + LYGIA | buoy.mp4 |
| 2 | Market alley before opening | Blender MCP, Cycles | alley.mp4 |
| 3 | Courier van, big puddle | three.quarks | puddle.mp4 |
| 4 | Weather balloon over Naples | CesiumJS | balloon.mp4 |
| 5 | Boat on a salt desert | Blender Cycles | lowtide.mp4 |
| 6 | Rail handcar through the pines | Unreal 5.5 MCP | handcar.mp4 |
| 7 | Through the rings | three.js | rings.mp4 |
| 8 | Steel ball against pudding | Genesis World | pudding.mp4 |
| 9 | Five apple trees | Infinigen, Cycles | orchard.mp4 |
| 10 | Cargo trike, cobbled hill | three.js + Rapier | trike.mp4 |
| 11 | The last tram | three.js + pmndrs postprocessing | lasttram.mp4 |
| 12 | The statue takes a break | UniRig | break.mp4 |
| 13 | A lamp that builds itself | three-gpu-pathtracer | ember.mp4 |
| 14 | Forty harbours in bottles | three.js, gltfpack | harbours.mp4 |
| 15 | Night market opener | HTML/SVG + GSAP | lateplates.mp4 |
| 16 | Why bread rises | Lottie JSON, lottie-web | bread.mp4 |
| 17 | Launch film for a tide clock | HyperFrames | tidepool.mp4 |
| 18 | Paper strip music box | Tone.js + three.js | musicbox.mp4 |

---

## 1. Glass buoy in a green swell

Make a 9 second loop, 1080x1350, 60 fps, in plain WebGL2: an old glass fishing buoy riding a heavy green swell at dawn.

Use LYGIA only for the noise and lighting functions in the shaders. Clone it locally and tell me about its noncommercial licence before you do.

Water first, buoy later. I want long waves with a real back slope, thin crests where low sun shines through, foam that starts at a breaking crest and tears into strings as it slides down. The buoy has bubbles inside, a net of worn rope and a wet line. It must tilt with the slope under it and lag a little, because it weighs something.

Camera: 50 mm, half a metre above the water, bobbing slower than the waves.

Prove it: print the water height under the buoy against the buoy height for every frame. The first and last frame must match. Check a 100% crop of the foam.

Sound: wash, rope creak, one far gull. Save buoy.mp4.

## 2. Market alley before opening

You are connected to my open Blender through MCP for Blender. Work in a new collection called ALLEY and leave everything else alone.

Shot list, 12 seconds, 1920x1080, 30 fps, one take:
0 to 4 s: start low on a wet drain cover, slowly rise.
4 to 9 s: drift down a narrow covered market lane. Shutters half open, crates, hanging scales, tarps with water in the folds.
9 to 12 s: stop at one stall where a bulb flickers on.

Build modules at real size first: shutter, crate, awning, lamp, cable. Then place them with small random turns and gaps. Every lamp you see must really light something. Two colours of light only: tungsten and cold morning sky.

Rules: Cycles, AgX, no bought assets, invented shop signs. Save a new .blend after each stage.

After the grey version, stop and show me 6 frames. After lighting, tell me the three most fake things and fix them in order. Finish with alley.mp4 with drips, a shutter and a fridge hum.

## 3. Courier van, big puddle

A dented little courier van hits a deep puddle at 60 km/h, seen from the kerb, sun low behind it. 7 seconds, 1080x1350, 60 fps, slow motion on the splash.

The spray is the star. Build it from four separate three.quarks systems so I can tune them: a thick sheet from the front wheel, heavy drops that fall on arcs, fine mist that hangs in the light, and the small second splash when drops land. Tie the amount to wheel speed and water depth, not to a timer.

Material notes: chalky paint, road dirt along the sills, wet tyre walls, puddle that shows the van before it breaks.

Things that would make me reject it: round soft dots, drops moving at one speed, mist with no light from behind, spray in front of the wheel.

Run particles at a fixed step with a seeded random. Render frames 0, 2.1, 2.4, 2.8, 3.5 and 6 seconds and criticise them. Add tyre hiss, slap and falling drops. Output: puddle.mp4

## 4. Weather balloon over Naples

Question to answer with a film: what does a weather balloon see in the first minute above Naples?

Use CesiumJS and real coordinates. Launch from the harbour and rise toward the bay with the volcano ahead. Compress the climb into 14 seconds, 1920x1080, 60 fps.

Before coding, tell me which terrain and building data you will use, if it needs a free token from me, and what credit has to stay on screen. Keep that credit readable in the final video.

Camera hangs under the balloon: 28 mm, slow swing like a pendulum, period about 5 seconds, getting calmer with height. Morning light at the correct sun angle for 21 June, 7:30 local time. Add haze that thickens with distance.

Checks: the coast must match a map, no missing tiles in any frame (wait until everything is loaded before each capture), the horizon never jumps, altitude in the corner equals the camera height.

Sound: city, then wind, then almost nothing. File: balloon.mp4

## 5. Boat on a salt desert

FILM: "Low tide", 10 s, 1080x1350, 24 fps, Blender Cycles.

STORY: a wooden fishing boat stands on a dry salt flat. Wind fills its torn sail one last time, the hull creaks and leans two degrees. Then stillness.

SKILLS: from the Blender Skills repo copy only the ones for materials, cloth, lighting and camera. List them before you start.

GROUND: cracked salt plates with raised edges, brown water marks, fine grit blown in lines. No repeated tile visible from the camera.
SAIL: heavy canvas, patches, frayed hem, real cloth simulation pinned at five points, baked.
LIGHT: sun 8 degrees above the horizon behind the boat, thin dust in the air, long blue shadow toward us.
CAMERA: 65 mm, 40 cm from the ground, slow push of one metre.

GATES: show me grey blockout, then light on grey, then the final look. At each gate write what a carpenter would laugh at. Fix that first.

SOUND: canvas, wood, dry wind. DELIVER: lowtide.mp4 and the script that rebuilds the scene.

## 6. Rail handcar through the pines

I have Unreal Engine 5.5 open with an empty level and an Unreal MCP server connected. First list the tools you really have and test one: place a cube, read its position back, delete it. If that fails, stop and tell me. Do not guess.

Then build a small ride: a two person rail handcar rolling through a pine valley. W starts it, S brakes.

Step one is only grey shapes: 400 metres of track with one bend, one trestle bridge, one tunnel. Step two is feeling: slow start, rail clicks every joint, pump arm linked to wheel speed, slight lean in the bend. Step three is the picture: morning fog between the trunks, light through the tunnel exit, gravel, ferns near the rail only.

Save after each step and keep the frame rate above 50 on my machine. Measure it, do not estimate.

At the end record 12 seconds from a low side camera, handcar.mp4, and give me a list of what you had to fake.

## 7. Through the rings

Make me feel small in 10 seconds.

We drift just above the rings of a pale gas planet and then sink through them. From far away they look like a solid disc. Up close they turn into thousands of dirty ice boulders, each one rolling slowly, and suddenly we are between them.

three.js only, code only, 1920x1080, 60 fps. One sun, far left, hard and white. The planet throws its shadow across the rings and the rings throw thin lines back on the planet. Black stays black: very few stars, no coloured nebula, no lens flare.

Scale is the whole trick. Three sizes of ice, the nearest one bigger than the frame and slightly out of focus. The camera never speeds up, only the rocks tell you how fast you are.

Everything must depend on t alone, so any second can be redrawn. Render six stills, tell me what gives away that it is a computer picture, fix the worst thing, repeat three times. Low rumble, no music. Save rings.mp4.

## 8. Steel ball against pudding

Set up a tiny physics comedy on a white kitchen counter, 8 seconds, 1080x1080, 60 fps.

Beat 1: a steel ball rolls in, very sure of itself.
Beat 2: it hits a caramel pudding. The pudding swallows the force, wobbles, gives the ball back.
Beat 3: the ball rolls off, knocks a small jug, and cream spreads over the counter.

Solve all three with Genesis World in one scene: rigid ball and jug, soft pudding, liquid cream. Check first that my Python, PyTorch and GPU can run it and tell me the install size. Use true sizes in metres and real densities.

Bake the result to files, then render from the baked data so the picture never changes between runs.

Numbers I want to see: ball energy never rises on its own, deepest overlap between ball and pudding under 1 mm, cream volume stable within 3%.

Look: window light from the right, glossy caramel, a fingerprint on the steel. Sound: roll, plop, clink, spill. Export pudding.mp4.

## 9. Five apple trees

I want an orchard where no two trees are cousins.

Use Infinigen to grow five old apple trees from five different seeds. Start with one tree, show it to me from below and from ten metres, and only then grow the rest. If my system cannot run it (Windows support is experimental), say so and suggest the smallest working setup.

Film: 11 seconds, 1080x1350, 30 fps, Blender Cycles. Walk between the trunks at knee height, stop, tilt up into the crown until the sun sits behind a leaf.

What to care about, in this order:
1. Bark: deep cracks, lichen on the shaded side.
2. Leaves: light passes through them, some are bitten, some yellow.
3. Ground: fallen apples, long grass bent where I walked.
4. Wind: one gust crosses the orchard from left to right, trunks almost still, tips moving most.

Overlay two leaves and two branches at 100%. If they look like copies, change the seeds. Bees, grass steps, one apple dropping. Result: orchard.mp4 plus the seed list.

## 10. Cargo trike, cobbled hill

Physics test disguised as a film. A three wheeled cargo bike full of oranges comes down a steep cobbled street, a bit too fast.

Engine: three.js for the picture, Rapier (rapier3d-compat) for everything that moves. Fixed step of 1/240 s, simulate once, store all poses, play them back by time.

Give the trike real mass, suspension travel, tyre grip and a high centre of gravity. The oranges are 60 loose bodies in a crate. I will not accept keyframed bouncing.

Camera A, 0 to 4 s: chase, one metre behind the rear wheel, 24 mm. Camera B, 4 to 8 s: fixed at the corner, the trike slides past and three oranges escape toward the lens.

Report a small table: suspension min and max, longest time a wheel is in the air, slip angle in the corner, number of objects that pass through the ground (must be zero).

Late summer sun, dusty shop walls, worn green paint. 1080x1350, 60 fps, 8 seconds. Rattle, freewheel, brake squeal, thuds. trike.mp4

## 11. The last tram

Night, light rain just over. An empty old tram waits at the last stop, then pulls away. 9 seconds, 1920x1080, 60 fps, three.js with the pmndrs postprocessing library.

Do it in two passes and show me both.

Pass one has no effects at all. Get the scene right with plain light: warm windows, one cold street lamp, wet rails and stones that reflect them, dark buildings with only a few lit rooms. If it looks dull here, effects will not save it.

Pass two adds, one at a time, with a before and after still: soft bloom only on things brighter than white, shallow focus on the tram number, a touch of grain, a gentle vignette, tone mapping last. Keep a setting only if I can say what it does for the story.

Sparks from the wire at 4.2 s must light the roof and the puddles for three frames.

Watch for: glowing grey walls, blurry edges around the pole, crushed blacks. Hum, relay click, spark, wheels fading out. lasttram.mp4

## 12. The statue takes a break

Role: you are the character team. Subject: a mossy garden statue of a gardener with a watering can, my own design, 1.7 m. At closing time it looks left, looks right, steps down from its plinth and leaves.

Pipeline
1. Model the statue in one clean mesh with arms away from the body. Show front and side.
2. Use UniRig to predict the skeleton and the skin weights. It needs an NVIDIA card with 8 GB or more, so check mine first. It gives bones, not acting.
3. Test the rig: bend each elbow and knee 60 degrees and show me the creases.
4. Animate by hand in code: weight goes over the standing foot before the other one lifts, heel lands first, the can swings late.

Measure foot slide on every planted step, limit 5 mm. Stone does not squash, so keep the volume.

Shot: 10 s, 1080x1350, 30 fps, one locked camera, 40 mm, evening light through hedges. Stone grind, gravel, crickets. Save break.mp4 and the rigged GLB.

## 13. A lamp that builds itself

Product film for something that does not exist: a brass and milk glass table lamp called Ember. 12 seconds, 1080x1350, 24 fps.

Seven parts lie on dark linen. The base rolls upright, the rod threads itself in, the cable feeds through, the shade floats down and seats with a tiny bounce. Click. Light on. The whole mood changes from cool to warm.

Render path: normal three.js while you design, three-gpu-pathtracer for the final frames. Before you commit, time one clean frame at full size and multiply. If my GPU needs more than two hours, tell me the options.

Details that sell it: brushed lines around the base, a soft thumb mark, thread you can count, glass that glows deeper where it is thicker.

Accept a part only when it could be machined. No part may pass through another one: check distances on every frame of the assembly.

Name on screen for the last 2 seconds, small, one weight. Metal on cloth, thread, click, room tone. ember.mp4

## 14. Forty harbours in bottles

Target: a shelf with 40 glass bottles, each with a complete tiny harbour town inside, and it still runs at 60 fps in a browser on a normal laptop.

Make eight towns by code, each from another material: cork, sugar, slate, felt, tin, matchsticks, wax, paper. Vary them into forty with seeds. Go wild with detail: ropes, gulls, laundry, a lit window that is the only one.

Then do the boring part properly. Export to GLB, run gltfpack from meshoptimizer, make three detail levels, switch by size on screen.

I want this table filled with measured values, not guesses: file size before and after, triangles before and after, frame time on the full shelf, frame time inside one bottle.

And a test picture: original left, optimised right, at the closest camera distance. If I can spot the difference, use less simplification.

Finally record a 15 second flight along the shelf and into bottle 23, 1920x1080, candle light, no cuts. harbours.mp4 and an index.html I can open.

## 15. Night market opener

9 seconds of motion design for an invented night market called "Late Plates". 1080x1350, 60 fps, HTML and SVG, one GSAP timeline, paused and moved by time only.

Palette: ink, rice white, chilli red, one hit of lime. Type: one wide heavy face from a free licence.

Music grid is 120 BPM, so one beat is 30 frames. Put every landing on it:
beat 0: plate slams in, already full size, frame 0 is a poster
beats 2 to 5: four dishes spin out of it like cards
beat 6: receipt prints down, text types with it
beats 8 to 11: everything folds into a map of stalls
beat 12: name, date, hold still for 2 seconds

Fast in, small overshoot, calm settle. Neighbours start 2 to 3 frames apart. Nothing fades in when it could arrive. No two moves in a row with the same direction.

Show me 8 frames in a row around beat 2, then tune the spacing. Claps, plate hits, printer. lateplates.mp4

## 16. Why bread rises

Explain to a ten year old why bread rises. 20 seconds, flat vector cartoon, own characters, no copy of any known channel.

Script, one line per scene:
"Meet yeast. It is asleep." (grey blob in a packet)
"Warm water. Sugar. Party." (blob wakes, eats a cube)
"It burps tiny bubbles." (bubble with a surprised face)
"The dough traps them." (stretchy net closes)
"Oven on. Puff!" (loaf swells, opens its eyes, steam)

Draw each scene as clean shapes with named groups. Write the animation as Lottie JSON and play it with lottie-web, moving to exact frames. No After Effects needed. Keep each file under 150 KB and use only features the player supports.

Style: thick rounded forms, five colours, soft grain from the page, never from the JSON. Acting matters more than detail: anticipation before every jump, eyes move first, then the body.

Test: hide the words. Can you still follow it? If not, fix the drawing. Then add voice-free sound: pops, stretch, oven ding. bread.mp4 at 1920x1080, 30 fps

## 17. Launch film for a tide clock

Product: Tidepool, an invented app that shows when the sea comes back. Job: a 16 second launch film, 1920x1080, 60 fps, built with HyperFrames from plain HTML.

Write the five sentences first and show them to me. Maximum six words each. Then storyboard them as five scenes, each with one big idea: a line that breathes, a clock face made of water level, a map pin that gets wet feet, a phone screen with the real interface, the name.

Every scene must hand something to the next one: the line becomes the horizon, the horizon becomes the clock hand. No plain cuts, no template slides, no fake reviews or download numbers.

Interface text has to be readable on a phone at arm's length. Use one accent colour, sea green, and lots of quiet paper white.

Preview it, look at the first frame of each scene and the middle of each handover, then render locally. Beat at 100 BPM, water sounds on the handovers. Output tidepool.mp4 and the project folder.

## 18. Paper strip music box

Start with the ear. Compose a 16 second music box tune in 3/4 with Tone.js: a melody people can hum after one listen, a second voice that answers it, one wrong note near the end that gets corrected. Render it offline to a WAV and give me the note list as JSON.

Now let that JSON build the picture. A strip of cream paper with punched holes runs through a small brass music box. Each hole is one note: position is pitch, distance is time. When a hole reaches the comb, that tooth lifts and snaps, a grain of dust jumps, and a thin line of ink draws one petal on the paper behind it. By the last note the petals are a full flower.

If I change a note in the JSON, sound and picture must both change.

Check: distance between note time and tooth snap, maximum one frame. Paper never slips. Macro lens, warm desk lamp, paper fibres visible. 1080x1350, 60 fps, three.js for the picture. musicbox.mp4
