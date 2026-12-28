# QC report — E2A Defensive Masterclass Part 1 (V1, 2026-12-01)

Master `e2a-defensive-masterclass-part1-v1-social.mp4`: 1080×1920, 30 fps CFR, H.264 (CRF 20), AAC 48 kHz 256 kbps,
78.800 s = 2,364 frames. Trial `e2a-defensive-masterclass-part1-v1-trial.mp4`: same edit and SAME voice take.

## 1. Animation QC
- **Preproduction biomechanics test** (before the episode was built): contain stance at 1× low tracking, the same plant
  and recovery at 0.35× feet macro with Footwork Analyzer + Hip Guide, chop-step braking at 0.45× side profile, stance
  change at 0.5×. Result: plants hold (no foot slide), weight transfer and hip rotation read correctly; the static cameras
  lost the players at close range → every close shot now uses player-tracking cameras (`follow` targets).
- Numeric choreography QC per play (`../plays-qc.json`, `_dm1_lib.qc`): no planted-foot slide (planted feet cannot move by
  construction), no crossed feet in stance, no body interpenetration (min pelvis gap ≥ 0.068 m beyond the 0.38 m body
  circle), no planted-foot overlap between players. Residual warnings, all minor and checked visually:
  leg reach 1.00–1.15 of the leg length at single frames during running steps (the engine caps the pelvis, no visible pop);
  attacker pelvis acceleration 26–40 m/s² at the jump-shot gather / crossover (t1-far, t3, t5-lunge, close) — inside a
  real jump-stop, not a teleport.
- Visual review: half-resolution preview of the whole episode (6 frames per shot) + full-resolution checks. Fixed after
  review: cameras placed behind the attacker hid the defender (all 1v1 cameras moved to a side 3/4), subtitle blocks of 4
  lines (now ≤ 5 words / 2 lines), the reaching shot lost the players at its end (wider tracking).
- Known minor flaws (V1): the wing angle of FIX 04 shows a bright floor sheen; in FIX 04 the hip-tracking close-up keeps the
  attacker mostly out of frame for the stance change (by design, but the help defender only appears in the replay shot);
  the closing freeze uses the engine freeze grade (desaturated), which makes the end card a little grey.

## 2. Audio QC
- Voice: ONE Nathaniel take (eleven_v4), cut only inside its own silences (RMS < −38 dB checked at every cut,
  `../voice-edit-report.json`), Voice Dynamics `--preserve` (no line turned down).
- Music: original E2A dark garage shuffle ⇄ half-time psychedelic bed (`music-licence.md`), synced to the edit.
- Master: **−14.8 LUFS integrated, true peak −1.3 dBTP** (LRA 4.1 LU), within −14 ±1 / ≤ −1 dBTP. Trial: −15.1 LUFS, −1.5 dBTP.
- No ball-bounce sound (no SFX at all), no crowd, no whooshes. Music state changes: half-time on each slow-motion beat,
  grooves return on FIX 01/02/04/05 and exactly on the FIX 05 push-off (67.07 s).

## 3. Scene assembly QC
- One composition (`DefensiveMasterclassPart1`), 7 scenes, 23 shots, one global timeline, one voice file, one music file
  (never restarted). Manifest `../scene-manifest.json` (start / end-exclusive / duration frames per scene and shot).
- Programmatic validation (`_gen-dm1.py validate`): PASS — first scene at frame 0, last ends at 2,364, scenes and shots
  contiguous (no gap, no overlap), no word cut by a scene boundary, every shot ≥ 6 frames.

| Scene | Frames | Seconds |
|---|---|---|
| HOOK | 0–151 | 0.00–5.03 |
| TIP01 Distance | 151–617 | 5.03–20.57 |
| TIP02 Footwork | 617–986 | 20.57–32.87 |
| TIP03 Active hands | 986–1282 | 32.87–42.73 |
| TIP04 Control the angle | 1282–1695 | 42.73–56.50 |
| TIP05 Control your steps | 1695–2088 | 56.50–69.60 |
| CLOSING | 2088–2364 | 69.60–78.80 |

Acceptance checks on the rendered master:
1. Exact duration 78.800 s / 2,364 frames, 30 fps CFR — PASS.
2. 12 frames inspected around every scene boundary (6 before, 6 after) and around the loop point (end → start) — PASS:
   clean cuts, no black or blank frame, no duplicated/held frame, headers fade in after the cut.
3. Black frames (blackdetect 0.05 s) — 0.
4. Unintended frozen video (freezedetect 0.6 s) — 0 (the hook freeze is 0.38 s and intentional; the closing freeze has a
   moving camera).
5. Floor flicker (`qc-floor-flicker.py`) — 0 bad frames in 2,364.
6. Narration continuity — one take, no restarts; audio/video length equal.
7. Music continuity — one bed, no restarts at scene boundaries.
8. Character continuity — same O1/X1 heights, kits and renderer (v33) in every scene.
9. Shared visual settings — env cinema, grade, fonts, palette identical across scenes.
10. Subtitles — word-level highlight, ≤ 2 lines, hidden under the end card; FIX headers at y 200, chips at y 236/320,
    subtitles at y 1560 (no overlap with titles).
11. Close / medium-close coverage — 21 of 23 shots start on a close or medium-close camera (91 %; brief 75–85 %, the two
    contextual shots are the FIX 01 "too far" and FIX 04 help shots).
12. Loop — the last frame (frozen 1v1 + end card) cuts back to the hook's 1v1 at the top of the key.
