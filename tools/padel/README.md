# E2A Padel Studio

Reusable 3D padel production: ball physics first, bodies posed to the ball, film described as data. Opt-in, touches no basketball code.

| Step | File | What it does |
|---|---|---|
| Court | `court.py`, `template/src/padel/court.ts` | regulation court, walls, mesh, net |
| Ball | `ball.py` | flight with drag and spin, bounce on turf, glass and net; every contact is an event |
| Bodies | `body.py` | skeleton solver: planted feet, leg and arm IK, split step, clavicle, paddle grip |
| Play | `play001.py` | the point: strokes, routes, reactions -> `template/public/padel/padel001.anim.json` |
| Checks | `qc_motion.py` | legal serve, contact on the paddle face, planted feet, joint speeds, distances. 0 hard failures before a render |
| Edit | `edit001.py social\|edu` | shots, cameras, graphics, titles, subtitles, voice blocks, sounds. Each format has its own cameras |
| Picture | `template/src/padel/*`, `template/scripts/padel-bundle.mjs`, `padel-render.mjs` | Remotion + three.js on the gev2 engine; frames as files, a stopped render goes on where it was |
| Sound | `mix.py` | voice, court, room, graphics, music; -14 LUFS, true peak under -1 dBTP |
| Finish | `finish.py` | MP4, black/frozen frame check, loudness, contact sheet |

## A new padel video
1. Copy `play001.py`: set the ball (targets and times of each stroke), then the routes and the stroke keys of the players.
2. `python3 tools/padel/play00N.py && python3 tools/padel/qc_motion.py` until there are no hard failures.
3. Copy `edit001.py`: shots with cameras in court metres (x -5..5, y 0..20, net at y = 10, z up).
4. `node scripts/padel-bundle.mjs`, stills, half-size preview (`*-preview.film.json`), then the full film.
5. `mix.py`, `finish.py`, look at the contact sheet and at every contact frame.

Brand: `Brand` colours in `world.ts` and the logo in `template/public/padel/brand/client-logo.png` (not in the repository: it belongs to the client).
Several browsers can share a render: one process per range of frames (`--frames a-b`), about 1.7 GB each; one swangle browser uses one CPU core.
