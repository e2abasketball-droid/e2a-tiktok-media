# E2AL-030 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same final mix (V1 master audio, stream-copied: no new voice, no re-mix). Audited master: V1 sha256 9e8b9f93…, 12,545 frames. Base: claude/project-thread-mgxks2 (shared SYS fixes from the 017 thread, on malgd2 d15e600). Duration unchanged (418.202 s).

| Id | Finding | Fix |
|---|---|---|
| C-030-1 | S-3SEC in the bad example 14-2a (05:37, "WRONG ANGLE"): O4 5.86 s still at (−1.6, 3.35) | `m_angle`: O4 starts outside the lane, jogs into the badly angled spot (−1.85, 3.35) late (set at 2.4 s, 0.6 s before the go; V1 1.9 s and in the lane from 0 s) and steps out of the lane at 3.8 s, after X2 has slid past. Lane time 2.62 s (validator). Same teaching: no contact, X2 slides past. Go / cut / catch times unchanged. |
| SYS-1 (all plays) | The new validator check (centre within 0.15 m of the lane: \|x\| ≤ 2.60) failed all 14 plays: screen 1 was set ON the lane line (−2.6, 2.45) and O4 started in the lane (−1.75, 3.55) | Screen 1 at (−2.7, 2.45) (0.1 m outside the line, inner foot outside the paint) and O4 starts at (−2.75, 3.3); m-early starts O4 above the route (−2.7, 4.3). 14/14 plays green; max O4 2.62 s (m-angle), O5 2.06 s (pnr). |
| C-030-2 / SYS-2 | S-HIGHPASS 3.2–3.5 m (07-r3, 10-fade, 12-slip, 14-5b, 14-6b) | Shared pass cap (playkit, 017 branch) + this branch: `offball.lead_pass` now solves the release with the capped flight (else the catch came early: toplock 2.7 m to the take-off without a dribble); fade skip pass explicit arc 3.4 m with the release moved later (catch still on O2's arrival). Validator 'pass apex' green on 14/14. |
| C-030-3 | 11 px labels in the 2D summary 07-sum | Shared E2ALearn MiniCourt numbers ≥ 18 px (017 branch). |
| SYS-3 | captions over the action | caption_cover: 10 captions moved to the top (90.2, 99.7, 123.3, 130.5, 175.6, 198.8, 202.6, 252.6, 271.5, 274.9 s), 0 left covering. |
| SYS-4/5 | legend vs caption, contrast | shared (caption bottom 112, sub-line 700). |
| SYS-6 | SRT | regenerated with learn/tools/srt.py (≤ 42 chars × 2, 1–7 s cues). |
| SYS-7 | reading time | generator pass (words/3.3 + 0.6 s); one caption shortened ("HELP STEPS UP · ROLLER OPEN"). 0 short captions / panels. |
| SYS-10/11 | US spelling, cite by title | 0 British forms on screen, no references to other videos. |
| V-SILENCE | — | No action (owner). |

Checks on the 14 plays: validate.py 150/150, validate_man 226/226, ballhandling 0, ball_contact 0 CONTACT, ballgrip 0, test-play 237/238 (only m-moving = the taught illegal screen), spacing CLOSE only in the mistake clips m-close / m-early (as in V1).
Known minor: a top caption can hide a small floor tag behind it (e.g. 06 at 124 s), as in the other V2s.
