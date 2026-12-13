# E2AL-060 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take, no new voice (0 credits): the V1 master AAC stream is copied into V2 (bit-identical audio).
Audited master: V1 sha256 6ba6c2e9…aba0 (12,289 frames, 409.63 s). Branch from mgxks2 ea4fd0a2 (017 shared SYS fixes:
3-sec check, pass apex cap, caption cover, SRT limits).

| Id | Finding | Fix |
|---|---|---|
| C-060-1 P1 | S-3SEC: O5 3–6.5 s on the low block (22 plays fail the 3-sec check at V1) | `scramkit.SC_OFF['O5']` (2.3, 2.5) → (2.75, 2.5) (outside the lane, like playkit R_BLOCK). plays.py: `POST = SC_OFF['O5']` replaces every literal (2.3, 2.5); local spots re-placed outside the lane: pnr roll end (-2.75, 2.55), trans rim run via (2.75, 4.0), rot "steps away" (2.8, 4.6), duck-in start (2.75, 4.2), double first dribble (2.68, 2.25), counter seal (2.8, 2.95) / meet (3.05, 2.7). Defender spots shifted with the post (X1 step-overs +0.45 m, X4 front spot (2.2, 3.45), box-out route, doubles). scramkit is used only by E2AL-060 (grep). Result: three seconds 0 fails in 31 plays (validate_man 365/365). |
| C-060-2 P3 | S-HIGHPASS: front-lob O4→O5 arc 5.0 | arc 3.0. The no-help front sits 1.4 m up the ball line (was 0.75) so the lower lob clears him; X1 then turns and chases. Apex cap (SYS-2) also fixed 7 other passes (rot, g1, g2, g3, nocall, early, rescreen). double/wrongrot kick-out arc 3.2 → 2.7 (speed ≥ 6 m/s on the shorter pass). |
| C-060-3 P4 | S-PANEL: 'READ THE THREAT' panel covers the left-wing players | Shots 10–16 use `CAM_MAINP` (whole court framed right of the left panel, safe 0.33). New probe `learn/tools/frame_fit_learn.mts` (from 053 branch 6updpf) now also flags players under a live key-point panel (PANEL): shots 10–16 V1 7 shots flagged → 0. |

Checks (V2 plays): validate_man 365/365, validate_exchange 76/76, test-play 475/475, ball contact 0 (14 NEAR), ballgrip 0,
ballhandling 0, spacing 2 (the same 2 taught CROWD as V1). Duration, cuts and chapters identical to V1 (409.63 s); SRT
identical to V1 (101 cues, 0 SYS-6 violations).

Not changed (outside the audit prompts): other key-point panels in chapters 3–6 still sit over off-action left-side
players, and shots 34–40 have O1/X5 near the bottom edge / legend (frame_fit_learn reports them).

Render: silent `public/e2al060/mix.final.wav` placeholder (gitignored), `W=/tmp/e2al60v2/chunks CONC=4 bash _render.sh`,
then concat + V1 AAC stream copy.
