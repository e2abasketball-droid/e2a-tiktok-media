# 02 · Tactical play: E2A_ZONE_32_HIGH_POST_CUT

- **Generator:** `template/tactical/specs/_gen-zone32iq.py`
- **Play files:** `tactical/plays/zone32iq.json` and `tactical/zone32iq/E2A_ZONE_32_HIGH_POST_CUT.json`
- **Validator:** `tools/zone32iq_validate.py`. Result: **PASS, 43 passed / 1 warning / 0 failed**. The warning is X5's acceleration of 13.0 m/s² at about 3.97 s, which is under the 14 limit but above the 10 warning level.
- **Coordinates:** owner court, in metres; the basket is at y ≈ 0. The engine uses x = −x and t + 0.6.

## One continuous action
1. The 3-2 is set: X1 at the top, X2 and X3 on the wings, X4 and X5 low.
2. O1 dribbles left and passes to O2 on the left wing. O1 then cuts through the middle to the left corner, and X1 tracks him.
3. O5 flashes from the low block to the high post and catches the pass from O2 at 2.50 s. X1 is 2.03 m away and above him.
4. O5 faces up (the threat comes at 2.62 s).
5. **X5, the low defender on the weak side, commits** toward O5 at 2.775 s and closes 1.59 m. This is the helper chosen by the simulation, not scripted by hand: the first low defender closing on O5 at more than 1.2 m/s.
6. O4 starts the baseline cut behind X5 at 2.867 s. The passing lane O5→O4 opens at 3.058 s.
7. O5 throws a bounce pass at 3.30 s. O4 catches at 3.85 s, 3.41 m from the nearest defender (X3).
8. Legal layup: takeoff at 4.297 s, release at 4.525 s (1.98 m from X5, who recovers but arrives late), ball through the rim at 4.942 s.

Nobody is frozen. Every defender's movement has a cause, and the audit is listed in the validation JSON (`defensive_audit`).

## Event timeline (owner seconds, measured by the validator at 120 fps)
| Event | t (s) |
|---|---|
| START_ALIGNMENT | 0.000 |
| FIRST_PASS_RELEASE | 0.900 |
| HIGH_POST_FLASH_START | 1.258 |
| FIRST_PASS_CATCH | 1.450 |
| HIGH_POST_CATCH | 2.500 |
| HIGH_POST_THREAT | 2.620 |
| DEFENDER_HELP_COMMIT | 2.775 |
| BASELINE_CUT_START | 2.867 |
| PASSING_LANE_OPEN | 3.058 |
| HIGH_LOW_PASS_RELEASE | 3.300 |
| CUTTER_CATCH | 3.850 |
| LAYUP_TAKEOFF | 4.297 |
| SHOT_RELEASE | 4.525 |
| BALL_THROUGH_RIM | 4.942 |
| PLAY_END | 5.600 |

The flash starts while the first pass is still in the air. That is deliberate, so the event-order check skips this one pair.

## Measured advantage
| Measure | Value |
|---|---|
| Helper | X5 |
| Helper gain toward O5 | 1.59 m |
| Lane clearance at the pass release | 1.53 m (closest defender: X5) |
| O4 to nearest defender at the catch | 3.41 m (X3) |
| X5 to O4 at the catch | 4.69 m |
| O4 to nearest defender at release | 1.98 m (X5, not between O4 and the rim) |
| X1 to O5 at the high-post catch | 2.03 m |

## Truth windows (graphics appear only inside them)
| Window | Owner s |
|---|---|
| shape_32 | −0.6 → 2.508 |
| o5_flash | 1.258 → 2.508 |
| hp_catch | 2.5 → 3.308 |
| help_commit | 2.933 → 3.858 (red label appears only once X5 has visibly committed) |
| space_open | 3.108 → 3.958 |
| lane_open | 3.058 → 3.308 |
| o4_open | 2.867 → 4.683 |

## Defence configuration
| Defender | Role | Behaviour |
|---|---|---|
| X1 | top | Guards O1, tracks his cut through the middle, then sags toward the high post once O5 catches |
| X2 | left wing | Closes out on O2, then sinks toward the elbow |
| X3 | right wing | Stays with O3 (≤ 2.4 m) and steps down after the pass |
| X4 | left low | Follows O1 to the corner (≤ 2.0 m after 3.2 s) |
| X5 | right low | Slides to the middle of the lane before the catch, **commits up to O5**, and recovers late to contest |

## Research basis
See `03-tactical-research.md`. Two sources loaded (coachesclipboard 3-2 zone offense and the 3-2 high-low page). Two sources were blocked (DNS) and were not used.
