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

Pending: systemic rules SYS-1..SYS-10 (S-PANEL → SYS-4, S-SRT → SYS-6, other S-READ → SYS-7).
