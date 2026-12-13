# E2AL-022 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (decoded from the V1 master, same 355.83 s): no new voice, no credits.
Audited master: V1 sha256 feae7039…. Base: claude/project-thread-mgxks2 ea4fd0a2 (shared SYS rules from E2AL-017 V2) on malgd2 d15e600.

| Id | Finding | Fix |
|---|---|---|
| C-022-1 P1 | 3 s: bigs in the lane up to 6.4 s (baseline screen, `e2al22-switch` / `-noswitch`) | O4 and O5 wait OUTSIDE the lane (short corners (±2.95, 1.6)); O5 runs in later (`BL_RUN` 0.55) and leaves the screen at 2.55 s (switch: runs out of the lane to (2.95, 2.15); no-switch: slips at 2.75 s to (1.0, 3.6) and shoots, the shot gesture is the art. 26 exception); the cut ends outside the lane (-2.95, 2.05). Lane max: switch O5 2.56 s, O4 1.30 s; no-switch O5 2.54 s. The screen is set 0.43 s later than V1 (2.07 s): the edit follows the play marks, voice anchors unchanged. |
| C-022-2 P1 | 3 s: low stagger screener O5 up to 8.0 s (`e2al22-stagger`, also 13-summary) | Low screen moved out of the lane in the same direction: S1 at(3.45, -0.3) = (2.78, 3.65); S2 moved up the same line to at(5.3, 0.15) so the screens keep ~1.9 m; catch spot at(7.6, 0); X4's show spot at(0.9, 0.1, S2) (out of the O1→O2 lane). O2 starts on the block outside the lane. X2 still rubs both screens (stagger1_hit / stagger2_hit). Lane max: O2 2.30 s, O5 0.68 s. |
| validator (SYS-1) | the shared check also flagged every pindown (O2 2.86–2.88 s, starts on the block inside the lane) and the good top-lock (O2 4.38 s after the backdoor) | Pindown start BLOCK (2.0, 2.0) → (2.75, 1.85), sell to (2.1, 1.45): 2.04 s. Top-lock: after the backdoor is taken away O2 clears out to (-2.95, 0.95): 1.10 s. |
| C-022-3 P2 | pass apex 4.2 m (09-gap / 09-closeout, fade), 3.29 m (12-m6-bad, toplock-bad) | Shared playkit cap (SYS-2) + `offball.lead_pass` now solves the release with the SAME capped flight (before: the cap shortened the flight after the release was solved, so the catch came early and the toplock-bad 'open' claim failed). Fade overhead apex 3.20 m (author arc 3.2), toplock-bad 3.10 m (arc 3.1). Toplock-bad layup catch re-solved (fin (0.4, 1.5), 2.45 m): catch→take-off ≤ 2.4 m, accel ≤ 22. |
| P3 13-summary | dimmed loop with O5 6.7 s in the lane | fixed by C-022-2 (same stagger play) |
| P3 A-DROPOUT | — | DEFERRED by the owner (remind later) |
| C-022-4 SYS-9 | V-OUTLET-OFFSCREEN: O1 / weak-side cut at the edge | Baseline camera region up to y 7.6 (06-switch, 06-switch-gs, 12-m4-*: O1 now in frame). The remaining weak-side O3 outside the CAM_C close-ups (04-chase, 05-under, 08-curl, 10-stagger) is the intended detail framing of the screen; not changed. |
| SYS-3/4/5 | caption over the action / legend / contrast | caption_cover in the generator (1 caption moved to the top: 215.0 s); caption bottom 112 and bold sub-line come from the shared E2ALearn.tsx |
| SYS-6 | SRT | `_srt.py` (shared srt.py + merge of < 1.0 s one-word cues): 89 cues, 0 violations |
| SYS-7 | reading time | generator rule (words/3.3 + 0.6 s): 'THE BALL IS SAFE' held to 3.33 s, 'Go under when' panel to 5.65 s; 0 short items |
| SYS-10 | US spelling | 0 British forms on screen / SRT (plays.py comment fixed) |
| V-SILENCE | — | no action (owner 13 Dec) |

Checks on the 15 plays: validate.py 157/157 (3 s + pass apex included), test-play 211/211, validate_man 202/204 (the two
taught mistakes: curl-bad X2 loses the curl, noswitch nobody has the screener), ball_contact 0 CONTACT/INTERCEPT (2 NEAR),
ballgrip 0, ballhandling 0. Per-play values: V2/three_seconds_and_pass_apex_V2.json in the output folder.
