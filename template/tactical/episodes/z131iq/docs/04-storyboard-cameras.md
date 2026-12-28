# 04 · Storyboard and camera table

Cuts are locked to the narration (each shot starts 0.12 s before its line). Every on-screen claim is gated by the
validator truth windows (`gate()` in the generator); a claim that is never true in its shot stops the build. No shot
plays faster than real time (`check_speed`, ≤ 1.05x); slow motion and freezes are used only on the decision and the
catch-and-shoot. Cameras: pitch is measured FROM VERTICAL (10-22 = tactical overhead, 50-58 = elevated three-quarter),
basket at the top (yaw -40..0). Each camera came from `scripts/fit-search.mts` over the shot window and was checked
with `scripts/frame-fit.mts` on the shot's key players (0 flagged frames on the players the shot is about; weak-side
players leave the tight decision camera by design).

## Master (35.25 s)
| # | t (s) | Shot | Play time (engine s) | Camera | Graphics |
|---|---|---|---|---|---|
| 1 | 0.00-2.94 | HOOK decision preview | 2.75 → 3.20 (slow), freeze | elevated 3/4 behind the right wing (58°, yaw -30) | BEAT THE 1-3-1 ZONE, E2A BASKETBALL IQ stamp, X5 red pin ONE DEFENDER, O2 gold / O5 blue markers, lanes O3→O2 (gold) and O3→O5 (blue) |
| 2 | 2.94-6.68 | FORMATION | rewind, 0.35 → 1.25 | tactical overhead (22°) | `1-3-1b` areas revealed, white formation lines X2-X3-X4, "1—3—1", then WATCH X5 (only X5 stays lit) |
| 3 | 6.68-10.96 | REVERSE + RUNNER | 1.25 → 3.20 (≈0.6-1x), freeze | overhead 32° → decision camera | REVERSE THE BALL chip, ball path O1→O3, gold trail on O2, red path on X5, RUNNER pin |
| 4 | 10.96-13.76 | CHOOSE | freeze 3.20 | decision camera | ONE DEFENDER. TWO THREATS. → MAKE HIM CHOOSE., X5 pin, both lanes |
| 5 | 13.76-19.65 | READ A: X5 stays | 3.20 → 5.90 (catch-and-shoot at 0.5x) | decision → skip-pass camera → corner camera (hoop in frame) | section A · X5 STAYS, STAYS pin, OPEN pin on O2, open space at the corner, pass lane, late closeout, hoop glow, CORNER THREE. |
| 6 | 19.65-25.05 | READ B: X5 flies out | rewind to 3.20 → 5.85 | decision → inside cameras | SAME ACTION. DIFFERENT READ., section B · X5 CLOSES, CLOSES OUT pin, red path on X5, ghost of X5 at the decision spot, OPEN pin + space on O5, pass lane, hoop glow, ATTACK INSIDE. |
| 7 | 25.05-29.49 | RECAP | rewind, freeze 3.20 | overhead 16° | STAY INSIDE → CORNER (gold) / CLOSE OUT → INSIDE (blue), both lanes |
| 8 | 29.49-35.25 | CLOSE + END CARD | freeze 3.20 | decision camera | ONE DEFENDER. TWO THREATS. → MAKE HIM CHOOSE., end card at 33.0 s: E2A / BASKETBALL IQ, FOLLOW FOR MORE EUROPEAN BASKETBALL, 2026 logo |

## Short (25.99 s), its own structure
| # | t (s) | Shot | Notes |
|---|---|---|---|
| 1 | 0.00-3.19 | HOOK = FORMATION | alt hook "Watch the bottom defender. He has a problem.", BEAT THE 1-3-1 ZONE, WATCH X5, HE HAS TO GUARD TWO. |
| 2 | 3.19-8.46 | REVERSE + RUNNER + silent decision freeze | the freeze carries ONE DEFENDER. TWO THREATS. and both lanes (no "choose" line) |
| 3 | 8.46-14.55 | READ A | as master |
| 4 | 14.55-20.23 | READ B | as master |
| 5 | 20.23-25.99 | CLOSE | silent recap chips under "One defender. Two threats.", MAKE HIM CHOOSE., end card at 23.74 s |

## Camera rigs
| Rig | Target (engine) | Dist | Pitch | Yaw | FOV |
|---|---|---|---|---|---|
| HOOK / decision preview | (-2.22, 4.73) | 13.0 → 12.7 | 58 | -30 | 50 |
| TOP (formation) | (1.22, 7.05) | 20.5 → 20.2 | 22 | 0 | 60 |
| REV (reversal + run) | (0.66, 6.97) | 22.75 | 32 | 0 | 56 |
| DEC (decision) | (-2.93, 5.93) | 13.5 → 13.2 | 56 | -30 | 52 |
| PASSC (read A pass) | (-3.33, 4.47) | 14.25 | 56 | -40 | 52 |
| CORNER (read A shot) | (-3.67, 2.01) | 18.0 | 50 | -30 | 52 |
| INSIDE / INSIDE2 (read B) | (-1.37, 4.68) / (-0.64, 3.51) | 16.25 / 14.75 | 56 | -30 | 52 |
| RECAP | (-2.37, 4.95) | 20.5 | 16 | 0 | 60 |
