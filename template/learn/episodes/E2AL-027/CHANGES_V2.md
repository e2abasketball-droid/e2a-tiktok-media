# E2AL-027 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (no new voice, no credits). Audited master: V1 sha256 a2385fad…dac6.
Base: claude/project-thread-mgxks2 (E2AL-017 V2 = malgd2 d15e600 + the shared SYS pieces), so the systemic rules are
identical to 017: validate.py 3-sec + pass-apex checks, playkit pass cap, caption_cover, caption bottom 112 / pos top,
sub-line 700, srt.py limits. The QA folder /mnt/project-files/e2a-learn-qa/E2AL-027/ did not exist: worked from the
brief's prompts.

| Id | Finding | Fix |
|---|---|---|
| C-027-1 S-HIGHPASS | V1 rendered apex (pass_apex.mts, motion33 ballV33): fade O1→O2 4.26 m, backdoor O1→O2 3.62 m | Episode-local `capped()`: natural flight shortened to the SYS-2 cap, the CATCH time is kept and the release moves later (fade 2.31→2.83 s, backdoor 2.89→3.22 s). Rendered apex: fade 2.71 m, backdoor 2.70 m (all 11 passes ≤ 2.71 m). Backdoor author arc 3.9 → 3.4 (not 3.0: with 3.0–3.2 the flatter ball drops through X3's hands at 2.07 m = ball_contact INTERCEPT; 3.4 = NEAR, over him). Shooter still catches feet set (same catch marks → same edit anchors). |
| C-027-2 S-3SEC | O2 3.10 s in the lane at the start of `double` | Shorter sell (to x −0.25, was −0.4; still 0.55 m from his start) and the cut starts as the wall is set (+0.05 s, was +0.35 s): 2.76 s. Screens, screeners and defenders' rules unchanged; later marks move 0.29–0.34 s earlier (the edit is mark-anchored). |
| C-027-3 V-OUTLET-OFFSCREEN | — | Not changed (only "if re-rendered"; no SYS-9 rule available). |
| Edit bug (found in V2 check) | mistake #2: `W(44, 'Screen')` matched "Poor **screen** angles" → bad clip 0.3 s, correction shown 6 s before "Screen his body" | Correction word = its capitalized occurrence (same bug class as 017 C-017-2). Bad clip 293.0–299.2 s, correction from 299.2 s. |
| SYS-3 | — | place_captions: 10 captions moved to the top, 0 cover the ball / carrier |
| SYS-7 | "THE WING IS GONE" 1.48 s < 1.81 s | → "WING DENIED"; 0 short captions / panels |
| SYS-6 | SRT | srt.py (≤ 42 chars × 2, 1.0–7.0 s): 89 cues |
| SYS-10 | British spelling | 0 on screen; play title "defence" → "defense" |
| V-SILENCE | — | No action (owner). |

Validation (learn/qc/E2AL-027-V2/): validate_man 190/190, validate 148/148 (3-sec + apex), ball_contact 0 CONTACT /
0 INTERCEPT (10 NEAR), ballhandling 0, ballgrip 0 (changed plays), three_sec_audit 0 streaks > 2.8 s (V1: double 3.11 s),
pass_apex max 2.71 m (V1 4.26 m). test-play: bd 14/16 (acc 22.2 + lane 0.45 m, both already failing in V1), double 16/17
(open 1.60 m vs 1.8 generic; V1 1.54 m).
`learn/tools/three_sec_audit.py`: a streak closed by the first shot now ends at the shot (sparse tracks gave 3.9 s artefacts).
