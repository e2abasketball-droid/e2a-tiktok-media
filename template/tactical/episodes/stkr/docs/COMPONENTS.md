# Reusable components (implemented and used in this video)

All opt-in: no engine default changed. Older videos render identically.

## 1. E2A Dynamic Dual Threat System — `src/t3d/dualthreat3d.tsx` (overlay `dualThreat`)
One defender, two simultaneous threats, drawn from the real positions every frame (survives slow motion, freezes, rewinds).
- roller threat: green ring + translucent lane towards the rim; opacity from the REAL free space (distance of the nearest
  defender to the lane), so a space occupied by a defender is never painted as free;
- shooter threat: green ring + translucent disc; opacity from the real nearest-defender distance;
- dilemma: red ring on the defender + two DOTTED responsibility lines (round dots, distinct from dashed routes and pass lines);
- reaction (`resolve: 'roll'|'shooter'`, `resolveAt`): the abandoned line and the covered threat fade;
- Defensive Responsibility Transfer (`prevT`): semi-transparent ring on the defender's previous spot + short dashed red trail;
- `measure`: live distance (m) shooter → nearest defender, measured, never typed by hand.
Props: `{type:'dualThreat', defender, roller, shooter, others?, at?:{roller,shooter,def,links}, resolve?, resolveAt?, prevT?, measure?, zones?, from, to}`.

## 2. E2A Dynamic Stack Line — same file (overlay `stackLine`)
Temporary dashed gold floor line screener → shooter (+ ball handler): shows the vertical stack alignment.
Used with the existing `pin` overlays (BALL HANDLER / SCREENER / SHOOTER) = Dynamic Stack Formation.

## 3. STACK_PNR_DECISION_STATE — `tactical/episodes/stkr/STACK_PNR_DECISION_STATE.json`
Common decision state written by the generator: positions, velocities, ball holder at t = 5.489. Both reads are generated from
the same common tracks and the validator proves they are identical up to that instant (0.000 m, same ball).

## 4. Validator — `tools/stkr_validate.py`
55 checks: 3 v 3, stack geometry, legal screen, over-the-top chase, roll + lift together, X2 between both threats, identical
reads, no pass through a defender, no body overlap, speeds, read A (help, open catch, behind the arc, late closeout), read B
(stay home, window, late recovery, finish at the rim), physically real bounce pass (floor contact, physics bounce point, catch height).

## 5. Audio-first edit tools
- `tactical/episodes/stkr/_align-stkr.py`: corrects TTS alignment drift locally (natural pauses snapped to punctuation), 0 credits.
- `tactical/episodes/stkr/_voice-stkr.py`: cuts main / hook B / hook C from the ONE take only inside natural pauses (no inserted silence).
- `tactical/episodes/stkr/_audio-stkr.sh`: voice polish + continuous E2A bed (no SFX) + one gain to −14 LUFS, limiter −1.5 dBTP.
- `tactical/episodes/_gen-stkr-reel.py`: shot list placed from the word timings; camera A/B/C switch (`--cam`), hook previews (`--hook B|C`).
