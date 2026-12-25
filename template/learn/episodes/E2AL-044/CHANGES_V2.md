# E2AL-044 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take (no new voice): the V1 master's AAC stream is copied into V2 (bit-identical audio). Duration 405.98 s and
every cut identical to V1 (only the 11-g3r game/replay split moves 0.5 s, inside the same voice line). Audited master: V1 sha256 aa64dca0…

| Id | Finding | Fix |
|---|---|---|
| C-044-1 P1 | S-3SEC O5 roller waits at (-0.45…-0.55, 4.35) in the lane: 11-g2 4.88 s; P2 09-7b/7a/5b/2b, 11-g2r | `plays.py` only (spaindef.py untouched). Covered roll clears before 3 s: left short corner (-2.8, 2.7) in `swback`, `swall`/`g2`, `delay` (the switched defender X2 / X5 goes with him); right short corner in `slip`; free-throw line in `lowman`/`fly` (the left short corner is X4's closeout lane and O4's baseline drive); `blitz` short roller steps above the FT line once the ball is out; `front` post-up set on the block OUTSIDE the lane (-2.75, 3.15), X2 fronts him there; `delay` O2 waits outside the lane before his late back screen. Pass and back screen unchanged. |
| C-044-2 P2 | S-HIGHPASS 4.48 m (skip O1→O4 arc 3.6, corner pass) | Shared playkit apex cap (SYS-2, from E2AL-017 V2): skip apex 4.48 → 2.73 m, corner pass 2.45 m. The capped skip flies 0.57 s faster, so it is released 3.35 → 3.85 s: catch 4.82 s (V1 4.89) and X4's closeout / flying closeout keep their V1 timing. `fly`: the shot fake ends 0.02 s before the dribble (else V3.3 kept the ball in the hands for the whole drive). |
| C-044-3 P3 | A-DROPOUT "side:" f390 | DEFERRED by the owner (to be reminded). |
| C-044-4 | X2 hidden behind O5 after the switch (05-front, 09-2b, 09-5b) | Cameras yawed 14° (`CAM_MAIN_Y`, `CAM_PAINT_Y`, SYS-9). |
| C-044-4 | Pull-up arc leaves the frame at the top (03-limit) | `CAM_SHOT`: rim + 4.8 m-high box in frame, kept right of the name card. |
| C-044-4 | Captions of unnarrated repetitions (SYS-7) | Reading-time pass (words/3.3 + 0.6 s) + SYS-3 caption_cover as E2AL-017 V2; 14 captions shortened or shown 0.15–0.4 s earlier; X-out panel 2nd item on "low man"; mistake #6 framed with CAM_MAIN (the caption covered the action at bottom and top). |

## Checks (template/learn/qc/E2AL-044-V2/)
- validate.py 223/223 (three seconds 0 fails; pass apex ok) — V1 plays: 9 three-second fails.
- three_sec_audit.py: 0 streaks > 3.0 s (V1 plays: 8). Warn 2.88 s in swback-mm / g4 = catch + layup gather (legal; validate.py pauses the count during the gesture).
  Tool fix: a streak still open at the shot now ends at the shot (it closed at the next waypoint after the shot: false FAILs).
- pass_apex.mts: max 2.73 m, 0 above 3.4 m (V1: 4.48 m, 4 above).
- validate_man 322/324 (the 2 taught mistakes, as V1), test-play 318/318, ball_contact 0 CONTACT/INTERCEPT, ballhandling 0,
  ballgrip 3 SNAP (same 3 as V1).
