# 01 — Motion principles (E2A MDS v1)

The LottieFiles motion-design skill (`.claude/skills/motion-design/`) distilled for **vertical sports video**, and tied to the
tokens every component reads from `template/src/mds/core/tokens.ts`. If a rule here and a token disagree, the token wins and
this page gets fixed.

## 1. The three pillars, in basketball terms
| Pillar | Question for every graphic | E2A answer |
|---|---|---|
| Emotional intent | What should the viewer feel? | Tactical: *I see it*. Weekly: *that's big*. Stories: *I feel it*. |
| Visual narrative | Setup → action → resolution? | A graphic appears **when the voice names the thing**, holds while it matters, leaves before the next idea. |
| Motion craft | Is it believable? | Decelerating entrances, accelerating exits, no linear spatial moves, nothing moves without a reason. |

Three layers (primary / secondary / ambient) exist, but on a phone **the play is the primary layer**. Graphics are secondary;
ambient motion (drifting light, slow parallax) is optional and never competes with the ball.

## 2. Brand motion identity = three constants
1. **Signature ease** `EASE.enter = bezier(0.16, 1, 0.3, 1)` — decisive start, long soft landing. Use it for ~80 % of entrances.
2. **Duration palette** — each profile picks **three** of `DUR` (frames @30 fps):
   `micro 4` (tick) · `quick 7` (chips, labels) · `std 11` (titles, cards) · `slow 18` (hero reveals, scene changes) · `dramatic 30` (stories/hook).
   Profiles scale them with `motion.dur_scale` (weekly 0.85, tactical 1.0, stories 1.3).
3. **Entrance pattern** — a short mask / translate reveal from the side the information belongs to, with `EASE.enter`.
   Same pattern all episode long; change of pattern = change of meaning.

## 3. Personality → tokens (one per video, from the profile)
| MDS personality | LottieFiles archetype | Enter ease | Durations | Overshoot | Profiles |
|---|---|---|---|---|---|
| `calm` | Premium | `EASE.calm` (0.4,0,0.2,1) | std / slow / dramatic | 0 % | stories, coaching-lab, learn |
| `standard` | Corporate | `EASE.enter` | quick / std / slow | 0 % (numbers: `settle`) | tactical, creative-studio, team-tours |
| `punch` | Energetic | `EASE.punch` (0.05,0.7,0.1,1) | micro / quick / std | `EASE.settle` ≤ 12 % on numbers only | weekly |
No "playful" bounce in E2A: elastic overshoot reads as cartoon, not elite sport.

## 4. Directional easing (never broken)
- **Entrance** → `EASE.enter` (or `calm`/`punch` by personality). **Exit** → `EASE.exit` (accelerates away).
- **On-screen move** (camera, layout reflow, a card sliding to a new slot) → `EASE.move`.
- **Linear** only for rotation, progress bars, timers, the ball's own physics. Never for a title sliding in.
- **Exit ≈ 70 % of the entrance**: `exitOf(enter)` in tokens.ts. Viewers care about what appears.

## 5. The 1/3 rules (choreography)
- **Distance:** nothing travels more than 1/3 of the screen (≈ 360 px at 1080 wide) without an intermediate beat or in
  less than `DUR.quick`. `mds_qc.py` flags `travel_px / anim_in_frames > 51 px/frame` (1080/3/7).
- **Elements:** with 3+ animated elements, at most 1/3 move at once; element 1 settles as element 3 starts.
  MDS hard cap: **max 3 elements moving at once**, max 2 tactical overlays (owner), **one visual idea at a time**.
- **Stagger budget:** ≤ 15 frames total (500 ms). Direction: top→bottom for lists, left→right for a timeline,
  centre-out for a hero number, reverse order for exits.
- **Lead with the hero:** the main information lands first; supporting labels follow 3–5 frames later (`DUR.micro`).

## 6. Disney's principles, sports-video version
| Principle | Use in E2A | Don't |
|---|---|---|
| Squash & stretch | Never on type or logo. Only a 2–4 frame impact squash on an abstract marker (skip for premium profiles). | Squash the logo or a player photo. |
| Anticipation | 3–6 frame counter-move before a big reveal (score flip, map fly-to). | On micro chips (< 150 ms). |
| Staging | Dim the non-hero 40–60 % (tactical `focus`), one primary action per beat. | Two hero elements fighting. |
| Pose to pose | Every graphic has authored keyframes; deterministic (frame-based, seeded rng). | Real-time / CSS animation. |
| Follow-through / overlap | Child label trails its card by 2–4 frames. | Long wobbling tails. |
| Slow in / slow out | Directional eases above. | Linear spatial motion. |
| Arcs | Ball trails, map flights and pass lanes travel on arcs (10–20 px perpendicular offset). | Straight diagonal swooshes. |
| Secondary action | Underline grows after the title (30–50 % amplitude, different ease). | Secondary louder than primary. |
| Timing | Durations from `DUR`, scaled by distance (100 px 1.0×, 400 px 1.6×, full screen 1.8–2×). | Ad-hoc frame counts. |
| Exaggeration | Only in the hook, once. | Every cut "punched". |
| Solid drawing | Consistent stroke weights, real perspective for floor graphics. | Flat labels pasted over a 3D court. |
| Appeal | Clean, readable at 360 px width. | Ornament for its own sake. |

## 7. Video-specific timing rules
- **Reading time:** on-screen text stays at least `0.3 s + words / 3` (min 0.7 s). Checked by `mds_qc.py layout.reading_time`.
- **Voice anchoring:** a graphic enters on the word that names it (STT word timing), never before the voice says it.
- **Silence:** nothing may create dead air > 2.9 s (owner). Freezes: 0.8–1.4 s with one short label.
- **Pattern interrupts** (whip, punch-in, flash): ≤ 1 per 10 s, only to mark a change of read.
- **Hook:** first motion cue in 0–0.4 s; frame 0 already readable (feed thumbnail).
- **Emotional passages:** slower (`calm` ease, longest duration of the profile, 1.2–1.6× wider gaps; `mds_density.py` does this).
- **Complex explanations:** fewer elements (profile `max_elements_complex`), never a transition mid-read.

## 8. Quality checklist before calling a motion "done"
1. Emotion and personality match the profile. 2. Primary property is the minimum needed (position + opacity is usually enough).
3. Durations are tokens. 4. Entrance decelerates, exit accelerates and is shorter. 5. Hero first, ≤ 3 things moving.
6. Distance ≤ 1/3 screen per move. 7. Nothing covers ball, players, rim, faces or the advantage. 8. Still frames at phone size read in 1 s.
