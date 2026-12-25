# E2AL-051 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same final mix as V1: the V1 master's AAC track is stream-copied (audio bit-identical, no credits).
Audited master: V1 sha256 `cfd31287…`, 10,136 frames. Base: `claude/project-thread-mgxks2` ea4fd0a2 (= malgd2 d15e600 + the
shared SYS pieces of E2AL-017 V2) + validate.py / srt.py / pass_apex.mts from E2AL-025 V2 (wh260s) + three_sec_audit.py from
E2AL-033 V2 (8ctaeq). Cuts and duration identical to V1 (337.86 s, 61 shots at the same times).

| Id | Finding | Fix |
|---|---|---|
| C-051-1 S-3SEC (P1) | O5 in the lane at game pace (09-g2-live 7.66 s, 09-g2-an, 10-summary, 05-hilo, 05-score, 08-m03-bad, 03-draw, 05-trip) | `HP = (0.15, 6.05)` (was 5.35, inside the lane; base of BASE and CBSET). Seal path `[(1.9, 4.95), (2.65, 3.6), (2.8, 2.6)]` (was `(2.45, 2.75)`, on the line). `top` O5 starts (-0.6, 6.05) and slides to (0.5, 6.05) (open ≥ 1.8 m). `hp` O5 starts (-1.6, 6.6) and flashes to (0.2, 6.05); X1 sits at (0.6, 6.75) in the forced entry and waits at (1.05, 7.75) on the good reads; X4 steps up to (0.15, 3.85) on the low read. `cb-hilo` flash ends (0.9, 6.05), weak block x -2.8. After the drop-off pass O1 steps back above the free-throw line (gap-drop, g1). The high-low still reads the same. 10-summary is fixed by the same plays. |
| C-051-2 S-HIGHPASS (P2) | Skip passes 4.11–4.16 m | `ov-skip` / `g3` skip `arc 3.7 → 3.3`; the other overhead passes are capped by the shared SYS-2 playkit cap. Rendered apex (learn/tools/pass_apex.mts, motion33): V1 max 4.16 m (4 passes > 3.4 m) → V2 max **2.65 m** (0 > 3.4 m). |
| C-051-3 S-XREF (SYS-11) | Captions citing other episodes by code (and the wrong codes) | Intro sub-line `not the 3-2 zone · not the 1-2-2 full-court press` (shown from "half-court" so it can be read: SYS-7); diagram label `THE 3-2 ZONE`. |
| SYS-7 / SYS-3 | reading time, caption over the action | Same generator blocks as 017/025 V2. 'FILL THE CORNER: THE WING RUNS' (one token shorter). 0 short captions/panels left; 2 captions moved to the top (16.1 s, 41.9 s) so they do not cover the ball. |
| SYS-6 | SRT | Regenerated with the shared srt.py (orphan-tail rule): 98 cues. |

High-post markers in the edit (intro stars, "HIGH POST" star, space circles) moved to y 6.05 to match the new spot.

Validation: validate.py 235/235 (3-sec check green on all 22 e2al51-* plays); three_sec_audit 16 streaks > 3.0 s → **0**;
test-play 405/405; ball_contact 0 CONTACT / 0 INTERCEPT (8 NEAR); ballgrip 0; ballhandling 0; spacing 12 notes (V1 13, same
kind). QC files: `learn/qc/E2AL-051-V2/`.

Deferred by the owner: A-DROPOUT items.
