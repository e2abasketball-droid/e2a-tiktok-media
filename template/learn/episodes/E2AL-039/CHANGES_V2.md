# E2AL-039 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (audio stream copied from the V1 master, sha256 5f875132…). Same cuts, chapters and
duration (361.97 s): every pass/shot time that the edit anchors to is unchanged except the capped skip-pass catches.
Base: claude/project-thread-mgxks2 ea4fd0a2 (= malgd2 d15e600 + the shared SYS pieces of the E2AL-017 V2 thread).

| Id | Finding (V1) | Fix |
|---|---|---|
| C-039-1 S-3SEC | O3 high post (1.2, 4.9) inside the lane in every overload play (up to 7.4 s game time / 7.9 s on screen); o32 / o131 O3 at (0, 5.3) / (0, 4.55); O5 on the lane line in dyn (2.45, 1.15), tight (-1.7, 1.35) and lane (2.6, 2.5); dyn flash ended at (-0.65, 5.05) | `HP = (1.45, 6.05)` (above the FT line); o32 / o131 O3 start at (0, 6.05); O5 to (2.85, 1.15) / (-2.85, 1.35) / (2.85, 2.45); flash ends at (-0.65, 6.05). o32 dive waits outside the lane (starts t2 + 0.95 instead of + 0.25): 2.69 s until the layup, 2.05 s until the gather. Knock-on spacing: W23_SHIFT X1 (1.0, 6.85), static X1 (0.85, 6.8), dyn X1 helps at (-0.45, 5.15), rev X2 (0.6, 7.1), pen O3 relocates over the top of X1. Pass times unchanged. validate.py three-seconds check: 12 FAIL -> 0; three_sec_audit.py 0 streaks > 3.0 s (max 2.69); screen time per shot (learn/tools/screen3s.py) 47 shots > 2.8 s -> 0. 04-rule still now frozen at the gather. |
| C-039-2 S-HIGHPASS | rev / drive skip 1.46 s (apex 4.86 m), trap skip 1.32 s (4.38 m) | SYS-2 cap in playkit (already on the base branch): flights 0.97 s, rendered apex (pass_apex.mts, V3.3 ballV33) max 2.73 m, 0 above 3.4 m. o32 dive pass 0.95 -> 0.73 s (author arc 2.9). |
| C-039-3 V-LABEL-COVER | 01-choose, 08-a2, 10-p1-ana: pins overlapping each other for ~0.3 s; LAYUP pin over the rim | `ps()` hold -0.15 s: a pin ends before the next one starts, keeping >= 1.2 s on screen; LAYUP pin removed. No pin overlap left in those shots (remaining overlaps are intentional simultaneous pins on different players). |
| C-039-3 S-CONTRAST / S-READ | SYS-5 / SYS-7 | Shared E2ALearn.tsx (bold sub-line, caption bottom 112) + reading-time pass in the generator; "DON'T PICK UP THE DRIBBLE · DON'T LOB IT" -> "KEEP THE DRIBBLE · NO LOB". SYS-3: caption_cover.py moved one caption to the top (161.2 s). |

Audits (template/learn/qc/E2AL-039-V2/): validate 228/228, test-play 267/267, validate_zscreen 15/15, ballhandling 0,
ball_contact 0 CONTACT/INTERCEPT (9 NEAR), ballgrip 0, pass_apex max 2.73 m, restricted_area_dwell 0 > 3.0 s.
Master V2 sha256 92472274bb6a…, 10,860 frames, -14.3 LUFS, TP -1.6 (audio MD5 identical to V1).
Not changed: playkit HIGH_POST / ELBOW spots (039 does not use them).
