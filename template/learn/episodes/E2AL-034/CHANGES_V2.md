# E2AL-034 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take (no new voice, 0 credits). Audited master: V1 sha256 0fe472c4…, 10,479 frames. V2 keeps the V1 audio
stream bit-identical (stream copy from the V1 master: −14.5 LUFS, TP −2.7 dBTP) because the duration (349.322 s) and every
word anchor are unchanged. Base: claude/project-thread-mgxks2 (malgd2 d15e600 + the shared SYS fixes of the 017 thread).

| Id | Finding | Fix |
|---|---|---|
| C-034-1 S-3SEC | 11-g3 05:20.4: O5 3.23 s in the lane (y 4.45–5.72) | `extra_pass()` (g3, also shown in 09-g3): after the kick to O4 the short roller lifts out of the lane to (−1.5, 6.3) (0.45 s after the pass). Strict lane time (no pauses) 3.2 → 2.08 s. No event time changes. |
| C-034-1 S-3SEC | 08-crowd 03:30.6: O4 3.19 s (y 1.54–2.05) | `crowd()`: the crowding is shown, then O4 (c + 0.7) and O3 (c + 1.0) step back out of the lane. Validator 4.06 s FAIL → PASS; strict lane time O4 2.50 s. The wrong-way teaching point (two drifters, help already there) is still on screen at the "stuck" mark. |
| C-034-2 S-HIGHPASS | 3.6–3.9 m in 01-r3, 07-r3, 08-corners, 10-1a, 11-g2 | Shared `playkit.pass_tmax()` cap (SYS-2): the overhead flights of r3, hedge, m1 and g2 are shortened (e.g. r3 kick 1.34 → 0.78 s). The edit is anchored to the play marks, so the clips follow. validate.py 'pass apex' passes on all 24 plays. |
| C-034-3 S-CONTRAST | 6 findings | Shared SYS-5 (caption sub-line 700). No colour changes. |
| C-034-3 S-READ | short captions | SYS-7 pass added to the generator; 5 captions shortened: WHY THERE?, RETREAT · STRETCH THE TRAP, CREATE AN ANGLE, BEAT THE TRAP, WATCH THE LOW MAN · THEN THE WEAK-SIDE HELPER. 0 short captions / panels. |
| C-034-3 V-OUTLET-OFFSCREEN | 11-g1-replay (one instant) | Re-rendered. Projection with the shot camera: all 10 players and the ball stay inside ±0.93 of the frame for the whole replay. |

## Systemic rules applied
SYS-1 validate.py 3-second check (24/24 pass) · SYS-2 pass cap · SYS-3 caption_cover (0 captions cover the ball / carrier)
· SYS-4 caption bottom 112 · SYS-5 bold sub-line · SYS-6 SRT 87 cues, 0 violations · SYS-7 reading time · SYS-10 0 British
forms · SYS-11 no other video cited.

## Checks
validate_man 324/324 · test-play: the same 13 generic FAILs as V1 (pre-existing, unchanged values) · ball_contact 0 CONTACT /
INTERCEPT (2 NEAR) · ballhandling 0 · ballgrip 0 (changed plays).
