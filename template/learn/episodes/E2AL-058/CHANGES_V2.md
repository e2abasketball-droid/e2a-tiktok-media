# E2AL-058 V2 — corrections from the QA audit (owner prompts 14 Dec 2026)

Same Nathaniel take and the same final mix as V1 (the V1 master's AAC track is stream-copied: audio bit-identical).
Audited master: V1 sha256 60799d48…, 10,788 frames. Base: claude/project-thread-mgxks2 ea4fd0a2 (= malgd2 d15e600 + the
shared SYS pieces of E2AL-017 V2) + validate.py / srt.py / pass_apex.mts from E2AL-045 V2 (15s95a).

| Id | Finding | Fix |
|---|---|---|
| C-058-1 S-HIGHPASS | Long pass peaks at 5.59 m (m_depth, 09-m4-bad 04:12) | m_depth `lob arc 4.4 → 4.0` (the asked 3.6 made the 16 m pass 15.3 m/s > 14, same case as 045 m_safety). Rendered apex (learn/tools/pass_apex.mts, motion33 ballV33, full-court cap 4.0 m): V1 max 5.59 m → V2 max **3.37 m**, 0 passes above 4 m (`learn/qc/E2AL-058-V2/`). O5 still alone at the catch (claim open ≥ 2.0 m passes). 03-recover / 05-back use e2al58-behind, whose pass was 3.03 m in V1 (2.97 m in V2): no change needed. |
| C-058-2 SYS-11 | Caption cites another video by code | sub 'E2AL-010' → 'The 2-2-1 Full-Court Press'. |
| C-058-3 A-DROPOUT | Intro | Deferred by the owner. |
| C-058-4 SYS-9 | Ball and O1 walk in from the left edge at the start of shots | new `entry()` camera helper + widened `C_TRAPW_IN` / `C_TRAP_IN` / `C_DEEP_IN` (far end to y 26.4) held 0.9–1.8 s, then the shot's own framing: 02-sink, 03-jump, 03-control, 04-home, 07-stop, 09-m2/m4/m5-good, 10-replay2. New probe `learn/tools/entry_probe_learn.mts`: 11 → 2 shots (08-call, 08-zone: only O1 trailing off-ball, the ball is in frame). frame_fit_learn 1,696 → 1,401 flagged samples, no new flags. |

Regenerating the plays on the current kit (SYS-2 pass flight of ea4fd0a2) also retimed five other plays by ≤ 0.43 s; the
edit follows the marks, so cuts and duration are identical to V1 (359.61 s).

Validation: validate.py 129/129; validate_press212 77/83 (6 expected fails inside the mistake plays, 0 real, same as V1);
test-play 260/260; ballhandling 0; ballgrip 0; ball_contact 0 CONTACT / 0 INTERCEPT (6 NEAR); spacing 1 (m_recover O3-O5,
already in V1).

Delivered 14 Dec 2026 ~04:30Z: masters PR #107 (replaces V1), V2 sha256 53f36f11…a725a1 (fresh-clone verified), 10,788 frames, audio bit-identical to V1. Base check: mgxks2 holds every E2AL-058 V1 commit of e35o4e (only QC.md differs) and regenerating the V1 props there reproduces the committed V1 props exactly. Freeze at 5:34 (2-2-1 vs 2-1-2 comparison card, 3.3 s) is in V1 too.
