# E2A Space Reveal (reusable component)

File: `template/tactical/episodes/_e2a_space_reveal.py` (class `SpaceReveal`). It returns standard Ov3 overlay items, so it needs no new renderer code and works with any Tactical3DV2 episode.

## What it shows, in order
1. **Red tracking ring** (`lockRing`) on the helper, from the measured commit onset until just after the pass.
2. **Red ghost** (`ghost`) at the helper's original spot, linked to where he is now. Short-lived (1.2 s default). It is not a second player.
3. **Gold space** (`openSpace`) on the floor.
4. **Gold cutter path** (`route`), the cutter's simulated path from the cut onset to the catch.
5. **Pass lane** (`passLane`) only from the validator's PASSING_LANE_OPEN event to the real catch.
6. **Everything off at the catch**, so the finish stays clean.

## Where the numbers come from
- Positions: the dump from `scripts/dump-play-frames.mts` (120 fps, engine coordinates).
- Times: the play validator's events (DEFENDER_HELP_COMMIT, BASELINE_CUT_START, PASSING_LANE_OPEN, HIGH_LOW_PASS_RELEASE, CUTTER_CATCH).
- Space centre: the point of the cutter's own path that is closest to the helper's original spot, among the points that stay at least `min_clear` (1.5 m) from every defender from the moment the space is shown until the catch. The space appears once the helper is 0.30 m from his spot.

## Measured in this play
- Commit onset at engine 3.375 s. Ghost at (−0.625, 2.308).
- Space visible from 3.525 s. Centre (−2.5, 1.45), radius 1.1 m, minimum clearance 2.32 m.
- Lane open 3.658 s, catch 4.45 s.

## Usage
```python
from _e2a_space_reveal import SpaceReveal
sr = SpaceReveal(frames_json, events_engine, helper="X5", cutter="O4", passer="O5")
items = sr.items(to_shot)   # to_shot(play_t) -> shot time
sr.report                   # measured values for QA
```
Options: `show_ring`, `show_ghost`, `ghost_s`, `cutter_from`. Colours: gold #C9A24D, red #E5483A.
