# Reusable improvements from "The 1-3-1 Zone Explained" (8 Dec 2026)

All are **opt-in**: nothing changes in older episodes unless their props use the new keys.

## 1. E2A Defensive Responsibility Map (`respMap`, src/t3d/resp3d.tsx)
One translucent rounded floor area per defender, plated floor label, pops in one by one.
- `zones[]`: `rect [cx, cy, w, h]` (engine metres) or `follow` + `offset`; `band: true` draws a stadium (the 1-3-1 TAIL baseline band);
  `marks` (corner markers), `arrows` (dashed POTENTIAL moves, never drawn as executed); `at` / `out` per zone; `dimAt` / `dimTo`.
- Colour grammar: cyan = responsibility, gold = the key role (TAIL). The areas are illustrative, not rigid territories.
- Example: `_gen-z131x-reel.py` `ZONES` + `rmap()`. Works for any zone (2-3, 3-2, 1-3-1, 2-1-2, match-up).

## 2. E2A Dynamic Trap Zone (`trapZone`)
Padded, smoothed hull of the REAL positions of the ball handler + the trappers, red rings under the trappers, white ball marker.
- `on` = play time the trap is actually set (nothing before it); `fadeAt` = play time it dissolves (trap transfer).
- Rule learnt: in a frozen hold (play time not moving) pass `on` lower than the held time (e.g. -1), or it never grows in.

## 3. Passing Lane Denial (`laneDeny`)
White dashed lanes from the ball handler `src` to receivers; a red X only where the named defender `by` is within `reach` m of the lane.
- The origin key is `src` (not `from`): `from` / `to` are the overlay timing keys.
- The claim must be checked by the play validator (tools/z131x_validate.py checks the same lanes and reach).

## 4. Accent titles and chips (Tactical3D screen items)
- `title.accent`: colour of the highlighted lines (red = pressure, green = opportunity). Default stays gold.
- `chip.tone`: + `green` and `white`.

## 5. Decision-state branching + editorial rewind
`_gen-z131x.py` writes `ZONE_131_SIDELINE_TRAP_STATE.json` and `FLASH_MIDDLE_CATCH_STATE.json`. Both reads are separate plays that are
asserted identical up to `marks.decide` (validator check "reads identical up to decide"), so the REWIND lands on exactly the same frame.

## 6. Audio-first sentence breaths (`_voice-z131x.py`)
When the natural take is shorter than the target, silence is added ONLY at sentence pauses that Scribe and silencedetect both confirm,
opened at the middle of the pause and filled with the take's own room floor (x0.7) with 25 ms fades. No cut inside a sentence,
no digital silence, no time stretch. This reel: main part of the take ~40.2 s of speech (the hook B line is a separate segment of the same take); 8 breaths, +9.1 s, final voice 50.64 s.

## 7. Tactical validator template (`tools/z131x_validate.py`)
Generic checks worth copying for any zone video: body spacing >= 0.55 m, speed <= 8.5 m/s, trap distances, lane reach, "N on the ball",
open receiver distance, three-point position, "behind the defender" geometry, branch identity before the decision.

## 8. Stills tool (`scripts/_z131x-stills.mjs`)
Bundles once and renders any list of timestamps as JPEG stills (fast visual QC before any full render).
