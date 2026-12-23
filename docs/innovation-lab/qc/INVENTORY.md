# E2A QC tools: inventory (Innovation Lab, Project 11 "Automatic QC V2", 2026-12-20)

Status words: **IN qc2** = `tools/lab/qc/qc2.py` runs it (or a faithful port of it) automatically; **PORTED** = logic copied
into qc2 Python from another branch; **MANUAL** = still run by hand (needs inputs qc2 does not get, or play/episode-specific);
**SUPERSEDED** = older version kept for history. Paths are on branch `lab/qc` unless a branch is named.

## 1. Play / ball / tactics (data side, no render)
| Tool | What it checks | Input | Status |
|---|---|---|---|
| `tools/e2a_ball_control.py` | single ball state, continuity (≤ 26 m/s, z ≥ 0.10), travel, dribble contact every 0.75 s, pass orientation / lower body, pass flight from hands, stationary hand-off | play + 60 Hz dump | **IN qc2** (FAIL → ERROR; PASS_ORIENTATION / PASS_LOWER_BODY → HEURISTIC) |
| `tools/lab/e2a_ball_rules_ext.py` | pass to team-mate, pass lane clear, catch arrival/control, holder distance, dribble pocket, body overlap, shot orientation | play + dump | **IN qc2** (SHOT_ORIENTATION → HEURISTIC) |
| `tools/lab/ball_fixtures.py` + `run_ball_suite.py` | 12 planted-violation fixtures for the two validators above | – | reused by the qc2 regression battery (R12–R16, C05) |
| `tools/lab/play_catalog.py` | catalogue of 23 canonical plays (10 concepts) + suite result | plays | used by the animation inspector |
| `tools/iq_play_validate.py`, `tools/decision_validate.py`, `tools/switch_validate.py`, `tools/motion/possession_validate.py` | generic-ish tactical validators (IQ reels, N-way decisions, switch assignment, possession/finish) | play (+dump) | MANUAL (need per-episode contracts) |
| `tools/{box_elevator,bsts,btz,elevcurry,hidden_layup,shuffle,stkr,ti,tsz,z23,zb212}_validate.py` | per-play tactical QC written for one brief each | specific plays | MANUAL (play-specific by design) |
| `template/scripts/test-play.mts`, `test-branches.mts`, `test-ball.mts`, `test-motion.mts`, `test-tactical.mts`, `test-stagger.mts` | generic play validator, defensive-branch contract, 240 Hz ball ownership, sampler purity, per-play regressions | play JSON | MANUAL (node; qc2 next step: wrap `test-play` + `test-ball`) |
| `template/scripts/qc-catch.mts`, `qc-handoff.mts`, `qc-choreo.mts`, `qc-coverage.mts` | catch ball-body, hand-off fingers, authored footwork, dynamic coverage | play | MANUAL |

## 2. Solved bodies (V3.3 skeleton, same code path as the render)
| Tool | What it checks | Status |
|---|---|---|
| `template/scripts/motion-dump-v4.mts` + `tools/motion/motion_validate.py` | speed, pelvis pops, planted-foot slide, floor penetration, leg overreach, stiff knee, floaty run, cadence, facing vs travel, yaw rate, joint limits, body-body, ball teleport / in body, palm gap, gaze, bounds | **IN qc2** (all defects → HEURISTIC: its thresholds are declared provisional) |
| `template/scripts/lab-qc-motion-dump.mts` (NEW, this branch) | copy of motion-dump-v4 that also writes each foot's ground anchor `g` (scene33 `debug.feet[i].g`) | used by qc2 |
| `template/learn/tools/ball_state_audit33.mts` (branch `origin/claude/project-thread-e0967w`) | CARRY, FLOOR, FLOAT, SIDE, PALM, LOOSE, CATCH, SKATE, COLLIDE, SHOT apex | **PORTED**: SKATE (planted anchor > 4 cm/frame or > 8 cm/stance → ERROR, 2.5–4 cm → HEURISTIC roll), PALM (held ball > 10 cm from palm → ERROR), COLLIDE (pelvis < 0.40 m → BODY_INTERPENETRATION). CARRY/FLOOR/FLOAT/SHOT not ported (base validators cover travel/dribble/continuity partially) |
| `template/learn/tools/leg_audit33.mts` (e0967w) | FALL, CROSS, KNEEB/KNEEIN, TWIST, SINK, SPIN, SLIDE | **PORTED**: SLIDE (toe+ankle on the floor moving > 1.2 m/s → FOOT_SLIDE_GEOM, HEURISTIC). SPIN covered by qc2 BODY_YAW_RATE. FALL/CROSS/KNEE/TWIST/SINK: MANUAL |
| `template/learn/tools/motion_audit33.mts` (e0967w) | FACE, DRIFT, JUMP, OVERSHOOT, PALM, SPIN | **PORTED**: DRIFT (pelvis > 0.45 m off track → ERROR), JUMP (pelvis > 0.30 m per 30 fps frame → ERROR). FACE/OVERSHOOT: MANUAL |
| `template/scripts/qc-realism-v33.mts` (+ v3, v31, v32, realism) | ball-body intersections, realism gates of each realism generation | MANUAL (v33 current; v3–v32 SUPERSEDED) |
| `template/scripts/qc-contact.mts`, `qc-players3d.mts`, `qc-anat33.mts`, `qc-arms-v33.mts`, `qc-body-twist33.mts`, `qc-movement-intel33.mts`, `qc-determinism-v33.mts`, `qc-rules4.mts`, `qc-nbaeu.mts` | contact/slide on rig poses, mesh FK, anatomical volumes, arm metrics, body twist, movement state log, determinism, reel-specific rule QC | MANUAL |
| `tools/motion/diag_episode.py`, `tools/motion/rebound_audit.py` | animation diagnostic props, rebound audit | MANUAL |
| `template/scripts/qc_cloth_v32.py`, `qc-cloth-l2-v33.mts` | apparel mesh QC | MANUAL (cloth L2 rejected) |

## 3. Episode / camera / screen (props, no render)
| Tool | What it checks | Status |
|---|---|---|
| `template/scripts/qc-tactical3d.mts` | duration, anchors, play clock, camera smoothness and safety (incl. basket / glass check = camera through backboard), players in frame | MANUAL (needs Tactical3D episode; qc2 only has the video-side FLAT_OCCLUDER heuristic) |
| `template/scripts/qc-bounds.mts`, `frame-fit.mts`, `qc-overlays.mts`, `qc-camera.mts`, `qc-tactical.mts`, `qc-moments.mts` | screen element bounds, players leaving frame, overlay budget, camera moves, tactical edit, contact-sheet moments | MANUAL |
| `template/scripts/qc-text-density.py` | text regions per level over time | MANUAL; qc2 SAFE_AREA is a best-effort generic cousin for any props with `y` + text |

## 4. Rendered video
| Tool | What it checks | Status |
|---|---|---|
| `template/scripts/qc-render-tech.py` | format (hard-codes 1080x1920, 30 fps, 32–40.5 s), blackdetect, freezedetect, audio silences, bounce SFX in episode, magenta textures | **IN qc2** (format FAIL → HEURISTIC because of the fixed duration window; black/audio/missing_tex FAIL → ERROR) |
| `template/scripts/qc-video.py` | format, loudness, transients (1–3 frame pops), cut detection vs plan, flat band | MANUAL (needs the Tactical3D episode JSON) |
| `template/scripts/qc-floor-flicker.py` | floor-graphics flicker, blinks, dips, tiled frames | MANUAL (needs a spans file); qc2 next step: generate spans from props |
| `template/scripts/qc-pro.mjs` | Pro (2D) render checks | MANUAL / legacy |
| **qc2 video checks (NEW)** | BLACK_FRAMES, FROZEN_FRAMES, REPEAT / DOUBLE_LOOP (frame-signature autocorrelation), DURATION, DARK_FLOOR, BRIGHT_DISC, FLAT_OCCLUDER | **IN qc2** |

## 5. Audio
| Tool | What it checks | Status |
|---|---|---|
| `tools/audio/e2a_audio_gate.py` | G1–G13 sound-design gate (voice untouched, masking, sync, loudness, density, banned sounds, vocal close) | MANUAL (needs the events file; qc2 adds a HUMAN reminder) |
| `tools/e2a_narration_validator.py`, `tools/e2a_script_integrity.py` | narration continuity, script vs real STT | MANUAL (real STT is paid: never automatic) |
| `template/scripts/audio-gap-audit.py`, `voice-energy-qc.py` | silences / dips, voice energy | MANUAL |
| **qc2 audio checks (NEW)** | LOUDNESS / TRUE_PEAK (ebur128, owner rule 10), AUDIO_END_CUT, VOICE_TAIL (≥ 0.15 s), VOICE_SILENCE (> 2.9 s), VOICE_HARD_CUT | **IN qc2** |

## 6. Learn line (branch `origin/claude/project-thread-yavgx0`, `template/learn/tools/`)
| Tool | What it checks | Status |
|---|---|---|
| `learn_qa_v3.py` (+ `learn_qa.py`, batch, classify, tests) | props-level detectors: B-TRAVEL, B-DOUBLE-DRIBBLE, B-POSS-JUMP, B-RECEIVE, B-FLOAT, B-SHOT-RUN, A-MOVING-SCREEN, T-DRIVE-HELP, A-FOOT-SLIDE (2D creep), E-REPEAT-PLAY, S-SPLICE, S-SILENCE, S-SUB-DESYNC, S-OFFSCREEN, S-CONTRAST, S-END-MISSING/CUT | **PORTED**: A-FOOT-SLIDE creep proxy (FOOT_SKATE_PROXY, same numbers), S-SILENCE (VOICE_SILENCE 2.9 s), S-END-CUT (AUDIO_END_CUT / VOICE_TAIL). Rest MANUAL (Learn props format) |

## 7. What qc2 adds that did not exist
Root kinematics against cited human limits (POS_JUMP, SPEED, ACCEL with brake/speed-up/turn split, JERK, BODY_YAW_RATE,
FACING_TRAVEL), interpenetration **duration** (centres and trunk capsules), the double-loop detector, render-artefact
heuristics, voice-stem checks, one report with ERROR / HEURISTIC / HUMAN, and a regression battery (28 owner-history cases
+ 5 clean controls, `tools/tests/test_lab_qc2.py`).

## 8. Session 2 additions (team H qa3, 2026-12-21)
| Tool | What it checks | Status |
|---|---|---|
| `tools/lab/qc/bb_checks.py` | MOVING_SCREEN (screener speed when the screen is used, FIBA 33.7; ERROR only if the screen is declared), SCREEN_TOO_CLOSE, OUT_OF_BOUNDS_HOLDER (ERROR) / PLAYER_OUT_OF_BOUNDS, STACKED_SPOTS, FORMATION_OFF / FORMATION_SIDE (role words vs spots; left = +x measured on 859 roles), DEFENDER_STATIC (zone / stay-home exempt), THREE_SECONDS (ERROR only > 5 s deep, holder allowance), BACKCOURT (full court), NARRATION_EVENT_MISSING / DEST_MISMATCH / PLAYER_MISMATCH (words vs ball events through the plates-meta edit map; hypothetical sentences skipped) | **IN qc2** with `--bb` |
| `tools/lab/qc/visual_qa.py` | track-free LOCAL_BLINK (period-locked = ERROR: catches THE LAST MAN V002 hook + s2 without a ring track, 0 in V003), LOCAL_DROPOUT, GLITCH_FRAME, UNPLANNED_CUT, SOFT_SPAN (sharpness), burned-in text from MASTER - CLEAN: SUB_TOO_SHORT / TOO_SMALL / CUT / SAFE_AREA / CONTRAST, SRT cue checks | **IN qc2** with `--visual-qa` |
| `tools/lab/qc/audio_hook.py` | one entry for audio: audio_qc2 analyze + loudness/end + voice stem + any `DETECTORS` dict team D adds (in audio_qc2 or via `E2A_AUDIO_DETECTORS`) | **IN qc2** with `--audio-hook` |
| `tools/lab/qc/video_score.py` | weighted score (25/20/15/15/10/10/5) from the checks above, OBJECTIVE / ESTIMATE / HUMAN-PENDING, covered weight reported | standalone |
| `tools/lab/qc/regressions/cases_qa3.py` + `tools/tests/test_lab_qa3.py` | 44 synthetic cases (positive + controls) + 4 real-master cases (`E2A_QA3_REAL=1`) + 4 unit tests | tests |

## 9. Session 2 wave 4 (team H qascore, 2026-12-21): video-kind profiles
| Tool | What it does | Status |
|---|---|---|
| `tools/lab/qc/video_profiles.py` | kinds `3d_reel_with_audio`, `silent_3d_prototype`, `silent_2d_prototype`, `real_footage`: N/A sub-scores (narration_mix on silent clips, animation_realism on real footage) and N/A checks (FLOOR_* on 2D boards / real footage, RT_AUDIO + AUDIO_* on silent clips, RT_FORMAT 32-40.5 s window on demos) each with its reason; `auto` (audio stream + wood-floor pixel share, heuristic, never real footage); per-minute normalisation (floor 30 s) | used by video_score / qc2 |
| `video_score.py --kind K` | N/A weight leaves the applicable weight (never counted as covered); qc-render-tech + qc-floor-flicker join the score; V3.3 skeleton solved when the kind has bodies (else realism covers only `ROOT_SHARE` = 50 % of its weight, declared split); per-minute score per sub-score and total; top 3 defects with time base (play / video); HUMAN review list; rhythm shot length not scored when no hard cut is detected. Without `--kind` the legacy run is unchanged | opt-in |
| `qc2.py --kind K` | non-applicable findings become class `N/A` (kept with reason, not ERROR); no LISTEN / STT items on silent kinds | opt-in |
| `tools/lab/qc/score_batch.py` + `manifests/s2_showroom.json` | scores a manifest of videos one at a time, 6-frame strip when none exists, `scores.json` + `SCORES.md` (Spanish) | standalone |
| `tools/tests/test_lab_qascore.py` | 19 tests (profiles, N/A, coverage, per-minute, qc2 reclassification, reel-without-audio = ERROR) | tests |
Known limits: plays are analysed whole even when a demo shows only a few seconds of them (play-time defects outside the clip
still count); the play mapping of format demos is partly `[ASSUME]` (see the manifest `plays_note`); brand palette score is
meaningless for white-label client demos; kind is declared by a person after looking at the strip (auto is a heuristic).

## 10. Session 2 wave 6 (team H qaspan, 2026-12-21): time spans, shown play window, engine isolation
| Tool | What it does | Status |
|---|---|---|
| `tools/lab/qc/spans.py` | spans file = `kind_spans` (per time span: a video_profiles kind or `card`), `designed` (intended black / blink spans, `checks` fnmatch list + mandatory `why`), `play_windows` (per play key: play p0..p1 shown at video v0..v1; rewinds allowed). `classify_video`: a video finding becomes N/A only for the part inside such spans (FLOOR_BAD_FRAMES split frame by frame with the gate's exact criterion via `floor_bad_frames`, because qc-floor-flicker keeps only 50 frames so its t1 is wrong on long runs; RT_BLACK by its blackdetect stretches; others by interval with 1.5-frame slack; partial overlap stays ERROR, flagged). `restrict_play`: play findings outside the shown stretch move to `outside_shown` (reported, not scored); untimed whole-play rows are kept. `derive --props P --format format2/formatreel/demo3d` reads the comps' own props (segs/plates/compare/cards, shot remaps) | opt-in |
| `video_score.py --spans-json` / `qc2.py --spans-json` / manifest field `spans` | wire the above; per-minute play normalisation uses the SHOWN play seconds; report section "Declared time spans"; `engine_isolation` block (every engine solve = one node/tsx process with one play) | opt-in, no spans = wave-4 output |
| `video_profiles.py` kind `narrated_2d_with_audio` | 2D / text video with a real voice take (audio applies, floor N/A, no skeleton, own length) | new kind |
| `score_batch.py --before` | before / after table (ERRORs gone by category: designed / other-kind span / not applicable / outside the shown play; ERRORs that remain) + per-video human-review list in SCORES.md; `manifests/s2_showroom_w6.json` (36 videos, 21 with spans) | standalone |
| `tools/tests/test_lab_qaspan.py` | 13 tests incl. gate-equivalence of the full bad-frame list and single-vs-batch identical findings with the V3.3 skeleton | tests |
Engine isolation (v33guard §4): proven, not changed. The QC tools never solve two plays in one node process (sampler dump and
`lab-qc-motion-dump.mts` are one subprocess per play), so the order-dependent caches cannot leak between plays of a batch;
the test scores play A alone and after another play: identical findings. Galleries / scans that call the engine in ONE process
are still exposed (not QC tools). Designed spans are declarations by a person/agent after looking at frames or props: they
must be confirmed by a human (listed in SCORES.md).
