# E2AL-010 V9 — QC (owner review 28 Dec 2026)

Owner corrections 1–9 (thread "Rehacer Learn 010: presión 2-2-1", 28 Dec 05:16Z). Same Nathaniel take; 14 new/changed
lines from ONE patch take (596 cr, flow 7BlN3mCNtgQz3X23Q5ey). Voice 403.05 s, mix -14.8 LUFS, TP <= -4.6 dBTP.

## Responsibilities by phase (press221.py: BACK / REVERSE, back221 / reverse221)
| | Phase A (pass back to the inbounder) | Phase B (reversal) | Phase C (new trap) |
|---|---|---|---|
| D1 (front, ball side) | stays with the passer | drops to the middle lane | owns the middle |
| D2 (front, weak side) | contains the inbounder, oriented to his own side | slides to the new receiver | trap (inside hip) |
| D3 (second, ball side) | back to the up-the-line lane | holds the middle in the transition | weak diagonal (on the weak-side cutter) |
| D4 (second, weak diagonal) | steps up to protect the middle | leaves the middle to trap with D2 | trap (in front, cuts the sideline) |
| D5 (safety) | inside, close to the 5 | inside, travels WITH the 5 | inside, close to the 5 |
Mirror: the same functions with side = -1 (spots mirrored in x).

## D5 – O5 distance (median / max over the play, m)
V8 -> V9: core 2.5/2.7 -> 1.2/1.7 · s1-back 2.5/5.7 -> 1.2/1.7 · s2-reverse 3.2/5.7 -> 1.2/1.7 · reverse 2.1/2.7 -> 1.2/1.2 ·
broken 4.2/6.6 -> 1.8/5.4 · s4-forward 2.2/4.4 -> 1.3/2.1 · slowrev 2.1/2.7 -> 1.2/1.2 (d5_spot: on the 5-rim line, shaded to
the ball, >= 1.0 m from the 5; moves with the 5's own timing). Mistake plays early-bad / nocall-bad / safetyhigh-bad keep
the error they teach (auto D5 off).

## Middle (nearest of D1–D4 to the middle attacker, worst case per phase)
s1-back phase A: 3.02 m (D4, was D3 at 3.28 m and nobody stepping up) · s2 phase B: 1.76 m (D3) · phase C: 2.11 m (D1).
Never both second-liners away from the middle at once.

## 3 v 2 (07-risk, 3:54 -> 3:57 in V9)
O3 catches running (<= 3.3 m/s, catch -> first bounce with no hold), O2 sprints the left lane and O5 the right; O3
follows his pass, O5 dives to the dunker spot, the beaten defenders sprint back. Label "3 v 2", caption "TWO DEFENDERS
AGAINST THREE", narration "leaves two defenders against three".

## Chapter 9
"Common mistakes." voiced; silence after it measured 0.99 s (-45 dB), the first mistake starts moving on "One." (0.84 s
after "mistakes." ends). Correction labels: THE CORRECTION / WHAT SHOULD HAPPEN / A BETTER SOLUTION / THE RIGHT APPROACH /
CORRECT POSITIONING / THE CORRECTION / THE RIGHT ROTATION / HOW TO RECOVER / A BETTER SOLUTION (no "FIXED").

## Final possession (11-p3 / p3-man)
D3 stops the ball and stays with him, D5 rim first then the 5, D1 -> O1, D4 -> O2, D2 -> trailer O4, calls "I'VE GOT 1/2/4";
ends 5 v 5 man-to-man (caption "MAN-TO-MAN · EVERYONE MATCHED"). No return to the 2-3.

## Gates
validate.py 176/176 · validate_press221 144/148 (4 expected fails, mistake plays) · test-play: only the pre-existing
nocall-bad ball 19.4 m/s · ballhandling: only SHORT (pre-existing kind) · spacing: only the pre-existing inbound CROWD.
Audio: splice_edge_audit 0 remnants, mix holes filled with the bed at 2.83 / 5.39 / 9.27 / 164.59 s (mix-holes.json).
Learn RULES GATE (MASTER PROMPT v2, yavgx0 b79f6637): fixed D5 late on the reversal, frozen 3 v 2 after the pass, "5 v 5"
caption and an overlapping pin. Open (series format, unchanged scenes since V1-V8): FROZEN heuristics, chapter cards not
voiced (only ch9 asked by the owner), CHAPTER_HOLD < 0.8 s, OUTRO_REF sha of the project-folder copy (the outro here is the
E2AL-001 take line, V6 rule). NO_LOW_MAN at 4:04 = the mistake being taught (3 v 2 at the rim).
