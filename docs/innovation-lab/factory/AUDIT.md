# Project 08 Automated Video Factory: audit of the existing pipeline (Innovation Lab, branch `lab/factory`, 2026-12-20)

Scope: the 16 production steps of a tactical / IQ reel, the tool that exists today for each, how much a person still has to do,
and the gap. Sources: `CLAUDE.md` §5, `docs/e2a-video-memory/09-production-automation.md`, the tools themselves (docstrings
read on this branch). "Manual effort" is qualitative: it was **not** measured on past productions (no timing logs exist);
the factory's own times are measured and reported separately (section "Measured" below).

Legend: **AUTO** = a tool does it from data with no instruction · **ASSISTED** = a tool exists but a person writes its input
or decides · **MANUAL** = no tool, written by hand or by an agent per production · factory column = what
`tools/lab/factory/run_production.py` now chains.

| # | Step | Existing tool(s) | Today | Manual effort (qualitative) | Gap | Factory (this project) |
|---|---|---|---|---|---|---|
| 1 | Research (concept, repeat check, sources) | YouTube library PLAYBOOK sheet (connector), `11-video-index.md`, `tools/lab/play_catalog.py` (catalogue of validated plays), knowledge hub content-intelligence | MANUAL | an agent searches the sheet + index per video; tactics sources often DNS-blocked ("not live-verified") | no machine-readable repeat check in the repo; sheet needs the connector | listed as a manual step; spec has `concept` + `content_type` |
| 2 | Script | `tools/pcd.py` (PCD sheet check), `tools/narrator.py params` (prompt), `tools/lab/audio/direct_script.py` (Audio V2 one-paragraph prompt), `tools/tactical_studio.py script` gate (structure HOOK/SETUP/CASE A/B/TAKEAWAY/CTA) | ASSISTED | the English text is written by hand / by an agent; PCD fields filled by hand | no word-budget check vs target duration outside Tactical Studio | `script` gate: word budget at 2.0-3.3 words/s vs `duration_s`, line length, `pcd.py check --stage script` when a PCD is named |
| 3 | Hook | PCD (≥ 2 candidate openings, one chosen), `02-editing-retention.md`, editing library cards | MANUAL | chosen by a person | no hook generator or scorer (correctly: editorial) | `hook` field (defaults to line 1), copied into caption draft |
| 4 | Storyboard | `tools/tactical_studio.py storyboard` gate (runs `test-play.mts`, ≥ 1 claim per play), episode generators `_gen-<id>.py` (shots anchored to phrases) | ASSISTED | per-episode Python generator written by hand (~100 generators in `template/tactical/episodes/`) | no declarative storyboard: each video re-writes a generator | candidate = 1 shot from `render.t0/t1`; full storyboard still a generator (manual) |
| 5 | Play (canonical file) | `template/tactical/specs/_gen-<id>.py`, `tools/lab/playbook/board_to_play.py` (board → play, Lab P09) | ASSISTED | spec written by hand, coordinates tuned | — | consumes existing play ids only (never writes a play) |
| 5b | Play validation | `tools/e2a_ball_control.py`, `tools/lab/e2a_ball_rules_ext.py`, `tools/lab/run_ball_suite.py`, `tools/lab/ball/ball_state.py` (V2 state machine, FIBA travel), `tools/lab/qc/qc2.py` (motion + V3.3 skeleton), `scripts/test-play.mts`, ~15 play-specific `tools/*_validate.py` | AUTO per tool | a person picks which validators apply and reads 4-6 reports | no single "validate this production" command; no rule for errors outside the rendered window; no explicit waiver record | `play_validation` gate: all of them per play, ERRORs outside `[t0,t1]` reported not blocking, explicit reasoned `waivers` (kept as WAIVED) |
| 6 | Animation | engine V3.3 / Motion V4 options (`gen_brand3d_props.PREMIUM`), `qc-realism-v33.mts` | AUTO (render options) | option sets copied between generators | option set duplicated per generator | reuses `PREMIUM` via `gen_brand3d_props.py`; VILab3D uses the play's own options |
| 7 | Cameras | `template/scripts/tactical_framing.py`, `v2_lib.mcam`, `tools/lab/camera/smart_camera.py` (solver + verifier, Lab P05), `qc-camera.mts`, `frame-fit.mts` | ASSISTED → AUTO (Lab) | hand-made keys per shot, checked on stills (D02: push-in lost the shooter) | smart camera not yet called by production generators | `camera` gate: smart solve, FAIL if any required subject leaves the 9:16 safe area |
| 8 | Graphics / overlays | `overlays3d.tsx`, coverage/telestration, Visual Intelligence (`template/src/lab/vi/`), MG library (`template/src/lab/mg/`), `overlay_key_audit.py` + opt-in `stableOverlays` | ASSISTED | ov3 lists typed by hand per shot with times | VI and MG not wired into Tactical3D episodes (Lab comps only) | `overlays.vi_layers` (≤ 2) rendered by VILab3D; brand accent overlays via gen_brand3d_props; `overlay_audit` gate with auto-fix; MG listed as manual |
| 9 | Narration | `tools/narrator.py params/check/process`, ElevenLabs connector (paid, owner credits), Scribe, `tools/e2a_narration_validator.py`, `tools/e2a_script_integrity.py` | ASSISTED | the take is a paid call approved per video; Scribe words; STT of the last 10 s | by design not automatable without owner credits | `narrator` gate: params + standard check, never generates (`audio: off` or an existing take) |
| 10 | Music | `tools/cinematic/music_director.py`, `tools/audio/e2a_voice_first_mixer.py`, `voice-dynamics.py` | ASSISTED | bed chosen per video, mix by hand-set parameters | no library index the factory can choose from | `music` field (none / existing file); mixing is a manual step |
| 10b | Sound design | `tools/audio/e2a_sound_events.py`, `e2a_audio_gate.py`, library `template/public/sfx/e2a/` | ASSISTED | events file written by hand (5-10 per 35-40 s) | no events from play marks | manual step (audio off in the Lab) |
| 11 | Subtitles | `PremiumSubtitles look='white'`, `scripts/make-srt.py` (needs real word timings), `qc-text-density.py` | AUTO once words exist | none after the take | none without a voice | SRT **PLACEHOLDER** by word count, clearly labelled |
| 12 | Edit | episode generators + `Tactical3D` / pro kit, `tools/tactical_studio.py render` | ASSISTED | the generator is the edit; cuts anchored to phrases by hand | see step 4 | candidate = 1 shot; full edit manual |
| 13 | QC | data: `qc-tactical3d.mts`, `qc-bounds.mts`, `frame-fit.mts`, `qc-realism-v33.mts`; video: `qc-video.py`, `qc-render-tech.py`, `qc-floor-flicker.py`, `tools/lab/qc/qc2.py` | AUTO per tool | a person runs 6-10 commands and reads them | no single ordered gate list with stop-on-fail for one production | `post_qc` gate: qc2 `--mp4` (+ qc-render-tech inside) + floor flicker; audio-off findings listed as EXPECTED, never as a pass |
| 14 | Candidate render | `npx remotion render` (rules: swangle, one render at a time, render lock) | ASSISTED | command typed per video, lock by convention | no measured cost per frame per production | `render` gate: `flock` on `/tmp/lab/render.lock` in-process, concurrency ≤ 2, ≤ 9 s, lock wait and render time measured |
| 15 | Caption | `e2a-brand` skill (claims), Metricool fields (owner only) | MANUAL | written per post | — | `caption_DRAFT.txt` (hook + concept + CTA + hashtags), brand review still manual |
| 16 | Cover | `scripts/make-cover.py` (E2A logo + title over a frame), `tools/make_cover.py` (branch 9ybhcw, not in this lineage) | AUTO from a frame + title | frame time and title chosen by hand | — | `package` gate: make-cover.py for E2A identity; clean frame for a lab brand (make-cover adds the E2A logo, wrong for a client) |

Also already present and reused, not rebuilt: `tools/tactical_studio.py` (V3 hash-chained gated studio, SHADOW/disabled; gates
select → script → storyboard → audio → render → qc → asset → authorise → schedule). The factory is the **production-side**
subset of it for one candidate, without ledger, budget or publishing code; it never touches Metricool or scheduled tasks.

## How to run

```bash
python3 -I tools/lab/factory/spec.py tools/lab/factory/specs/p2-low-man-split.json            # validate a spec
python3 -I tools/lab/factory/run_production.py tools/lab/factory/specs/p2-low-man-split.json --out /tmp/lab/factory/p2 [--skip-render] [--until camera]
python3 -m pytest -q tools/tests/test_lab_factory.py
```
Gate order: `spec → script → narrator → play_validation → camera → props → overlay_audit → render → post_qc → package`;
the first FAIL stops the run (later gates NOT_RUN) and `REPORT.md` + `report.json` are written in every case.

## Measured (3 test productions, 20 Dec 2026; details in SHOWROOM/automation/README.md)

| production | preparation (gates before render) | render under lock | s/frame | lock wait | post | first run | manual interventions |
|---|---|---|---|---|---|---|---|
| P1 horns two reads (LabBrand3D, lab brand) | 31.6 s | 604.7 s (180 fr) | 3.36 | 957.6 s | 9.0 s | STOPPED (11 ERRORs) | 1 spec edit (3 waivers) |
| P2 low man / split (VILab3D roles) | 22.0 s | 160.4 s (151 fr) | 1.06 | 209.8 s | 8.2 s | STOPPED (2 ERRORs) | 1 spec edit (1 waiver) |
| P3 one more dribble (VILab3D advantage) | 12.9 s | 94.0 s (139 fr) | 0.68 | 1197.3 s | 7.7 s | eurostep STOPPED (TRAVEL), onemore STOPPED (4) | play swap, 1 verified waiver, target duration fix |

Preparation is seconds; render is minutes and dominated by the renderer (premium LabBrand3D look ~3x VILab3D per frame) and by
the shared lock. Past manual productions were never timed, so no speed-up is claimed; qualitatively the factory removes the
hand-chaining of ~12 commands and the reading of 6 separate reports, and it adds the rules that were implicit (window, waivers,
stop-on-fail, audio-off findings labelled EXPECTED).

Findings for other Lab tools (not fixed here, not this project's files): qc2 `BALL_PALM_GAP` false positive on dribbles when the
V3.3 dump has no `st` state (verified on onemore-b-commit); `euro-a`/`euro-b` have no dribble events (TRAVEL in both validators);
`horns-rp-b-stay` O5 travel after the catch (ball_state V2 only); `lab-lm-*` 0.04 s double dribble at the drive start.

## Wave C (branch `lab/factory2`, 2026-12-20): gates V2

| gap reported by Wave B | fix | where |
|---|---|---|
| cover used DejaVu (no Anton TTF) | **cover V2** = Remotion still `FactoryCover` with **Anton** loaded offline from `template/public/anton.woff2` (via `src/theme.ts`, already in the repo; the `@remotion/google-fonts` Anton module would fetch fonts.gstatic.com, so it is NOT used). Title auto-fit (1 line, or 2 balanced lines when 1 line would be < 150 px; 84-190 px), text box = reel UI safe area ∩ 4:5 grid crop (y 345-1500, x 80-930), logo inside both. `cover_safe_areas.jpg` QC sheet (cover / guides: reel UI, 4:5, 3:4 / the 4:5 crop). `cover.engine: pil` keeps make-cover.py; make-cover.py is also the automatic fallback | `template/src/lab/factory/entry.tsx`, `run_production.cover_v2` |
| VILab3D cover showed the clip's HUD title under the cover title | cover background = the same VILab3D scene re-rendered **with `hud:false`**, frozen at the cover play time | idem |
| SRT placeholder, never synced | new **`subtitles` gate** (after narrator): `narrator.audio existing` + `narrator.words` (Scribe / alignment JSON) -> synced SRT, E2A minimal white rules (phrase groups at . ? ! :, at a comma once >= 4 words, at pauses > 0.4 s; <= 9 words, 1-2 lines of <= 28 chars, never ending a forced break on and/the/to..., sentence case with CAPS emphasis lowered, acronyms kept, no markup, no overlap), take-vs-words length check (`WORDS_TAKE_MISMATCH`). Audio off -> PLACEHOLDER file, every cue prefixed `[PLACEHOLDER]` | `tools/lab/factory/subtitles.py` |
| MG listed, not inserted | new **`mg` gate** (after post_qc, opt-in spec `mg.intro` / `mg.outro`): `FactoryMG` renders one `template/src/lab/mg/intros.tsx` component over a dimmed first/last frame of the candidate (or navy), joined with the concat demuxer **stream copy** when the encodes match (verified: same codec/profile/size/pix_fmt/fps/time_base), else a reported re-encode; frame count checked | `entry.tsx`, `run_production.g_mg` |
| centre-court logo upside down in P3 | cause: the logo is painted upright for cameras behind the basket (orbit yaw ~180); the smart camera chose yaw 0 (half-court side, basket at the top, `camera3d.ts`) and `onemore-b-commit` has no `courtLook` (the `lab-lm-*` plays already carry `logoFlip: true`, so P2 was upright). Opt-in `render.logo_upright: true` sets the EXISTING engine opt-in `play.courtLook.logoFlip` in the props copy from the mean orbit yaw (flip when abs(mean yaw) < 90). Play files untouched, engine untouched | `run_production.logo_flip_for` |
| no render benchmark | `tools/lab/factory/render_bench.py` + `docs/innovation-lab/research/C-render-benchmark.md` | |

Gate order now: `spec → script → narrator → subtitles → play_validation → camera → props → overlay_audit → render → post_qc → mg → package`.

### P2 re-run (spec `specs/p2v2-low-man-split.json` = P2 + mg intro/outro + logo_upright + cover V2), measured

| | Wave B P2 | Wave C P2 v2 |
|---|---|---|
| first run | STOPPED (2 ERRORs) | STOPPED at play_validation: qc2 now also reports the known 0.04 s hold as `BALL_DOUBLE_DRIBBLE` (after the Wave B merge), which the old `DOUBLE_DRIBBLE` waiver did not match -> 1 spec edit (same reason, new check name). The shipped `p2-low-man-split.json` would stop the same way today |
| preparation (gates before render) | 22.0 s | 19.6 s (subtitles gate 0.0 s) |
| render under lock (151 frames, concurrency 2) | 160.4 s (1.06 s/frame) | 185.6 s (1.23 s/frame, load avg ~5 during the run; lock wait 0 s) |
| post | 8.2 s (qc + package) | 465.4 s = post_qc 18.8 s + mg 251.0 s (2 x 78-frame 2D clips: 33.8 s of render, 214.5 s waiting for the shared lock) + package 195.5 s (cover still 12.0 s after 181.2 s lock wait) |
| total | - | 670.6 s; of it 395.7 s were lock waits behind other agents' renders |
| output | silent 5 s candidate | silent 5 s candidate + 10.2 s candidate with MG intro/outro (307 frames, stream copy), cover V2, PLACEHOLDER SRT |

The extra work itself costs ~46 s (2 MG clips + 1 cover still); the rest of the post time is the shared lock.
