# E2AL-029 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (decoded from the V1 master, sha256 cd146f65…; no new voice). Same duration 355.84 s,
same cuts. Base: claude/project-thread-mgxks2 @ ea4fd0a2 (= malgd2 d15e600 + shared SYS pieces from the E2AL-017 thread).

| Id | Finding | Fix |
|---|---|---|
| C-029-1 | S-HIGHPASS 5.46 m (07-screen, base131) and 4.23 m (10-skip / 11-ato, ovl23) | Shared playkit flight cap (SYS-2) + arc lowered: ovl23 3.5 → 3.2 (apex 3.20 m); base131 3.6 → 3.35 (apex 3.35 m: with 3.2 the 13.2 m skip flies at 15 m/s, over test-play's 14 m/s; 3.35 = 13.9 m/s). Pass t0 unchanged; open claims still hold (corner 5.56 m, wing 4.37 m). |
| C-029-2 | S-3SEC in the "bad" example 12-m4-bad (wrong): O5 5.98 s in the lane | O5 starts his baseline run at 1.2 s (was 0.1), sets with a run, screen off at tp+1.2 (was +1.4), then steps out to (3.1, 0.95): 2.64 s. Still screens the wrong defender (X5), X4 closes out freely. |
| C-029-3 | ovl23: O5 in the lane 6.10 s (validator) / 3.22 s (audit) | O5 starts at the right elbow (2.75, 6.05) above the FT line (was (1.6, 4.9), inside the lane from t = 0); same route under X1: 2.38 s. |
| SYS-1 (validator) | delay32: O5 4.22 s (starts in the lane, clears to (-2.3, 0.95) still inside) | Starts at (2.9, 0.75) outside the lane, runs to the screen at 1.15 s, screen off tp+1.45 (was +1.7), clears with a run to (-3.0, 0.9): 2.68 s. Screen still SET before the pass, layup still open (1.57 m). |
| SYS-3 | captions over the action | caption_cover.py in the generator: 3 captions moved to the top (43.6, 270.6, 278.3 s). Episode rule: a top caption waits until the big MISTAKE / CORRECT EXECUTION stamp has shrunk (it sat under the stamp). |
| SYS-4/5 | legend vs caption, contrast | shared E2ALearn.tsx (caption bottom 112, sub-line 700) |
| SYS-6 | SRT | srt.py: 83 cues, 0 lines > 42 chars, 0 cues > 7 s or < 1 s |
| SYS-7 | reading time | generator pass; "THE BOTTOM LINE PROTECTS THE PAINT" → "BOTTOM LINE PROTECTS THE PAINT"; 0 short captions |
| SYS-10/11 | spelling / citations | 0 British forms on screen or in SRT; no citation of other videos |
| V-SILENCE | — | no action (owner) |

Checks: validate.py 177/177 (three seconds + pass apex green in all 14 plays), validate_zscreen 74/74 (6 expected = taught
mistakes), test-play 241/242 (only the taught moving screen), ballhandling 0, ball_contact 0 CONTACT/INTERCEPT (2 NEAR,
same as V1), ballgrip 0. e2al4-drop-good (chapter 2 reference) unchanged.
