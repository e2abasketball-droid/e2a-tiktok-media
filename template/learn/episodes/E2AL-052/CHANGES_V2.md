# E2AL-052 V2 — audit corrections (13 Dec 2026)

Base: claude/project-thread-mgxks2 ea4fd0a2 (shared SYS fixes from the 017 thread: playkit pass cap, validate.py
3-sec + apex, caption_cover, SYS-7). Same voice take and same V1 audio (stream copy), same cuts and duration (359.692 s).

| Item | Fix | Check |
|---|---|---|
| C-052-1 P1 three seconds | `rebound.py` FOUR_IN['O5'] (2.15, 2.55) → (2.75, 2.55) (outside the lane, as playkit R_BLOCK). Only E2AL-052 imports rebound.py. Four crash targets nudged so O5's crash does not cross X5's box-out step (recog, m-weak, g2, secure); late post defender (2.75,1.95) → (2.95,1.9); leak putback: O5 clears the paint during the long putback run. | validate.py 332/332 (3 s: 6 plays red → 0, max 1.74 s); validate_man 363/365 (leak = the taught mistake, as V1); ball contact 0 |
| C-052-2 P3 high pass 10-g3 | covered by the SYS-2 pass cap in playkit | apex check pass |
| C-052-3 P3 A-DROPOUT intro | deferred by the owner | — |
| C-052-4 P4 outlets off screen | paint cams framed to y 9.3; low cam bottom band 0.22; new CAM_RUN / CAM_RUNP / CAM_GAMER (court to y 12.4, bottom band 0.23) for 06-leak, 08-outlet, 08-attack, the leak/long/outlet mistakes and the four games | learn/tools/frame_fit_learn.mts (from the 053 thread): V1 475 flagged frames in 16 shots → V2 0 (every frame) |

The box-out that is taught does not change: X5 still has to find O5 and take him out.
