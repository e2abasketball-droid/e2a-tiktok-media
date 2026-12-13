# E2AL-035 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (audio stream copied from the V1 master, sha256 544fce66…; no new voice, 0 credits).
Base: e2a-tiktok-media `claude/project-thread-mgxks2` (= malgd2 d15e600 + E2AL-017 V2 systemic rules SYS-1..7,10), plus the
full-court lob cap of `claude/project-thread-6qxd3s` (fullcourt.py) and the audit tools `pass_apex.mts` / `three_sec_audit.py`
of `claude/project-thread-e5rsyj`. Cuts / duration identical to V1 (360.32 s): every shot is anchored to play marks.

| Id | Finding | Fix |
|---|---|---|
| C-035-1 P1 S-3SEC | O5 4.15 s (10-live2), 3.85 s (10-replay2), 3.67 s (09-m4-bad), 3.35 s (05-gift) | OSET / OSET_E O5 (-2.6, 3.4) → (-2.9, 3.4) (weak-side block outside the lane incl. the 0.15 m foot margin). `ctrap_base` post-up: last point (2.3, 2.3) → (2.8, 2.2) (outer block), crosses the lane without stopping and starts 0.8 s earlier (arrives and sets before the corner pass: no jerk at the catch); X3 fronts from (3.7, 1.75). m_split: duck-in 0.5 s later. gamble: O5 clears the lane after the dump pass. validate.py three-seconds check: 13 plays failing → 0 (max O5 2.60 s m_split); strict audit `three_sec_audit.py` (|x| ≤ 2.60, y ≤ 5.95, count to the first shot): max 2.71 s, 0 streaks > 3.0 s. |
| C-035-2 P2 S-HIGHPASS | 4.09–5.01 m (06-skip, 08-chase, 09-m5-*, 09-m7-bad, 10-limits) | behind skip lob arc 3.9 → 3.2; m_shooter skip 3.9 → 3.4 (13 m pass: test-play needs ≤ 14 m/s, i.e. T ≥ 0.93 s); shared `playkit.pass_tmax()` caps every flight incl. explicit `fl` (steal / pass_), and `fullcourt.lob` caps at 4.0 m. Rendered apex (`pass_apex.mts`, v33 ballV33): max 2.73 m, 0 passes above 3.4 m. The two interceptions (strap X3, ctrap X1) keep their flights (0.62 s / 0.74 s already under the cap): the steals land as narrated. |
| C-035-3 P3 S-XREF | caption sub 'E2AL-013' (00:18.2) | sub = 'The 1-3-1 Zone Defense' (SYS-11). |
| C-035-4 P4 S-READ | SYS-7 | reading-time pass in the generator (words/3.3 + 0.6 s); 5 captions shortened (18.2 s, 48.6 s, 110.7 s, 188.9 s, 190.7 s); 0 short captions / panels left. |
| C-035-4 P4 V-OUTLET-OFFSCREEN | 01-select, 05-catch, 05-support, 05-gift, 07-deflect | C_CORNER region extended from y 7.8 to y 11.4: the wing outlet and the pass back stay in frame (stills checked). |
| SYS-3 | caption over the action | `caption_cover.place_captions`: 2 captions moved to the top (21.6 s, 287.7 s). |
| SYS-10 | British spelling on screen | 'CENTRE LINE' (caption + 2 floor labels) → 'CENTER LINE'; SRT 'centre' → 'center'. |
| SYS-6 | SRT | `learn/tools/srt.py` (98 cues), one 0.79 s cue ("catch.") merged by hand → 0 violations. |

Checks (13 plays): validate.py 140/140 · validate_trap131 0 real fails (6 expected in mistake plays) · test-play 213/213 ·
ballhandling 0 · ball_contact 0 CONTACT/INTERCEPT · ballgrip 0 · pass_apex max 2.73 m.
