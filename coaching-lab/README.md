# E2A Coaching Lab — series standard (v2, from E2A-CL-001 V002, 24 Dec 2026)

Short 9:16 English videos (45–60 s) that tell a **coach** how to run, watch and correct one drill. Each episode = a finished MP4 + a drill guide
+ a structured record for the course platform. v2 replaces the way a video is **made and cut**; the v1 text is kept below for the first film.

## v2 in one page
| Part | Time | What the coach sees |
|---|---|---|
| Problem | 0–4 s | the mistake at game speed, frozen; one label; the open player is named. Basketball in the first frame, no logo |
| Setup | 4–11 s | whole floor, attackers, defenders: who stands where, who has the ball |
| How to run it | 11–16 s | one live rep without stopping, the camera runs with the ball |
| What to correct | 16–31 s | two mistakes. Each one: mistake → frozen reason → the same start under the **same camera**, done right. Never a split screen |
| Progression | 31–44 s | the rotation from above, frozen, with a role over each player (`roles`), then at game speed |
| Takeaway | 44–51 s | what the coach rewards, one card with the logo |

- **Every sentence is an instruction to the coach.** Read the script alone: if a line does not say what to do, cut it.
- **Useful change of picture every 1–3 s**; cameras: player level (`social`), elevated (`tactical`), from above (`aerial`), running with the player (`run=`), frozen.
- **Players large:** give `see()` only the players of the idea; whole-floor views last 1.5 s at most.
- **Two graphics at a time.** Red = the mistake, gold = attack and solution, pale blue = defence. Words over players are drawn on the finished picture.
- Engine: `template/src/gev2` (V2.1 bodies and light, V3 floor and basket). Not Unreal.
- Format code: `tools/gev2/pieces/coaching_lab.py`. Example episode: `template/tactical/episodes/coachinglab/cl001v2/` (plays, film, audio). Steps: `templates/EPISODE_TEMPLATE.md`.
- Audio: one continuous Nathaniel take, real speech-to-text before cutting, library music 13.5 LU under the voice, 8–10 quiet sounds, no ball bounce, −14 LUFS.

---
# v1 (film of 21–22 Dec 2026, older engine)

Short 9:16 English videos (50–60 s) that teach **coaches** one reproducible drill. Each episode = a finished MP4 + a drill guide
+ a structured metadata record that the course / learning platform can reuse.

## Episode structure (PROBLEM → SOLUTION → DEMO → EXPLANATION → APPLICATION)
| Beat | Time | Content |
|---|---|---|
| Hook / problem | 0–4 s | the real mistake the drill fixes, freeze + coral label (e.g. MISSED ADVANTAGE) |
| Solution | 4–8 s | title `E2A COACHING LAB` kicker + `DRILL 00N — NAME`, discreet 2026 logo |
| Setup | 8–16 s | overhead full / half court frozen: roles, coach, queue; then the first movements |
| Demo | 16–30 s | elevated camera, slow motion only where the read happens |
| Coaching points | 30–43 s | `COACH 3 THINGS` + `1 / 3`, `2 / 3`, `3 / 3` freezes; IF/THEN chips when the answer depends on the defence |
| Progression | 43–54 s | the next level of the drill (continuity, numbers change) |
| CTA | 54–60 s | `SAVE THIS FOR YOUR NEXT PRACTICE` + logo |

## Visual system
- Engine: Tactical3D (Remotion + three.js), v33 athletes, look2 (`sport2`, premium athletes, fog [60, 150] for full-court overheads).
- Cameras: **A overhead tactical** (main, fov 50, pitch 24–30, full court fits 9:16), **B elevated behind the attack** (yaw −15..−20,
  pitch 46), close-ups only if they add information. The attack always goes UP the screen; a phase that attacks the other basket starts
  with the same real-world view (`cl_play.mirror_cam`) and then turns 180°.
- Colours: WHITE ball handler / context, GOLD the advantage and the correct action, soft BLUE `#8DB2F0` the defender whose choice
  creates the read, CORAL `#FF6B57` the mistake (red only for defensive errors). Labels always carry text, never colour only.
- Markers: rings (1.4–1.5 m in overheads, 0.85–0.9 m in elevated shots), consumed route arrows, dashed pass arrows, pins.
  Max 2 tactical overlays per beat. Stable overlay keys on.
- Subtitles: E2A Minimal White from the real STT words; titles Anton, body Inter; safe areas top 20 %, bottom 24 %.

## Audio
Nathaniel, one continuous take (`tools/narrator.py`), real STT before editing; cuts only at real pauses. E2A cinematic library music
(extend by whole bars, never generate without approval), voice-first mix (music −8 dB variant), −14 LUFS ±1, TP ≤ −1 dBTP,
5–10 SFX from the E2A Sound Design Library, never a ball-bounce sound, `e2a_audio_gate.py` PASS + human listening.

## Drills as plays (series kit `template/tactical/episodes/coachinglab/cl_play.py`)
A drill is written as PHASES (one engine play each) and PEOPLE (one entry per real person). The engine ids O1–O5 / X1–X5 decide
body behaviour; `people_meta()` writes per-player `skin`, `num`, `kitTeam` ('O' | 'X' | 'C' = coach kit) so the same person keeps
body, kit and number when a later phase gives him another id. Hidden ids go in `clHidden` and are hidden per shot.
Validate every drill with its own validator (drill rules + the generic validator) before any render.

## Files per episode
`coaching-lab/episodes/E2A-CL-00N/`: `E2A_Coaching_Lab_00N_SCRIPT.md`, `_DRILL_GUIDE.md`, `_QC.md`, `E2A-CL-00N.drill.json`.
Code: `template/tactical/episodes/coachinglab/cl00N/`. Deliverables: `media/manual/<date>-coaching-lab-00N/` and
`/mnt/project-files/tactical-studio/E2A_COACHING_LAB_00N/`. Templates: `coaching-lab/templates/`.

## Episodes
| ID | Drill | Status |
|---|---|---|
| E2A-CL-001 | Continuous 3v2 (3v2 → 2v1) | V001 delivered 21 Dec 2026, unpublished |
| E2A-CL-001 V002 | Continuous 3v2 (3v2 → 2v1), rebuilt | delivered 24 Dec 2026, unpublished, awaiting owner and coach review |
