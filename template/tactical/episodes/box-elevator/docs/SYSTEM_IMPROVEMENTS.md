# Reusable improvements from Box Elevator, two options (2026-12-06)

| Need | Reusable piece | How to use |
|---|---|---|
| Elevator doors (two screeners close a corridor after a cutter) | `src/t3d/elevator3d.tsx` ov3 `{type: 'elevatorDoors', doors: ['O4','O5'], cutter: 'O2'}` | follows the live screeners: two low translucent leaves, a floor corridor sized to the real free gap with flowing chevrons, white seam + one-off flash when the gap is shut (`shutGap`, default 0.62 m) |
| Elevator play geometry | `elevator` block in the play JSON (centre, axis, normal, openHalf, closedHalf, doors, cutter, chaser) | written by `specs/_gen-box-elevator.py`; any elevator set can copy the door timing (3-step close, x2stop ≥ shut + 0.1 s) |
| Two options from one trunk | one generator writes `-a` and `-b` plays, identical until a `decide` mark | the validator checks max difference 0.000 m before `decide` |
| Elevator / two-option validator | `tools/box_elevator_validate.py --a --b --dump-a --dump-b` | 29 checks: box, stagger outside/outside, legal screens, corridor diagonal + open/shut widths, cutter clearance, chaser held, option 1 open three, option 2 switch + slip, overlaps |
| Word-anchored edit | `_gen-box-elevator-reel.py` `L(k, i, shot)` + `fit(anchors, lo, hi)` | cuts and play events land on the narrator's words; `fit` builds a monotone remap within playback limits and drops anchors < 0.12 s from the shot end |
| Vertical camera set for a two-option reel | CAM_HOOK / D / E / A / B / C / TOP in `_gen-box-elevator-reel.py` | yaw 0 = basket at the top as in the reference; TOP = same overhead for both halves of the final comparison |
| Silent animatic | `--synthetic` (2.75 words/s) + `public/box-elevator/silence.wav` (generated locally, not committed) | review the full cut before spending voice credits |
