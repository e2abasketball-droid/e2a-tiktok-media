# Engine improvement notes — Defensive Masterclass Part 1

All additions are opt-in and backward compatible (no production default changed; `athleteRenderer` default stays `legacy`,
this episode opts into `v33`).

## Added
1. **`src/t3d/defense3d.tsx` — reusable defensive graphics (ov3 world overlays)**
   - `dmDistance {a, b, tone?, tones?}` — Distance Analyzer: floor ribbon between two pelvises, red/gold, timed tone changes.
   - `dmFootwork {player, plants?, base?, com?, dir?, tone?}` — E2A Footwork Analyzer: gold pulse on each real plant
     (detected from the rendered pose, not from authored keys), base line between planted feet, centre-of-mass floor dot
     (gold inside the base, red outside = off balance), short velocity cue.
   - `dmHip {player, route?, danger?}` — Hip Direction Guide: thin gold arc at hip height, short direction line, gold
     route arrow, subtle red danger lane (no giant spinning ring).
   - `dmReach {player, side}` — Reaching Error: restrained red glow along the reaching arm.
   - `dmLane {receiver, blocker?, hand?}` — Passing Lane: ball → receiver's hands; stops at the blocker's hand (gold ring)
     when the hand is in the lane.
   - `dmTrail {player, window?, tone?}` — momentum trail of the pelvis on the floor.
   Registered in `overlays3d.tsx` (6 new cases), no change to existing overlays.
2. **`src/t3d/choreo.ts` — dribble realism (opt-in)**: `dribble.floor` (explicit floor-contact beats) and `dribble.side`
   (ball side keys, crossover); the dribbling hand meets the ball on every bounce. Without the new keys the output is
   identical to before.
3. **`tactical/specs/_dm1_lib.py` — 1v1 choreography library**: `Actor` (pelvis/body/look/hand keys, `st()` solves the
   foot spot from pelvis + heading, `run()` alternating running steps), rotation about the basket, tracks, and a numeric
   QC (`qc()`: leg reach, planted-foot spacing, crossed feet in stance, pelvis acceleration spikes, body overlap,
   planted-foot overlap between players). Output in `episodes/dm1/plays-qc.json`.
4. **`tactical/episodes/_gen-dm1.py` — scene-based master**: scenes as named groups of shots on one 30 fps timeline,
   `scene-manifest.json` (start / end-exclusive / duration frames per scene and shot, narration words, anchors, events)
   and a programmatic boundary validator (contiguity, no gap/overlap, no word cut by a scene boundary, min 6 frames/shot).
   Composition `DefensiveMasterclassPart1` in `Root.tsx` (Tactical3D with these props).

## Lessons / next improvements
- Static orbit targets lose a 1v1 at close range: use `{follow: [ids], z, window}` targets for every close shot.
- A camera "in front of the defender" is behind the attacker: in 1v1 teaching shots use a side 3/4 (yaw from ±x, 0.3–0.6
  toward +y) so the attacker never hides the defender's feet.
- Wing / corner camera angles over the cinema floor can bloom (overexposed sheen around FIX 04): a floor-gloss clamp per
  camera angle would help.
- Plays are short (3–4 s) vs narration lines (4–6 s): authored plays for a masterclass should be ~5 s with an idle
  stance phase, so slow motion is a choice and not a necessity.
- Candidate engine features for Part 2: ball-poke contact event (hand ↔ ball proximity gate), steal trajectory, a
  "timing window" floor graphic synced to the dribble's floor beats (`dribble.floor` already exposes them).
