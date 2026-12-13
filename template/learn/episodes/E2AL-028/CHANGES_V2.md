# E2AL-028 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (no new voice, 0 credits). Audited master: V1 sha256 e2528eee…3ac1 (10,768 frames).
Base: claude/project-thread-mgxks2 (= malgd2 d15e600 + the shared SYS-1..7,10 pieces of the 017 thread: validate.py
3-sec + pass-apex checks, playkit pass cap, E2ALearn.tsx caption bottom 112 / sub 700 / pos top, srt.py limits).
Audit tools taken byte-for-byte from the 009 thread (e5rsyj): learn/tools/three_sec_audit.py, learn/tools/pass_apex.mts.

| Id | Finding (V1) | Fix (V2) | Result |
|---|---|---|---|
| C-028-1 S-3SEC | m-deep (01-catch, 12-m1-bad): O5 started at (-0.2, 3.35), inside the lane from t = 0 (3.50 s play time) | O5 starts outside, high side of the right block (3.25, 4.3); runs to the block at 0.55 s and seals with his centre on the block (2.72, 1.95), just outside the lane line. Entry, catch and layup keep their V1 times (marks identical). X5 still late and passive. | lane 3.50 → 1.15 s (strict audit) / 0.04 s (validate.py, drive to the rim paused) |
| C-028-1 S-3SEC | dig (08-back): O5 stayed on the middle spot after the kick-out (3.68 s) | after the kick-out O5 steps back out of the lane to (3.05, 3.0); event times unchanged | 3.68 → 1.68 s (strict) / 1.16 s |
| C-028-1 (extra) | front / m-front: post at (2.5, 2.2), inside from t = 0 (strict audit 3.58 / 3.68 s; not in the QA list) | post centre at (2.75, 2.2) (just outside the line); fronting geometry kept | 0 / 1.79 s |
| C-028-2 S-HIGHPASS | dbl-base skip O5→O4 (00-open, 11-ex8, 12-m5-good, 13-summary): 1.5 s flight, apex 4.42 m | flight capped by playkit.pass_tmax (SYS-2, 3.4 m half court): 0.968 s, rendered apex 2.82 m. The rotation keeps its V1 margin at the catch: every reaction after the skip starts 0.4 s earlier (the defence reads the passer's pivot); X3 is 1.44 m from his closeout spot at the catch (V1 1.33 m). 11-ex8 anchors 'control' / fly-by / end moved +0.3 s of play time so the slow motion keeps the V1 profile (0.23–0.41x). | 0 passes above 3.4 m (max 2.82 m) |
| C-028-3 SYS-10 | 'EVERY METRE COUNTS' caption; SRT/script 'Every metre you take away…' | caption 'EVERY METER COUNTS'; word text 'meter' in words / fit.words (same audio, same timing) → SRT; script / curve / voice-dynamics text; comments in plays.py | 0 British forms on screen or in the SRT |

QC (15 plays): validate.py 152/152 (3-sec + pass apex green in all), validate_man 167/167, three_sec_audit 0 streaks > 3.0 s
(max 2.32 s, deep, unchanged from V1), pass_apex max 2.82 m, test-play 226/227 (only the intended 'bmove' contested shot,
as V1), ball_contact 0 CONTACT/INTERCEPT, ballhandling 0, spacing 0, ballgrip 1 SNAP (dbl-base skip wind-up, same as V1).
Edit: same duration 358.972 s and the same cuts; only the dbl-base shots' remaps, the 'meter' caption and the props'
play data changed. Plays unchanged byte-for-byte: 11 of 15.
SYS-3 check (learn/tools/caption_cover.py on the V2 props): 0 captions cover the ball / ball carrier.
