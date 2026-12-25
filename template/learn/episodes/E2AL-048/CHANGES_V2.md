# E2AL-048 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (no new voice, 0 credits). Audited master: V1 sha256 0f62e1d8…, 10,720 frames.
Base: claude/project-thread-mgxks2 @ ea4fd0a2 (d15e600 + the shared SYS-1..7 fixes of E2AL-017 V2). The audit report folder
(`/mnt/project-files/e2a-learn-qa/E2AL-048/reports/`) was not available: findings taken from the owner's prompts.

| Id | Finding | Fix |
|---|---|---|
| C-048-1 S-3SEC | `stagger_lock` (e2al48-stag, e2al48-g2 = 10-p2): O2 5.28 s, O5 3.69 s in the lane (O2 started under the rim (0.75, 1.8), low screen S1 inside the lane) | Same fix as E2AL-022 V2 (C-022-2): S1/S2 = `P22.S1/S2` (low screen (2.78, 3.65), outside the lane; high screen up the same line), O2 starts (2.8, 1.4) and walks to (2.75, 2.3) outside, the curl enters the paint from outside under the low screen and the reset leaves it. O2 max 2.71 s, O5 0 s. Marks shift ≤ 0.3 s (the edit reads them). |
| C-048-1 S-3SEC | 04-recover (`e2al48-tl-pd`, the E2AL-022 top-lock play): O2 4.36 s under the rim | `E2AL-022/plays.py` + `learn/lib/offball.py` copied byte-for-byte from the 022 V2 branch (wyw78d 67e905fe): pin-down block outside the lane, the backdoor cutter clears out of the lane. O2 max 1.12 s. Also applies to `tl-nohelp` and `nocomm` (nocomm warn 2.87 s → 2.02 s). |
| C-048-2 S-HIGHPASS | 06-nohelp, 09-m4-bad | playkit `pass_tmax()` cap (SYS-2) from the base branch: max rendered apex 2.41 m (pass_apex.mts), 0 above 3.4 m. |
| C-048-3 SYS-7 | captions not readable in time | reading-time pass in the generator (as 017). 4 captions shortened: "QUICK STEPS · NEVER CROSS YOUR FEET", "1 · BASKET FIRST", "DENY ALL → OPEN RIM" (now from the phrase start), "NO ROUTE" (was "NO ROUTE · THE STAGGER IS DEAD", 1.3 s). 0 short captions / panels. |
| SYS-3 | caption over the action | `caption_cover.place_captions()` in the generator: 4 captions moved to the top; mistake #1 ("LOSING THE BALL") at the top and ends before the layup reaches it; mistake #6 starts 0.45 s later (the drive is under the bottom strip at first). 0 captions cover the ball / carrier. |
| SYS-11 | 'E2AL-022' in play titles | the three reused plays now say "(from Defending Off-Ball Screens)" (internal titles; not on screen). |
| SYS-6 | SRT | srt.py with the orphan-tail merge (from the 025 V2 branch): 90 cues, ≤ 42 chars × 2 lines, 1.0–7.0 s. |
| A-DROPOUT | — | deferred by the owner. |

Checks on all 17 plays: three_sec_audit 5 streaks > 3 s → 0 (max 2.74 s); validate_man 206/208 (the 2 FAILs are the taught
mistakes bd-late / bd-bigout, as in V1); test-play all pass; ball_contact 0 CONTACT; ballgrip 0; ballhandling 4 HAND
(identical to V1, accepted). Reports in `learn/qc/E2AL-048-V2/`.
Edit: duration 357.322 s and every cut identical to V1, so the V1 AAC track is muxed back by stream copy (bit-identical audio).
Render: `W=/tmp/e2al48v2/chunks CONC=4 bash learn/episodes/E2AL-048/_render.sh` (needs a silent `public/e2al048/voice.wav`
placeholder, untracked), then concat + `-map 1:a -c:a copy` from the V1 master.
