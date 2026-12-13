# E2AL-024 V2: corrections from the QA audit (owner brief 13 Dec 2026)

Same Nathaniel take and same music bed as V1 (no new voice, 0 credits). Audited master: V1 sha256 c7a1c74a…
Shared pieces from E2AL-017 V2 (branch claude/project-thread-mgxks2 ea4fd0a2): validate.py 3-second + pass-apex checks,
playkit pass cap (SYS-2), caption_cover.py + caption pos 'top' (SYS-3), caption bottom 112 (SYS-4), bold sub-line (SYS-5),
srt.py limits (SYS-6). learn/lib/matchup.py (shared with E2AL-023) NOT changed: only tune parameters in plays.py.

| Id | Finding | Fix |
|---|---|---|
| C-024-1 S-3SEC | twog O5 7.9 s in the lane at (-0.9, 4.3) | O5 on the high post ON the FT line (0.0, 6.05). X4 (his match-up) sags 1.6 m under him (tune b1 1.6) so the rim stays protected (rules.py 86/86). |
| C-024-1 S-3SEC | hp-good O5 5.1 s, hp-empty O5 3.6 s (flash ended at (0.55, 5.45)) | Flash path (2.3, 3.7) -> (0.55, 6.05): O5 starts on the block outside the lane (3.05, 1.95) and receives on the FT line. hp-empty: X1 sags 0.4 m instead of 0.85 m so the 'nobody at the high post' claim (>= 1.8 m) still holds. cut() was already <= 2.8 s. |
| C-024-2 S-HIGHPASS | screen-good / screen-late O1 -> O2 overhead, render apex 4.17-4.19 m | SYS-2 cap in playkit: flight 1.46 -> 0.97 s (apex <= 3.4 m). |
| C-024-3 S-READ | THE RIGHT WAY captions | SYS-7 reading-time pass in the generator (words / 3.3 + 0.6 s, held up to the next caption). |
| C-024-3 S-CONTRAST / S-PANEL / S-SRT | | SYS-5 / SYS-4 (shared E2ALearn.tsx) and SYS-6 (shared srt.py). |
| C-024-3 V-OUTLET-OFFSCREEN | O1 cut at the bottom in 09-heart/flash/rim, 11-reb, 12-m2, 12-m6 | CAM_PAINT region extended to y 9.4 (O1 at the top of the key stays in frame). |
| SYS-3 | captions over the ball | caption_cover: 11 captions moved to the top; 2 mistake captions (12-m4, 12-m5) go to the top and end before the ball reaches the top strip (reading time kept). 0 captions cover the ball / carrier. |
| SYS-11 | voice "In lesson twenty-three, we attacked it." + on-screen "LESSON 23" | _v2_cut.py cuts "In lesson twenty-three," out of the fitted take (cut in silence: -82 dB / -68 dB), "We attacked it. Now, ..." moves up 1.32 s and the same silence goes back after the line, so every later word keeps its V1 time. Caption "HOW TO ATTACK A MATCHUP ZONE" while the line plays; chapter card "Complements: How to Attack a Matchup Zone". |
| V-SILENCE | | No action (owner 13 Dec). |

Checks: validate.py 198/198, rules.py 86/86, validate_man + ballhandling 0 issues, ball_contact 0 CONTACT (same 4 NEAR as V1),
ballgrip 0, test-play 313/318 (same 5 as V1: legacy V2 ball-speed model + contested rebounds by design).
Audio: python3 ... `bash learn/episodes/E2AL-024/_v2_audio.sh` (voice -> cut -> same voice-dynamics chain, -14.3 LUFS).
