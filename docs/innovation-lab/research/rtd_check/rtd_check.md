# Read the Defense - decision simulator check

Source `interactive/read-the-defense/scenarios.json`. Scores are heuristic expected-points proxies (not probabilities). Flags are for coach review; no RTD answer was changed. CLOSE = top-two RTD options within 0.1.

| scenario | model | holder | RTD answer | sim best (RTD options) | margin | sim top (all) | margin all | +-0.2 s | flags |
|---|---|---|---|---|---|---|---|---|---|
| RTD-001-horns-x4-help | v1 | O1 | pop | keep | 0.045 | drive | 0.045 | -0.2:keep -0.1:keep +0.1:pop +0.2:released | DISAGREE, CLOSE, CLOSE_ALL, UNSTABLE |
| RTD-001-horns-x4-help | v2 | O1 | pop | pop | 0.266 | pass:O4 | 0.266 | -0.2:roll -0.1:pop +0.1:pop +0.2:released | UNSTABLE |
| RTD-001-horns-x4-help | v3 | O1 | pop | pop | 0.083 | pass:O4 | 0.083 | -0.2:roll -0.1:pop +0.1:pop +0.2:released | CLOSE, CLOSE_ALL, UNSTABLE |
| RTD-002-horns-x4-stays | v1 | O1 | roll | roll | 0.736 | pass:O5 | 0.074 | -0.2:roll -0.1:roll +0.1:roll +0.2:released | CLOSE_ALL |
| RTD-002-horns-x4-stays | v2 | O1 | roll | roll | 0.736 | pass:O5 | 0.619 | -0.2:roll -0.1:roll +0.1:roll +0.2:released | OK |
| RTD-002-horns-x4-stays | v3 | O1 | roll | roll | 0.736 | pass:O5 | 0.236 | -0.2:roll -0.1:roll +0.1:roll +0.2:released | OK |
| RTD-003-spain-drop | v1 | O1 | pullup | pullup | 0.968 | shoot | 0.276 | -0.2:pullup -0.1:pullup +0.1:pullup +0.2:pullup | OK |
| RTD-003-spain-drop | v2 | O1 | pullup | pullup | 0.968 | shoot | 0.566 | -0.2:pullup -0.1:pullup +0.1:pullup +0.2:pullup | OK |
| RTD-003-spain-drop | v3 | O1 | pullup | pullup | 0.924 | shoot | 0.508 | -0.2:pullup -0.1:pullup +0.1:pullup +0.2:pullup | OK |

## For coach review

- **RTD-001-horns-x4-help** (v1): DISAGREE, CLOSE, CLOSE_ALL, UNSTABLE. RTD ranking by the sim: keep=1.116, pop=1.071, roll=0.771.
- **RTD-001-horns-x4-help** (v2): UNSTABLE. RTD ranking by the sim: pop=1.037, roll=0.771, keep=0.571.
  - PASS to O4 (chest): lane available, ball 0.94 s in the air; X2 recovers 4.96 -> 4.08 m; O4 then: shoot three (open).
  - PASS to O5 (chest): lane available, ball 0.47 s in the air; X4 recovers 0.96 -> 0.95 m; O5 then: drive (tight, 0 help).
  - DRIVE (rim lane, 1.56 s): clearance 1.5 m (X4) = open; help that arrives first: X2 (1.54 s), X3 (1.51 s), X4 (0.66 s).
- **RTD-001-horns-x4-help** (v3): CLOSE, CLOSE_ALL, UNSTABLE. RTD ranking by the sim: pop=1.037, keep=0.954, roll=0.771.
  - PASS to O4 (chest): lane available, ball 0.94 s in the air; X2 recovers 4.96 -> 4.08 m; O4 then: shoot three (open).
  - DRIVE (rim lane, 1.56 s): clearance 1.5 m (X4) = open; help that arrives first: X2 (1.54 s), X3 (1.51 s), X4 (0.66 s). Kick: X2 helps, kick to O2 (chest, lane available) = 0.954 vs finish 0.571 -> kick.
  - PASS to O5 (chest): lane available, ball 0.47 s in the air; X4 recovers 0.96 -> 0.95 m; O5 then: drive (tight, 0 help).
- **RTD-002-horns-x4-stays** (v1): CLOSE_ALL. RTD ranking by the sim: roll=1.19, keep=0.454, pop=0.268.
