# Agent Guidelines for social_media_agent1

## Commands

- **Build**: `bun run build` (compiles your application)
- **Dev**: `bun run dev` (starts development server)
- **Typecheck**: `bun run typecheck` (runs TypeScript type checking)
- **Deploy**: `bun run deploy` (deploys your app to the Agentuity cloud)

## Agent-Friendly CLI

The Agentuity CLI is designed to be agent-friendly with programmatic interfaces, structured output, and comprehensive introspection.

Read the [AGENTS.md](./node_modules/@agentuity/cli/AGENTS.md) file in the Agentuity CLI for more information on how to work with this project.

## Instructions

- This project uses Bun instead of NodeJS and TypeScript for all source code
- This is an Agentuity Agent project

## Web Frontend (src/web/)

The `src/web/` folder contains your React frontend, which is automatically bundled by the Agentuity build system.

**File Structure:**

- `index.html` - Main HTML file with `<script type="module" src="./frontend.tsx">`
- `frontend.tsx` - Entry point that renders the React app to `#root`
- `App.tsx` - Your main React component
- `public/` - Static assets (optional)

**How It Works:**

1. The build system automatically bundles `frontend.tsx` and all its imports (including `App.tsx`)
2. The bundled JavaScript is placed in `.agentuity/web/chunk/`
3. The HTML file is served at the root `/` route
4. Script references like `./frontend.tsx` are automatically resolved to the bundled chunks

**Key Points:**

- Use proper TypeScript/TSX syntax - the bundler handles all compilation
- No need for Babel or external bundlers
- React is bundled into the output (no CDN needed)
- Supports hot module reloading in dev mode with `import.meta.hot`
- Components can use all modern React features and TypeScript

**Example:**

```tsx
// src/web/App.tsx
import { useState } from 'react';

export function App() {
	const [count, setCount] = useState(0);
	return <button onClick={() => setCount((c) => c + 1)}>{count}</button>;
}
```

## Film and motion work

Applies to any rendered film, animation or motion piece (WebGL, three.js, Blender, Unreal, Cesium, HTML/GSAP, Lottie, physics sims). Reference briefs live in `docs/film-briefs.md`; read one only when asked for it by number or name.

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

## Learn More

- [Agentuity Documentation](https://agentuity.dev)
- [Bun Documentation](https://bun.sh/docs)
- [Hono Documentation](https://hono.dev/)
- [Zod Documentation](https://zod.dev/)
