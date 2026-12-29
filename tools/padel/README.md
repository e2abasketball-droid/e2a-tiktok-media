# E2A Padel Studio

Reusable 3D padel production: ball physics first, bodies posed to the ball, film described as data. Opt-in, touches no basketball code.
**New films use Studio V2.** V1 (second half of this page) stays as it was for the film that was made with it.

## Studio V2

Python is `/opt/venv-bpy/bin/python` (a venv with `bpy==5.3.0 numpy scipy fonttools brotli`); set `OMP_NUM_THREADS=1`.

| Library | File | What it gives |
|---|---|---|
| Players | `athlete/build_players.py`, `athlete/players.json` | four padel bodies (CC0 base), faces, proportions, hands with the solved grip |
| Grip system | `athlete/grip.py` | hand closed on the handle joint by joint; ONE constant transform hand -> racket that solver, renderer and judge all read |
| Clothes | `athlete/garment.py`, `export_wear.py` | T-shirt and shorts cut from each body; kit colours and logo places in `v2/wear.ts` |
| Cloth | `athlete/cloth.py`, `athlete/drape.py` | simulation on the moving body, then folds kept and buckling removed (2.2 cm) |
| Ball | `motion/rally.py`, `ball.py`, `court.py` | one ball for the whole rally: gravity, drag, turf, glass, net; true position at any time |
| Animation | `motion/player.py`, `motion/arm.py`, `motion/skeleton.py` | intent in, body out: planted feet, split step, hips before shoulders, eyes on the ball, arms as one least-jerk movement with exact contacts |
| Play | `play002.py` | routes, footsteps, strokes and reactions of the four players |
| Judge, movement | `qc002.py` | 123 rules measured again on the finished file: hand that holds the racket, grip, contacts, feet, joints, ball against everything, legal serve |
| Edit | `edit002.py social\|edu` | shots, cameras, graphics, titles, subtitles, sounds; each format has its own cameras |
| Judge, cameras | `qc_view002.py` | every strike is in the picture and not behind the tape, a body or a title; camera speed; nobody at the lens |
| Judge, texts | `qc_text002.py` | margins, logo, size, reading time, no title over head, racket, body or ball |
| Judge, frames | `qc_frames002.py` | the rendered frames: ball visible where the play puts it, logo untouched in every frame, no black or burnt frame, no flash (light that changes in one frame outside a cut) |
| Picture | `template/src/padel/v2/` | `court.ts`, `hall.ts`, `arena.glsl.ts` (place), `cast.ts`, `wear.ts`, `racket.ts` (players), `gfx.ts` (tactical graphics on the floor and in the air), `Overlay.tsx` (titles), `spec.ts` (the vocabulary of a film) |

### A new film with V2
```
P=/opt/venv-bpy/bin/python; export OMP_NUM_THREADS=1
$P tools/padel/athlete/build_players.py && $P tools/padel/athlete/export_wear.py          # once, or when a body or garment changes
$P tools/padel/play00N.py && $P tools/padel/qc002.py <anim.json> --json report.json        # until every rule passes
for p in S1 S2 R1 R2; do $P tools/padel/athlete/cloth.py <anim.json> $p & done; wait       # about 20 min, one core each
for p in S1 S2 R1 R2; do $P tools/padel/athlete/drape.py <anim.json> $p; done
python3 tools/padel/edit00N.py social out/ && python3 tools/padel/edit00N.py edu out/
$P tools/padel/qc_text002.py out/<film>.film.json; $P tools/padel/qc_view002.py out/<film>.film.json    # until every rule passes
cd template && node scripts/padel-bundle.mjs --v2
node scripts/padel-render.mjs out/<film>.film.json frames/ --serve /tmp/padel/bundle2 --tier PRODUCTION [--frames a-b] [--scale 0.36]
python3 tools/padel/mix.py out/<film>.audio.json <audio dir> film.wav && python3 tools/padel/finish.py out/<film>.film.json frames/ film.wav film.mp4
```
- Tiers: `DEVELOPMENT` for looking, `PRODUCTION` for slow and static shots, `ULTRA` (five sub-frames, open shutter) for every shot with fast movement.
- Another kit: colours in `v2/wear.ts`; another client: `Brand` colours and `template/public/padel/brand/client-logo.png`. Logo, players, clothes, voice and renders are not in this public repository.
- Give `--frames` ranges to three processes on four cores. Paths must be absolute: the renderer runs inside `template/`.

### Rules learned
- A racket that disappears behind the body reads as a change of hand. Prepare compactly, take the free hand off early, and place the camera on the side of the racket.
- Never repair a bad frame with the camera: `qc002.py` measures every frame of the play, also those no camera shows.
- The tape of the net hides a stroke from a low camera in front of it: the preview looked right and nobody saw it. `qc_view002.py` does.
- A title is checked against the players, not against the picture: move the camera, not the margin.

## Studio V1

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
