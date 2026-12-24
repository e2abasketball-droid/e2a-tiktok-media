# E2AL-017 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take (no new voice). Audited master: V1 sha256 921354ab…

| Id | Finding | Fix |
|---|---|---|
| C-017-1 | S-3SEC: O3 3.04 s (01-gives) / 3.08 s (10-game) in the lane at (±1.0, 4.15) after the drive | `drive_reads` (variant `extra`): the driver clears the lane right after the kick (`run` to (∓3.0, 4.4)). Lane time 3.08 → 2.70 s in `e2al17-game` and `e2al17-drv-extra`; other 11 plays byte-identical. test-play 189/190 (only the intended drv-force contested shot), validate_man 20/20, ballhandling 0, spacing 0, ball_contact 0 CONTACT, ballgrip 0. |
| C-017-2 S-READ | 04-replay 02:15.2 (8 words in 0.91 s), 05-fill 02:37.0 (6 in 0.90 s) | Root cause: `W(k, 'The', 1)` matched the lowercase "the" (norm() is case-insensitive), so the second caption started one phrase early. Now `W(k, 'The', 2)` = the real second sentence: 1st captions 2.72 s and 1.62 s. |
| C-017-2 S-READ | 05-cut 02:29.7 (6 words in 1.04 s) | Caption starts with "the defender" (149.12 s) instead of "jumps": 1.68 s. |
| C-017-2 | 15 px labels in 02-cmp diagram (01:19.0) | Shared `E2ALearn.tsx` MiniCourt player numbers: `max(18 px, r·1.15)`. |
| C-017-2 S-CONTRAST | 02-cmp 01:21.0 and 12-sum 06:46.7 | Checked on stills: the low-contrast elements are the dimmed 3D court / legend / chapter tag under the navy overlay (decorative, intended). No change. |
| V-SILENCE | — | No action (owner 13 Dec: silence rule does not apply to Learn). |

## Systemic rules (00_SISTEMICOS.md v1, 13 Dec) applied in this branch
| SYS | Where | Result for 017 |
|---|---|---|
| SYS-1 three seconds | `learn/lib/validate.py` check 'three seconds (FIBA art. 26)' (|x| ≤ 2.60, y ≤ 5.95, ball control window, shot gesture / own drive pause, FAIL > 2.8 s); baseline `learn/qc/three_seconds_baseline.json` (1,236 plays at d15e600, 017 on its V1 plays: 630 fail) | V1: m-early O2 3.48 s (MISTAKE "cut too early" waiting at (2.5, 1.15)) → clears to (3.0, 1.2): 0 fails in 13 plays. playkit HIGH_POST/ELBOW spots NOT changed here (017 does not use them; zone episodes' threads own that change). |
| SYS-2 pass apex | `playkit.pass_tmax()` caps every flight (also explicit `fl`) and clear_lanes lobs; validate.py check 'pass apex' | 017 plays byte-identical (no pass above the cap). |
| SYS-3 caption covers action | E2ALearn caption `pos: 'top'` (additive); `learn/tools/caption_cover.py` (projection with the shot camera) called by the generator: bottom → top, else the generator fails | 0 captions cover the ball / carrier. |
| SYS-4 legend vs caption | caption `bottom: 112` (legend unchanged) | applied |
| SYS-5 contrast | caption sub-line `700 22px`, same red | applied |
| SYS-6 SRT | `learn/tools/srt.py`: lines ≤ 42 chars (2 max), cues ≤ 7.0 s, ≥ 1.0 s | 92 cues, 0 violations |
| SYS-7 reading time | generator: caption/point need words/3.3 + 0.6 s, held to the next caption / chapter; 13 captions shortened (e.g. "CUT ON THE PASS, NOT BEFORE"); unspoken 3rd bullet of "The plan" (0.4 s) removed; 2 bullets shown 0.2–0.7 s earlier | 0 short captions / panels |
| SYS-8 | QA instrumentation only | n/a |
| SYS-9 outlet | no outlet shot in 017 | n/a |
| SYS-10 US spelling | 017 sources + E2ALearn.tsx comment | 0 British forms on screen (were 0 already); comments fixed |
| SYS-11 cite by title | no reference to other videos in 017 | n/a |
