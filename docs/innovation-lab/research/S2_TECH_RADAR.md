# E2A Innovation Lab S2 — Project 9 "New technologies": TECH RADAR (agent research9, branch `lab/research9`, 21 Dec 2026)

Radar image: `docs/innovation-lab/research/S2_TECH_RADAR.png` (also in the private showroom `SHOWROOM/S2/I_research/`).
Code: `tools/lab/research9/`, tests `tools/tests/test_lab_research9.py`. Nothing was installed into the repo or into
`template/package.json`: every external package went into throwaway dirs under `/tmp/lab/research9/` (npm/PyPI registries only,
licence read from the package metadata BEFORE use). No engine file, play, default, master or published file was changed.
Measured on this container: 4 shared CPUs, no GPU, 15 GB RAM (other lab agents running at the same time).

## Resumen para el propietario (ES)
- **Lo mejor de la sesión no necesita ninguna librería nueva:** el tiro del motor no cae con la gravedad real. Con el ápice
  fijo (4,75 m) la aceleración vertical implícita es **-13,3 m/s² de mediana** en los 197 tiros del catálogo (-12,6 a -17,6;
  bandejas -32,5). Un arco con gravedad real y **la misma duración** da ápice 4,27 m y ángulo de entrada 36° (realista), sin
  retocar ninguna jugada. Propuesta: bandera opt-in solo para tiros (las bandejas de 0,4 s quedarían demasiado planas). ADOPT, decide el propietario.
- **Rapier (física, Apache-2.0) sirve para precalcular rebotes**, no para el vuelo: determinista (hash idéntico en dos pasadas),
  restitución exacta (error 0,7 %), 7 ms por tiro. Muestra que el modelo actual de fallo (siempre cae a 2,27 m del aro) no
  distingue un triple de un tiro cercano: con física, la mediana es 1,2 m (cerca del aro), 2,3 m (tiro libre) y 3,3 m (triples). TRIAL.
- **cannon-es: RECHAZADO** (el balón gana un 35-49 % de altura en cada bote). **CCDIK de three.js: RECHAZADO** (sin control
  del polo, ~50 % de rodillas hacia el lado malo; nuestro `ik2` es exacto y igual de rápido).
- **Paquetes Remotion** que no usamos (noise, shapes, transitions, motion-blur, layout-utils): funcionan aquí (clip 2D de
  132 frames en 8,4 s). Útiles pero pequeños: ya tenemos 9+ transiciones propias y medidores de texto. El desenfoque de
  movimiento de cámara en 3D multiplica el coste de render: RECHAZADO con este hardware.
- **Tracking (ByteTrack, Apache-2.0)**: el mejor de 4 en condiciones difíciles (IDF1 0,74 frente a 0,50 de SORT), pero aún
  ~11 cambios de identidad por clip: solo tiene sentido con cámara fija elevada (ya lo dijo la investigación de pose S1). TRIAL en espera.
- **Blender bpy headless**: confirmado (escena de bloqueo desde una jugada en 2 s; Cycles CPU 3,5-15 s por frame a 540x960;
  EEVEE/Workbench abortan sin GPU). Herramienta offline, no renderizador final aquí.
- **Unreal (PC Windows del propietario, UE 5.8)**: plan experimental y reversible abajo (Motion Matching/PoseSearch para las
  uniones de ME02, Motion Warping, Control Rig + Physics Control; Mover y Chaos en espera), respetando NoAI de MetaLab y los límites de 16 GB RAM / 8 GB VRAM.

## Radar table
Verdicts: **ADOPT** use now (behind an opt-in, owner decides) · **TRIAL** worth a pilot · **HOLD** not now (reason given) ·
**REJECT** measured worse than what we have, or a licence/rule blocker. "Test" = functional test run in this container.
Licence = from package metadata / vendor page; cost as of 21 Dec 2026 (web sources at the end; prices not contract-verified).

| # | Technology | Problem it would solve | We already have | Licence | Cost | Compatibility / requirements | Test | Verdict |
|---|---|---|---|---|---|---|---|---|
| 1 | @remotion/layout-utils `fitText` | titles that always fit the safe width | canvas `measureText` helpers (`t3d/screen3d.tsx`, `lab/factory/entry.tsx`) | MIT | 0 | Remotion 4.0.539, same version pin; font MUST be loaded before measuring | yes | TRIAL |
| 2 | @remotion/noise | deterministic organic drift (2D boards, MG) | `pro/fx.tsx` film grain only; Smart Camera for 3D | MIT (+ simplex-noise MIT) | 0 | pure function, frame-deterministic | yes | TRIAL |
| 3 | @remotion/shapes | pies (shot clock), stars, triangles as SVG | mg/mg2 components (29 + 26) | MIT | 0 | needs @remotion/paths (already installed) | yes | TRIAL |
| 4 | @remotion/transitions | `TransitionSeries` timing + 20 presentations | 9+ own transitions (mg `CourtLineWipe`, `MatchCut`…, mg2 `StreakWipe`, `ChevronWipe`…) | Remotion License (npm says UNLICENSED = same terms as core) | 0 extra (core licence) | wipe / clockWipe / iris / slide rendered OK; shader ones (crossZoom…) not tried | yes | HOLD |
| 5 | @remotion/motion-blur `Trail` (2D) | pass / cut blur on 2D boards | none | MIT | 0 | N layers of the same child; 2D cost small | yes | TRIAL |
| 6 | @remotion/motion-blur `CameraMotionBlur` on 3D | cinematic blur on Tactical3D | none | MIT | 0 | re-renders the scene N times per frame: 6 samples = 2.8x wall time on a trivial scene, ~6x on Tactical3D (~1 s/frame today) | yes | REJECT (hardware) |
| 7 | three.js particles / three-nebula | confetti, sparks, crowd dust | advfx3d / look2 effects | MIT | 0 | GPU-light; adds visual noise | no | HOLD (rule 5: one visual idea at a time) |
| 8 | Theatre.js / Lottie (@remotion/lottie) | timeline keyframing / designer-made animations | code-first MG library | Theatre core Apache-2.0, studio AGPL; Lottie MIT | 0 | breaks the code-first, validator-first pipeline | no | HOLD |
| 9 | Gravity-true shot arc (own, analytic) | shots fall 1.3-1.8x faster than gravity | engine fixed-apex quadratic (`play.ts`) | own | 0 | opt-in flag, same keyframes and T; shots only | yes | ADOPT (owner decision) |
| 10 | Rapier (`@dimforge/rapier3d-compat` 0.21.0) | rim / board / floor rebounds that depend on the shot | analytic `missPos` (fixed kick, lands 2.27 m) | Apache-2.0 | 0 | WASM in Node, no GPU; offline BAKE to a JSON path, never live in Remotion | yes | TRIAL |
| 11 | cannon-es 0.20.0 | same as 10 | — | MIT | 0 | pure JS | yes | REJECT (+35-49 % bounce energy) |
| 12 | three.js `CCDIKSolver` | limb IK | `rig.ts ik2` analytic two-bone IK with pole | MIT (in three, installed) | 0 | iterative, no pole vector | yes | REJECT |
| 13 | Motion matching on own DB | natural run/stop/cut | V3.3 procedural gait (S1 research B) | own | 0 | needs >= 10 min of E2A locomotion takes | yes (S1) | HOLD |
| 14 | Cascadeur (AutoPhysics / AutoPosing) | clean mocap, physically plausible keys | Blender retarget + foot-lock tools | proprietary | Indie tier ~EUR 12/mo (revenue cap), Pro higher (prices conflict between sources) | Windows/mac desktop app: owner PC | no | HOLD |
| 15 | Move One (single-phone mocap) | get the 10 min locomotion DB for 13/26 | MediaPipe probe (S1 research A) | proprietary SaaS | credits: 1 credit = 1 person x 1 s; Standard $48/mo = 180 credits -> 10 min ~ 600 credits | phone app; PAID generation = owner approval | no | HOLD |
| 16 | ByteTrack (Roboflow `trackers` 2.7.1) | keep player identities in footage | none | Apache-2.0 (deps supervision MIT, opencv Apache-2.0) | 0 | CPU, 0.4 ms/frame for 10 players (detector not included) | yes | TRIAL (needs fixed camera) |
| 17 | SORT / OC-SORT (same package) | same | — | Apache-2.0 | 0 | CPU | yes | REJECT (worse than 16 here) |
| 18 | MediaPipe Pose | 2D pose reference from own footage | S1 research A | Apache-2.0 | 0 | CPU 31-33 ms/frame | yes (S1) | TRIAL (single player only) |
| 19 | Ultralytics YOLO (detect / pose) | player + ball detection | — | AGPL-3.0 (commercial use needs an Enterprise licence) | licence fee | GPU preferred | no | REJECT (licence) |
| 20 | RF-DETR / RT-DETR detectors | permissive detector for 16 | — | Apache-2.0 | 0 | weights download hosts not verified here; CPU slow | no | HOLD |
| 21 | Generative video (text/image-to-video) for tactics | "film-like" plays | validated engine plays | per vendor | credits | not deterministic, cannot pass the play validator (rule 7); AI-label risk | no | REJECT for tactics |
| 22 | Commercial sport analytics (tracking/stat platforms) | real game data | own play files | proprietary | subscription | data rights, no footage in the public repo | no | HOLD |
| 23 | Blender `bpy` 5.3.0 headless | offline layout, retarget, cloth bake | `tools/blender/*` (already used) | GPL-3.0 (tool use, outputs are ours) | 0 | 1 GB venv; Cycles CPU only (no EGL) | yes | TRIAL (keep as offline tool) |
| 24 | Blender as final renderer in this container | replace Remotion 3D render | Remotion + three.js | GPL-3.0 | 0 | Cycles 3.5-15 s/frame at 540x960 on blocking proxies vs Remotion ~1 s/frame at 1080x1920 with full athletes | yes | REJECT (here) |
| 25 | UE Control Rig + Physics Control | foot lock, contacts, secondary motion in Sequencer | ME02 compositor + per-player foot-lock | UE EULA | 0 under USD 1 M revenue | already ENABLED on the owner PC (UE 5.8) | no | TRIAL |
| 26 | UE Motion Matching (PoseSearch) | smooth ME02 joins (BACKLOG ME02-03) | hard cuts on half frames | UE EULA | 0 | ships with 5.8, NOT enabled: enabling = owner permission | no | TRIAL |
| 27 | UE Motion Warping | land an approved action on the exact court spot | `place_action.py` offsets | UE EULA | 0 | ships with 5.8, NOT enabled | no | TRIAL |
| 28 | UE Mover | next-gen character movement | Sequencer-driven actors (no gameplay movement needed) | UE EULA | 0 | Experimental in 5.7 (Epic blog) | no | HOLD |
| 29 | UE Chaos rigid body for the ball | ball physics inside Unreal | ballistic flight + approved ball tracks | UE EULA | 0 | sim is not our source of truth; bake from 10 instead | no | HOLD |
| 30 | MetaHuman Animator | facial performance | no faces in E2A tactical content | UE EULA (MetaHuman under UE licence) | 0 | webcam/phone capture; image rights of real people | no | HOLD |

## Functional tests (what ran, with numbers)

### T1. Ball physics: Rapier vs cannon-es vs our analytic ball  -> `ball_physics_bench.mjs`, `ball_physics_calib.mjs`, `analytic_ball_audit.py`, `shot_arc.py`
Set-up: FIBA geometry in engine coordinates (ring Ø 450 mm + 18 mm rod as 36 capsules, board 1.80 x 1.05 m with the front
face at y = 1.2, floor), ball r 0.121 m / 0.62 kg, quadratic air drag (Cd 0.47), 2.5 rev/s backspin, 240 Hz, CCD on.
702 shots = 6 spots (rim-close, free throw, elbow, wing 3, top 3, corner 3) x 13 depth errors (±0.24 m) x 9 lateral errors
(±0.16 m), launch velocity solved WITH drag so both engines start from the identical state.

| metric | Rapier 0.21 | cannon-es 0.20 | engine (analytic) |
|---|---|---|---|
| floor drop 1.8 m, e = 0.82, apex error | **-0.7 %** | **+34.8 %** | n/a (fixed e = 0.62 in `missPos`) |
| floor drop, e = 0.62, apex error | -0.7 % | +48.9 % | |
| determinism (2 runs, sha256 of all samples) | **identical** | not tested | deterministic |
| ms per shot (4 s of sim) | 7.4 | 2.1 | ~0 |
| made / miss agreement Rapier vs cannon | 79.8 % of 702 | | |
| miss first floor contact, median (p10-p90), m from hoop | close 1.20 (0.77-1.58), FT 2.32 (1.22-3.44), elbow 2.57, wing-3 3.34 (1.89-4.72), top-3 3.26, corner-3 2.93 | biased short by the extra energy loss/gain mix | **always 2.27** |
| board involvement in misses (Rapier) | 6 % close, ~40 % from mid/3 | | none modelled |

Analytic audit of real engine dumps (120 Hz): ballistic passes (opt-in) a = -9.81 exactly; legacy passes use a sine bump
(a -15.6 to -28.3 m/s², not gravity); rebound fallback (`reb`) = -9.81 exactly; **shots -13.45 / -13.97 / -18.19 m/s²**,
**layup -30.6 m/s²**. Catalogue scan (`shot_arc.py`, 197 shots / 171 layups): engine a p10-p50-p90 = -17.6 / -13.3 / -12.6
(shots; the error depends on T: the 5 shots with T = 1.3 s are at -8.8, slightly under g), -32.5 / -32.5 / -25.7 (layups). Gravity-true arc with the same T: shots apex 3.95 / 4.27 / 4.34 m, entry 33 / 36 / 45°
(1 of 197 below 30°) -> realistic; layups apex 3.11 m, entry 16° (158 of 171 below 30°) -> too flat: layups would need a longer
T (retiming = new play ids), so the proposal is **shots only**. Made-shot net drop (`play.ts` after-shot branch) uses
`|sin(3.2 t)|·e^(-2.2 t)`: constant 0.98 s bounce period with apex ratio 0.11 per bounce (implied e ≈ 0.34) while a real
0.8 m bounce lasts 0.74 s and the next one is shorter; visible only in long post-basket holds.

Verdicts: **ADOPT** the gravity-true shot arc as an opt-in flag (owner decision; no library); **TRIAL** Rapier as an
OFFLINE bake for misses (write the sampled path into a new play id as a `ballPath`-style keyed track, validated like any
other ball event; never simulate inside the Remotion render); **REJECT** cannon-es.

### T2. Remotion packages we do not use yet  -> `remotion_pkgs/R9Pkgs.tsx`, `run_remotion_pkgs.sh`
Packages installed in `/tmp/lab/research9/js` at the pinned 4.0.539; remotion / react / three linked to the template's copies
(one instance). Bundled from that dir with the template's CLI, rendered under the render lock.
- 2D test clip (noise drift -> wipe -> shapes -> clockWipe -> Trail -> iris -> fitText -> slide), 132 frames 1080x1920:
  **8.4 s** wall (incl. browser start), all transitions render headless; stills checked by eye.
- fitText: 70 px for "HORNS: THE SHORT ROLL" in 900 px; gotcha: Anton was not loaded in the probe, so it measured the
  fallback font: load the font first (`@remotion/fonts` / `delayRender`).
- CameraMotionBlur on a tiny @remotion/three scene (20 frames 540x960): 3.0 s at 1 sample vs **8.5 s at 6 samples**; on
  Tactical3D the cost would scale with the scene (~6x of ~1 s/frame) -> REJECT on this hardware. Trail on 2D: cheap, TRIAL.

### T3. IK: three.js CCDIKSolver vs our `ik2`  -> `ik_bench.mts`
2000 random reachable leg targets + a 4 s stride path (thigh 0.45 m, shin 0.43 m):

| solver | end error p50 / p99 (mm) | knee on the pole side | µs / solve |
|---|---|---|---|
| E2A `ik2` (analytic, rig.ts) | 0 / 0 | **100 %** | 6.0 |
| CCD 5 iterations | 3.0 / 85 | 53 % | 7.6 |
| CCD 20 iterations | 0.006 / 11 | 53 % | 12.1 |
| CCD 20 it + knee limit (our quick set-up) | 57 / 548 | 51 % | 12.4 |

CCD has no pole vector: the knee swivels freely around the hip-foot axis. **REJECT**; keep `ik2`.

### T4. Multi-object tracking on synthetic detections from our own plays  -> `tracking_bench.py`
Ground truth = engine dumps of horns-rp-a-help, horns-rp-b-stay, spain-d-drop (10 players, 30 Hz); fixed camera 6.5 m high
behind the endline projecting 1920x1080 boxes; synthetic detector: box jitter 1 / 3 / 6 % of height, misses 0 / 5 / 15 %,
occlusion drops (nearer player covering >= 60 %) 0 / 70 / 90 %, false positives 0 / 0.3 / 1 per frame. 3 seeds, py-motmetrics.

| scenario | greedy IoU | SORT | **ByteTrack** | OC-SORT (defaults) |
|---|---|---|---|---|
| clean IDF1 / IDsw | 1.00 / 0 | 1.00 / 0 | 0.98 / 0 | 0.93 / 0.7 |
| realistic IDF1 / IDsw | 0.85 / 9.6 | 0.93 / 1.8 | **0.93 / 0.4** | 0.82 / 2.2 |
| hard IDF1 / IDsw | 0.44 / 232 | 0.50 / 44 | **0.74 / 11.4** | 0.54 / 21.8 |
| ms / frame (tracker only) | 0.07 | 0.4 | 0.4 | 0.6-0.9 |

Same-team players look alike and screens cause the switches: coaching-grade tracking needs a fixed elevated camera + a
permissive detector (#20) + team/number re-identification. OC-SORT was not tuned (defaults). **TRIAL** ByteTrack, parked until such footage exists.

### T5. Blender bpy 5.3.0 headless  -> `bpy_render_probe.py` (+ existing `tools/blender/iq_scene_from_play.py`)
Existing tool built the horns-rp-a-help blocking scene (10 proxies, 313 frames, 8 cameras) in **2.0 s**. Cycles CPU, 2 threads,
540x960: 16 samples **3.5 s**, 16 + OpenImageDenoise **4.2 s** (clean), 64 + OIDN **15.3 s**. Workbench / EEVEE: the process
**aborts** (no libEGL / Vulkan) -> the probe saves Cycles results first. Verdict: TRIAL as offline tool (as today), REJECT as final renderer here.

## Unreal Engine analysis (owner's Windows PC; nothing run here)
Facts from the read-only `e2a-unreal-studio` repo (PROJECT_STATUS 2026-12-15, `E2A_Unreal_Studio/CLAUDE.md`): UE **5.8**,
i7-13700H, **RTX 4070 Laptop 8 GB VRAM, 16 GB RAM**; ME02 (Sequencer composition of 71 approved actions) is the quality
reference; ME03 rejected; ME04 not started; Control Rig, IK Rig, Full Body IK, Physics Control, Chaos Cloth, MRQ, Python
ENABLED; PoseSearch (motion matching), Motion Warping, MetaHuman Creator ship with 5.8 but are NOT enabled. BACKLOG ME02-03
already lists motion matching / PoseSearch / Motion Warping as the hypothesis for smoother joins.

Hard constraints for any experiment: work only in new places (`Productions/EXP04_<NAME>/`, `Scripts/EXP04/`,
`/Game/E2A/Sequences/EXP04/`, own level, `_G0n` / `_v00n` names), never touch `/Game/Main`, `/Game/Basketball`, the 71
approved actions, `approvals.json`, `frozen/`, V001/ME01-03 sequences; enabling a plugin, installing, spending or long renders
= ask E2A first; external asset backup before any asset batch. **MetaLab NoAI**: use the clips inside Unreal only; an agent may
reference assets by name and read `reports/share/` but must never open, read, export or paste animation curves, sample files
(`samples*.json`) or motion data into any AI service. Memory: one MetaHuman per session, editor restart rules from
`e2a_opcosts.json` (commit margin 3 GB); previews 540x960 low samples.

| UE system | Use for E2A Unreal Studio | Risk / cost | Proposed reversible experiment | Verdict |
|---|---|---|---|---|
| **Motion Matching (PoseSearch + Chooser)** | transition layer between approved MetaLab actions at ME02 joins (ME02-03) | plugin enable (permission); PoseSearch database built from MetaLab clips INSIDE Unreal is allowed, the agent must not read its sample data (NoAI); RAM grows with DB size | EXP04-MM: copy one ME02 join (e.g. run -> plant before the roll) into a new level; DB = the 16 locomotion actions only; compare foot-skate / join pop with the ME02 compositor QC | TRIAL |
| **Motion Warping** | land an approved action exactly at the play's spot / timing instead of re-keyed offsets | plugin enable; warping too far breaks foot lock | EXP04-MW: one catch + one screen action warped by <= 0.5 m / 10 %; reject if foot-lock rule fails | TRIAL |
| **Control Rig + Physics Control (enabled)** | foot lock, hand-ball contact, light secondary motion (shirt, arms) on top of approved actions | heavy Control Rig tracks override animation tracks (known quirk) | EXP04-CR: additive layer on a duplicate `_v00n` sequence only | TRIAL |
| **Mover** | gameplay character movement | Experimental in 5.7 (Epic tech blog 3 Dec 2025); E2A drives actors from Sequencer, not gameplay | none now | HOLD |
| **Chaos physics (ball)** | rim / board rebounds | per-run variation and tuning time; the ball must stay validated | instead import the Rapier bake (#10) as keys; no live sim | HOLD |
| **MetaHuman Animator** | faces | no faces in tactical reels; likeness / image rights; MHA bake is the heaviest memory step | none | HOLD |
| **Movie Render Queue** (enabled) | final frames | 8 GB VRAM: temporal samples + Lumen HW RT costly; tick-resolution gotcha already documented | keep current MRQ rules | (existing) |

## How to reproduce
```bash
S=/tmp/lab/research9
bash tools/lab/research9/run_remotion_pkgs.sh $S                      # installs pinned packages in $S/js (if missing) + T2 renders
node tools/lab/research9/ball_physics_bench.mjs --modules $S/js/node_modules --out $S/phys     # T1 (16 s), --quick for 36 shots
node tools/lab/research9/ball_physics_calib.mjs --modules $S/js/node_modules
cd template && node --experimental-strip-types scripts/dump-play-frames.mts tactical/plays/e2al12-c6-shot.json $S/c6.json 120 && cd ..
python3 -I tools/lab/research9/analytic_ball_audit.py $S/c6.json
python3 -I tools/lab/research9/shot_arc.py --json $S/shot_arc.json
node --experimental-strip-types tools/lab/research9/ik_bench.mts                                   # T3
python3 -m venv $S/venv && $S/venv/bin/pip install numpy matplotlib scipy supervision motmetrics trackers==2.7.1
$S/venv/bin/python -I tools/lab/research9/tracking_bench.py --dumps <dump30.json ...> --out $S/tracking.json   # T4
python3 -m venv $S/venvbpy && $S/venvbpy/bin/pip install bpy==5.3.0                                # T5 (~1 GB)
$S/venvbpy/bin/python -I tools/blender/iq_scene_from_play.py --frames <dump30.json> --out $S/h.blend
$S/venvbpy/bin/python -I tools/lab/research9/bpy_render_probe.py --blend $S/h.blend --out $S/bpy   # exits 134 at EEVEE (expected)
$S/venv/bin/python -I tools/lab/research9/make_visuals.py --scratch $S --out <dir>                 # radar + figures
python3 -m pytest -q tools/tests/test_lab_research9.py
```

## Sources (consulted 21 Dec 2026)
- Remotion licence and pricing: https://www.remotion.dev/docs/license/pricing , https://github.com/remotion-dev/remotion/blob/main/LICENSE.md
  (free up to 3 people; Creators USD 25 per seat/month; Automators USD 0.01/render, USD 100 minimum). Package licences: npm metadata.
- Unreal licensing: https://www.unrealengine.com/en-US/license , https://www.unrealengine.com/blog/we-are-updating-unreal-engine-twinmotion-and-realitycapture-pricing-in-late-april
  (free under USD 1 M annual revenue; non-game seat USD 1,850/year above it; 5 % royalty only for runtime products).
- Mover Experimental in 5.7: https://www.unrealengine.com/tech-blog/explore-the-updates-to-the-game-animation-sample-project-in-ue-5-7
- Motion Matching docs: https://dev.epicgames.com/documentation/unreal-engine/motion-matching-in-unreal-engine
- MetaHuman under the UE licence / 5.7: https://www.metahuman.com/releases/metahuman-5-7-is-now-available , https://www.creativebloq.com/3d/metahuman-just-broke-free-from-unreal-engine-5-why-everyone-can-now-create-lifelike-characters
- Move One pricing: https://docs.move.ai/knowledge/move-one-pricing
- Cascadeur plans: https://cascadeur.com/plans (prices conflict between aggregators; not verified)
- **Not live-verified** (host blocked by the proxy): rapier.rs determinism guide (determinism was measured here instead);
  Ultralytics AGPL and RF-DETR licences are from S1 notes / package metadata.
