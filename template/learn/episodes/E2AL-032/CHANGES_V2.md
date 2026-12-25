# E2AL-032 V2 — corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and the same V1 mix (no new voice, 0 credits). Audited master: V1 sha256 189160ce…, 10,580 frames.
Base: claude/project-thread-mgxks2 @ ea4fd0a2 (d15e600 + the shared SYS-1..7 fixes of E2AL-017 V2). The audit report folder
(`/mnt/project-files/e2a-learn-qa/E2AL-032/reports/`) was not available: findings taken from the owner's prompts.

| Id | Finding | Fix |
|---|---|---|
| C-032-1 S-3SEC | `game3` (10-g3 05:28.1 and 07-6): O5 flashes to (-0.2, 5.4), 3.74 s in the lane | Flash ends at (-0.2, 6.05) via (-2.0, 5.15) (SYS-1 high post); short pass O1→O5 `fl=0.4` (pass speed ≥ 6 m/s). O5 max 0.62 s. Box reaction unchanged. |
| C-032-1 S-3SEC | 07-1 (`rot_hp`, 03:35.6): O4 flashes to (0.0, 5.35), 5.12 s in the lane (validator; audit 3.49 s on screen) | Flash ends at (0.0, 6.05) via (2.85, 4.2), (1.5, 5.8); return route around the lane; `fl=0.4/0.45` on the two short passes. O4 max 0.92 s. |
| C-032-2 S-HIGHPASS | `gamble` lob 3.55 m (validator 4.22 m with V3.3 gravity) | playkit `pass_tmax()` cap (SYS-2): flight 1.27 → 0.78 s, catch 0.49 s earlier; claim 'open' ≥ 1.3 m still passes. |
| C-032-3 SYS-3 | caption over the action | `caption_cover.place_captions()` in the generator: 0 captions moved (none covers the ball / carrier). |
| C-032-3 SYS-4/5 | legend vs caption, contrast | shared E2ALearn.tsx (caption bottom 112, bold sub-line) from the base branch. |
| C-032-3 SYS-7 S-READ | short captions / panels | reading-time pass (words/3.3 + 0.6 s) in the generator; 3 captions shortened ("THE CHASER GUARDS THE TARGET EVERYWHERE", "NO GAMBLING · NO JUMPING THE LANE", "HELP FROM THE GAP · LOW MAN STEPS UP"); "Risky against" 3rd bullet "The box stops the rest" now on "and the box" (was the last word, 0.86 s). 0 short items left. |
| C-032-3 SYS-6 | SRT | shared srt.py limits: 84 cues, 0 violations (≤ 42 chars × 2 lines, 1.0–7.0 s), US spelling. |
| V-SILENCE | — | No action (owner). |

Checks on all 18 plays: validate_box 377/377, test-play 269/269, ball_contact 0 CONTACT/INTERCEPT, ballgrip 0, ballhandling 0.
Spacing audit: `g3` O2-O5 0.88 m (4.05–4.75 s) is pre-existing in V1 (unchanged). Reports in `learn/qc/E2AL-032-V2/`.
Edit: duration 352.64 s and every cut identical to V1, so the V1 AAC track is muxed back by stream copy (bit-identical audio).
Render: `W=/tmp/e2al32v2/chunks CONC=4 bash learn/episodes/E2AL-032/_render.sh` (needs `public/e2al032/mix.final.wav`, decoded
from the V1 master, gitignored), then concat + `-map 1:a -c:a copy` from the V1 master.
