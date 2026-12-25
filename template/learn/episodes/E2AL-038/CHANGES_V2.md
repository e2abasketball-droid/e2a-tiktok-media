# E2AL-038 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Audited master: V1 sha256 ebabbdd9…, 12,564 frames. Same Nathaniel take (no new voice, 0 credits); the V2 master carries the
V1 audio stream bit-for-bit (same timeline, 418.886 s, −14.9 LUFS). Base malgd2 d15e6009; shared pieces from 017 (mgxks2
ea4fd0a2: validate.py SYS-1/2, playkit pass cap, E2ALearn caption pos/bottom 112/bold sub, srt.py, caption_cover.py) and
005 (6qxd3s bfd875f6: fullcourt.lob cap 4.0 m, pass_apex_audit.mts, FreezeFrame tone 'navy').

| Id | Finding | Fix |
|---|---|---|
| C-038-1 S-3SEC | O5 up to 10.1 s in the lane after the rim run (p3 family, p1, c8, c9); O4 4.8 s after the drive in p3 | Rim runs end on the block OUTSIDE the lane ((2.85, 3.0) / (−2.85, 3.0)); p1 O5 stays out after the reverse (was (−1.8, 3.2)); p3 O4 steps back to (−0.7, 6.7) after the kick-out; c9 roller seals out to (−2.85, 4.4). Worst attacker now 2.42 s (c9), every other ≤ 1.1 s (`learn/qc/E2AL-038-V2/three_seconds_V1_vs_V2.json`). Event times unchanged; p1 keeps its V1 duration. |
| C-038-2 S-HIGHPASS | long pass O1→O2 5.05 m (arc 4.2, 18.3 m from a standstill, 1.69 s) | O1 pushes two dribbles, then a 16 m baseball pass at the full-court cap (arc 4.0, 1.19 s, 13.7 m/s); rendered apex 3.32 m. Every pass capped (playkit `pass_tmax`, opt-in `keep_catch`: the faster pass is released later so every CATCH keeps its V1 time). Rendered max apex 3.32 m over 34 passes (`pass_apex_V2.json`). |
| C-038-3 V-LABEL-COVER | 09-drag 04:41.7: "SCREEN! · DROP" and "OVER THE SCREEN" stacked over the screen | one label at a time (the X5 pin ends at "normal") |
| C-038-3 S-CONTRAST | gold FREEZE plate on the light floor | navy plate + white text + gold edge (`tone: 'navy'`, labelTop 128); caption sub line bold (shared) |
| C-038-3 S-READ | ch10 captions under the reading time | root cause: `W(k, 'The')` matched the lowercase "the" of the mistake sentence (mistakes #4 and #6 lasted 1.0 / 0.65 s); now ('The', 1). Two texts shortened. SYS-7 hold rule in the generator: 0 short captions / panels. |

## Systemic rules
| SYS | Result for 038 |
|---|---|
| SYS-1 | validate.py three seconds; for full-court plays the count runs only with the ball in the frontcourt (y < 14) at the y = 0 basket, and control starts at the offense's first hold (steal plays open with the ball in a defender's hands). 210/210 |
| SYS-2 | capped flights, validate 'pass apex' green, pass_apex_audit 0 above 4.0 m |
| SYS-3 | caption_cover.py: 0 captions cover the ball / carrier |
| SYS-4/5 | caption bottom 112, bold sub; navy freeze tag |
| SYS-6 | SRT 113 cues, 0 violations (≤ 42 chars, ≤ 2 lines, 1–7 s) |
| SYS-7 | 0 short captions / panels |

Validators: validate 210/210, validate_tr 85/85, test-play 318/320 (the two steal-pass "lane" checks, by design, same as V1),
ball_contact 0 CONTACT / 0 INTERCEPT, ballhandling 26 advisories identical to V1 (full-court push bounce counts).
