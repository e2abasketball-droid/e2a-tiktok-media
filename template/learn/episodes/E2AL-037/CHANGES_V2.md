# E2AL-037 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take (no new voice, 0 credits). Audited master: V1 sha256 7d27694c… (9001 frames). Base: claude/project-thread-mgxks2
(malgd2 d15e600 + the shared SYS pieces of E2AL-017 V2). Duration and chapters unchanged (300.04 s).

| Id | Finding | Fix |
|---|---|---|
| C-037-1 S-3SEC (P1) | Shooter O2 waited under the rim (`elevator.UNDER`) while the screeners walked in: 3.38–6.96 s in the restricted area in all 16 plays (horns 6.96, game3 4.88, anticip 3.96, decoy 3.74, others 3.78) | `elevator.py`: new `START = (-2.85, 1.25)` (left block, outside the lane) is O2's start; X2 starts at (-2.2, 1.7). `plays.py setup()`: O2 waits outside, the sell (jog to `SELL = (0.0, 1.4)`, under the rim) starts 0.6 s before the doors are set as in V1, then plant + sprint out. Decoy: faster baseline run started at 2.45 s, stops under the rim and comes straight back up. m-speed (no set-up mistake): no sell, straight up from the block. anticip/horns: X2 follows the sell. Result: max 2.72 s (decoy), 2.70 (anticip), 2.68 (horns), 2.52 (the rest), 1.18 (m-speed): **16/16 green**. Marks (sell/go/through/catch) within ±0.15 s of V1, so voice anchors and edit stay valid. `UNDER` kept; only E2AL-037 imports elevator.py. |
| C-037-1 | Narration line 5 still says "starts under the rim" (voice not regenerated) | Caption changed to "THE SHOOTER STARTS LOW, OUTSIDE THE LANE". |
| C-037-2 S-CONTRAST (SYS-5) | — | Shared E2ALearn caption sub-line 700 (from 017 V2). |
| C-037-2 S-READ (SYS-7) | short captions / panel | Reading-time pass in the generator (words/3.3 + 0.6 s). Shortened: "DEFENDER CANNOT HELP", "1 · SCREEN FIRST · SHOOTER WAITS" (2 captions merged), "SELL · TIGHT ANGLE THROUGH THE GAP", "NO SHOT? SCREENER FOLLOWS THE BALL", panel item "All the way around" (shown from "has"). 0 short captions / panels. |
| SYS-3 | — | `caption_cover.place_captions`: 2 captions moved to the top (72.3 s, 86.7 s). |
| V-SILENCE | — | No action (owner). |

Validation (V2 plays): validate.py 169/169 (3-sec + pass apex included), validate_man 225/225 (V1: 209/225), validate_elevator 10/10 closings
legal (time and distance 1.91–2.11 m; m-moving = taught illegal), test-play 263/264 (only the taught m-moving screen, same as V1),
ball_contact 0 CONTACT (5 NEAR, same as V1), ballgrip 0, ballhandling 0.
