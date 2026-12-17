# E2A_HighMidcourt_TacticalCam (v1, 5 Dec 2026)

Reusable tactical camera for vertical (1080×1920) E2A breakdowns where **all ten players** must stay readable.
First used in Ram Spain PnR Skip V2. Preset: `template/tactical/presets/e2a-highmidcourt-tacticalcam.json`.

## Rig
| Parameter | Value | Meaning |
|---|---|---|
| type | orbit | engine orbit rig (`src/t3d/camera3d.ts` toCam) |
| target | [0, 4.6, 0.6] | on the court's central axis, 4.6 m from the baseline (just above the free-throw line) |
| dist | 18.0 m | |
| pitch | 44° | measured **from the vertical** (0 = straight down) → 46° elevation |
| yaw | 0 | basket at the TOP of the frame, offence's left on screen-left (the engine mirror is already handled by the play generators) |
| fov | 70° (vertical) | |
| camera position | x 0, y 17.1 m, z 13.5 m | ~3 m behind the half-court line, 13.5 m high |

## Positioning method
1. Project every player (feet, head, both shoulders), the ball, the rim, the backboard and court landmarks (both corners,
   both wings, top of the key, both baseline ends) through the real camera maths on every 1/30 s of every play variant:
   `node --experimental-strip-types scripts/hmc-camera-eval.mts <cands.json> <play1,play2> [--top --bottom --side]`.
2. For each candidate (yaw, pitch, fov, target) the tool finds the **smallest distance** with zero flagged frames.
3. Score = median player height (px) − 0.12 × occluded player-pair frames (two bodies covering > 35 % of the smaller).
   Keep yaw 0 (symmetry: both sides read the same) unless an offset removes much more occlusion.
4. Confirm on the edit with `scripts/frame-fit.mts` (0 flagged frames) and by looking at rendered frames.

## Framing rules
- Safe frame for players: top 300 px, bottom 1500 px, side 24 px. Titles/chips live in the top band (120–360 px, over the
  stands), short subtitles (≤ 4 words) in the bottom band (1600–1760 px, over the empty floor near half court).
  Nothing is drawn over the court band.
- ONE camera for the whole tactical story (setup, screens, decision, both reads). No orbits, no close-ups, no flips.
- Portrait limit: the frame is **width-limited** (both corners ≈ 15 m must fit 1080 px), so players are ~95–115 px tall.
  Compensate with markers (attack gold rings, defence segmented white) and one-word pins, not with zooms.
- Lower elevation (pitch ≥ 48) = bigger players but more occlusion on central screens; higher (pitch ≤ 36) = flat,
  small players. 40–46 is the useful range.

## Graphic projection
All graphics are world-space overlays (route, screenTag, passLane, openSpace, openLane, ghost, ring/marker) or pins
projected from the player's real position (pinV2), so they stay glued to the action from this camera.
Floor labels under a screener get hidden by bodies from this height: keep screenTag labels empty and put the word in a chip.

## Suitable use cases
Pick-and-roll families with weak-side reads, zone offence/defence rotations, BLOB/SLOB sets, help-side teaching,
longer Academy explanations (same rig in 16:9 needs a new fit: it becomes depth-limited instead of width-limited).
Not for footwork/finishing detail (use an isolated proof camera for that).
