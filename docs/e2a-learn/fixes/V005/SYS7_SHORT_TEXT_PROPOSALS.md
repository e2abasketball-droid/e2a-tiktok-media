# SYS-7 — shorter caption texts for the captions that cannot be held longer (V005 proposals, 21 Dec 2026)

Status: **READY_FOR_REVIEW** (owner / coach). Nothing here is applied to a master unless a candidate version says so (see the end).

Rule (SYS-7, `template/learn/tools/sys7_captions.py`): a caption needs `words / 3.3 + 0.6 s` on screen (learn_qa tolerance 0.05 s); words = the main text split on blanks, `·`, `→`, `/` (the sub line is not counted). A caption keeps its start (anchored to the voice) and may be held only until the next caption or a chapter/intro/outro card (= **room**).

Source: the props of each CURRENT version (project-folder props when the version folder has them: 004 V7, 028 V3, 052 V4, 056 V4, 058 V4, 060 V4; otherwise the episode branch head, checked to carry the same caption layer: 055 V4 = V3_SYS7 layer, 0 differences). Re-run of `sys7_captions.py` on all 60: short captions remain only in 004, 007, 008, 028, 052, 054, 055, 056, 058, 060 (the other 50 generators already apply SYS-7).

Each proposal was checked with `template/learn/tools/sys7_short_text.py check` (machine-readable list: `sys7_short_text_proposals.json`, result `sys7_short_text_check.json`): **37 OK** (fits its room and meets SYS-7), 2 RETIME_REQUIRED (no text fits: edit decision), 0 DOES_NOT_FIT.

Short captions per video: 055 9, 058 9, 056 6, 007 5, 054 3, 060 3, 052 2, 004 1, 008 1. "extend" rows are captions that have room but were skipped by V004 because the gain was < 0.15 s.

## Proposals

| Video | Start | Current text (words, on screen / needs) | Proposed | Words | Needs ≤ room | Status | Comment |
|---|---|---|---|---|---|---|---|
| E2AL-004 | 0:31.7 | LOW MAN: PROTECT THE RIM · TAG THE ROLLER (8, 2.83 s / 3.024 s) | LOW MAN: PROTECT THE RIM · TAG ROLLER | 7 | 2.721 ≤ 2.88 s | OK |  |
| E2AL-007 | 0:33.5 | THE HELP COMES FROM THE CORNER → THE CORNER IS OPEN (10, 2.91 s / 3.63 s) | HELP FROM THE CORNER → CORNER OPEN | 6 | 2.418 ≤ 2.96 s | OK |  |
| E2AL-007 | 0:50.8 | + EMPTY PAINT · DRIVES AND CUTS (6, 2.14 s / 2.418 s) | + EMPTY PAINT · DRIVES, CUTS | 5 | 2.115 ≤ 2.24 s | OK |  |
| E2AL-007 | 0:59.9 | + OCCUPIES THE RIM PROTECTOR (5, 1.9 s / 2.115 s) | + OCCUPIES RIM PROTECTOR | 4 | 1.812 ≤ 2.0 s | OK |  |
| E2AL-007 | 1:08.9 | + STRONG INSIDE (3, 1.22 s / 1.509 s) | STRONG INSIDE | 2 | 1.206 ≤ 1.24 s | OK | the '+' marker of the pros/cons list would have to become a graphic (not text) to keep the series consistent |
| E2AL-007 | 3:34.5 | OPTION 2: CORNER AND 45 EXCHANGE (6, 2.16 s / 2.418 s) | OPTION 2: EXCHANGE WITH 45 | 5 | 2.115 ≤ 2.21 s | OK |  |
| E2AL-008 | 6:22.2 | ONE AT A TIME (4, 1.62 s / 1.812 s) | ONE BY ONE | 3 | 1.509 ≤ 1.67 s | OK |  |
| E2AL-052 | 2:31.5 | BOX OUT FIRST · THEN READ THE BALL (7, 2.598 s / 2.721 s) | BOX OUT · THEN READ THE BALL | 6 | 2.418 ≤ 2.598 s | OK |  |
| E2AL-052 | 3:34.4 | NOT DONE YET (3, 1.39 s / 1.509 s) | (same text, hold longer) | 3 | 1.509 ≤ 17.4 s | OK | room exists (17 s to the next caption): hold 0.12 s longer; V004 skipped it only because the gain was < 0.15 s |
| E2AL-054 | 4:22.5 | SEE MAN AND BALL (4, 1.47 s / 1.812 s) | SEE MAN, BALL (alt: SEE BOTH (the narration says 'See both')) | 3 | 1.509 ≤ 1.47 s | OK |  |
| E2AL-054 | 4:29.4 | NO BLIND JUMPS (3, 0.85 s / 1.509 s) | — | 3 | 1.509 ≤ 0.85 s | RETIME_REQUIRED | 0.85 s on screen: no text fits. Options: remove (the voice carries it) or start it with the narration 'No…' 0.7 s earlier over the end of the previous caption (edit decision) |
| E2AL-054 | 4:35.5 | STAY BEHIND THE BALL (4, 1.01 s / 1.812 s) | — | 4 | 1.812 ≤ 1.01 s | RETIME_REQUIRED | 1.01 s on screen: only 1 word fits ('BEHIND' loses the meaning). Remove or retime (edit decision) |
| E2AL-055 | 0:52.2 | ANYWHERE BEHIND THE ENDLINE · HE MAY RUN ALONG IT (9, 2.6 s / 3.327 s) | ANYWHERE BEHIND THE ENDLINE · RUNNING ALLOWED | 6 | 2.418 ≤ 2.7 s | OK | sub 'FIBA Art. 17' kept (after a made basket the thrower-in may move along the endline) |
| E2AL-055 | 0:58.4 | FIVE SECONDS TO RELEASE THE BALL (6, 2.1 s / 2.418 s) | FIVE SECONDS TO RELEASE | 4 | 1.812 ≤ 2.2 s | OK |  |
| E2AL-055 | 1:00.6 | NO STEP ONTO THE COURT WHILE RELEASING IT (8, 2.24 s / 3.024 s) | NO STEP IN BEFORE RELEASE | 5 | 2.115 ≤ 2.34 s | OK |  |
| E2AL-055 | 1:14.3 | OUT OF BOUNDS HE CANNOT PLAY THE BALL: STEP IN FIRST (11, 3.28 s / 3.933 s) | STEP IN BEFORE PLAYING THE BALL AGAIN | 7 | 2.721 ≤ 3.18 s | OK | sub 'FIBA Art. 23' kept |
| E2AL-055 | 2:33.7 | NEVER LEAVE THE BALL WITHOUT A PASS BEHIND IT (9, 2.64 s / 3.327 s) | ALWAYS A PASS BEHIND THE BALL | 6 | 2.418 ≤ 2.54 s | OK |  |
| E2AL-055 | 3:56.1 | STEP IN AT ONCE (4, 1.7 s / 1.812 s) | (same text, hold longer) | 4 | 1.812 ≤ 2.05 s | OK | room exists (2.05 s): hold 0.11 s longer |
| E2AL-055 | 4:06.2 | MOVE OUT OF THE LANE (5, 1.67 s / 2.115 s) | LEAVE THE LANE | 3 | 1.509 ≤ 1.67 s | OK |  |
| E2AL-055 | 4:19.0 | NO PASS BEHIND THE BALL (5, 1.99 s / 2.115 s) | NO SAFETY OUTLET | 3 | 1.509 ≤ 1.99 s | OK | the narration says 'No safety support' |
| E2AL-055 | 4:24.3 | ILLEGAL THROW-IN · BALL TO THE OTHER TEAM (7, 1.09 s / 2.721 s) | ILLEGAL THROW-IN | 2 | 1.206 ≤ 1.19 s | OK | the consequence is in the voice and the next caption shows the violation |
| E2AL-056 | 0:16.3 | THE DEFENSE DID NOTHING WRONG · AND STILL GAVE UP A LAYUP (11, 2.12 s / 3.933 s) | NO MISTAKE · STILL A LAYUP | 5 | 2.115 ≤ 2.12 s | OK |  |
| E2AL-056 | 0:30.5 | LIKE A PICK AND ROLL · BUT FASTER (7, 2.42 s / 2.721 s) | A FASTER PICK AND ROLL | 5 | 2.115 ≤ 2.52 s | OK |  |
| E2AL-056 | 0:50.3 | THE RECEIVER'S DEFENDER CALLS IT (5, 1.4 s / 2.115 s) | CALL: “HANDOFF!” | 2 | 1.206 ≤ 1.4 s | OK | who calls it moves to the voice only; check with the coach (REVIEW) |
| E2AL-056 | 1:33.3 | IT TAKES AWAY THE DRIVE (5, 1.66 s / 2.115 s) | STOPS THE DRIVE | 3 | 1.509 ≤ 1.76 s | OK |  |
| E2AL-056 | 1:48.0 | X5 → THE RECEIVER · X2 → THE GIVER (6, 2.08 s / 2.418 s) | X5 → RECEIVER · X2 → GIVER | 4 | 1.812 ≤ 2.08 s | OK |  |
| E2AL-056 | 3:05.6 | READ THE HANDS (3, 1.06 s / 1.509 s) | READ HANDS | 2 | 1.206 ≤ 1.16 s | OK |  |
| E2AL-058 | 0:32.7 | NOT THE 2-1-2 ZONE · IT WAITS IN THE HALF COURT (10, 3.43 s / 3.63 s) | NOT THE 2-1-2 ZONE · IT WAITS IN HALF COURT | 9 | 3.327 ≤ 3.53 s | OK |  |
| E2AL-058 | 1:02.0 | THE PARTNER CLOSES THE CENTRAL DRIVING LANE (7, 2.23 s / 2.721 s) | PARTNER CLOSES THE MIDDLE LANE | 5 | 2.115 ≤ 2.33 s | OK |  |
| E2AL-058 | 1:51.6 | THEY SEE EVERYTHING · CALL THE CUTTERS EARLY (7, 1.87 s / 2.721 s) | CALL THE CUTTERS EARLY | 4 | 1.812 ≤ 1.77 s | OK |  |
| E2AL-058 | 2:09.2 | KNEE TO KNEE · NO GAP (5, 1.99 s / 2.115 s) | (same text, hold longer) | 5 | 2.115 ≤ 2.09 s | OK | room exists (2.09 s, inside the learn_qa 0.05 s tolerance): hold 0.10 s longer |
| E2AL-058 | 2:11.3 | HANDS UP · VERTICAL · EACH DEFENDER OWNS HIS CYLINDER (8, 1.58 s / 3.024 s) | HANDS UP · VERTICAL | 3 | 1.509 ≤ 1.68 s | OK | sub 'FIBA Art. 33' (cylinder principle) kept |
| E2AL-058 | 2:30.7 | WE GIVE THE PASS BACK · NEVER THE MIDDLE · NEVER THE BASKET (11, 2.69 s / 3.933 s) | BACK PASS: YES · MIDDLE, BASKET: NO | 6 | 2.418 ≤ 2.59 s | OK |  |
| E2AL-058 | 3:29.6 | THE PRESS IS OVER (4, 0.86 s / 1.812 s) | OVER (alt: retime (0.96 s on screen): 'PRESS OVER' needs 1.21 s) | 1 | 0.903 ≤ 0.96 s | OK | one word is the only text that fits; owner choice between 'OVER' and a retime |
| E2AL-058 | 3:54.7 | STAY CLOSE ENOUGH TO HELP (5, 1.88 s / 2.115 s) | STAY CLOSE TO HELP | 4 | 1.812 ≤ 1.88 s | OK |  |
| E2AL-058 | 4:02.8 | THE INTERCEPTOR NEVER LEAVES THE MIDDLE (6, 2.12 s / 2.418 s) | INTERCEPTOR NEVER LEAVES THE MIDDLE | 5 | 2.115 ≤ 2.12 s | OK |  |
| E2AL-060 | 0:04.2 | A SWITCH (2, 0.9 s / 1.206 s) | SWITCH | 1 | 0.903 ≤ 1.0 s | OK |  |
| E2AL-060 | 0:55.5 | FROM THE WING: AN ENTRY ANGLE (6, 1.64 s / 2.418 s) | WING: ENTRY ANGLE | 3 | 1.509 ≤ 1.74 s | OK | the next caption 'FROM THE TOP: HARDER' could become 'TOP: HARDER' for symmetry (it is not short) |
| E2AL-060 | 5:37.1 | HELP FROM THE PASSER · NOT THE CORNER (7, 2.61 s / 2.721 s) | (same text, hold longer) | 7 | 2.721 ≤ 3.21 s | OK | room exists (3.21 s): hold 0.11 s longer |

## Marginal (short by < 3 frames; left as they are, listed for completeness)

| Video | Start | Text | On screen / needs |
|---|---|---|---|
| E2AL-004 | 0:34.6 | WEAK SIDE: HELP · READY TO CLOSE OUT | 2.67 s / 2.721 s |
| E2AL-007 | 3:03.6 | BIG: FAR SIDE OF THE RIM | 2.35 s / 2.418 s |
| E2AL-028 | 4:21.2 | DO NOT STAND AND WATCH | 2.04 s / 2.115 s |
| E2AL-052 | 0:43.5 | WHO IS COMING TO THE GLASS? | 2.36 s / 2.418 s |
| E2AL-054 | 0:05.8 | NOT GAMBLING FOR STEALS | 1.76 s / 1.812 s |
| E2AL-056 | 2:36.7 | THE LOW MAN WAITS IN THE LANE · STEPS IN FRONT OF THE CUTTER | 4.48 s / 4.539 s |
| E2AL-058 | 4:09.5 | TRAP ONLY WHEN THE THREE BEHIND ARE READY | 2.96 s / 3.024 s |

## Rendered candidates

Rendered for the 3 videos with the most short captions (055, 058, 056) with `master_splice.py` (changed GOPs only, `--bundle`, chunk 225, concurrency 2, under `flock /tmp/e2a_render.lock`). Source reproducibility was checked first (stills of unchanged frames from the original props vs the master: PSNR 35.9 / 35.9 / 37.7 dB, visually identical). Each candidate keeps the base audio bit for bit. Status of all three: **PRODUCTION_CANDIDATE / PENDING_HUMAN_REVIEW** (the wordings are editorial; coach must confirm rule accuracy, e.g. 055 throw-in texts).

| Video | Base → candidate | Captions changed | splice verify | Outside windows different | Loudness (unchanged) | Folder |
|---|---|---|---|---|---|---|
| E2AL-055 | V4 → V5 | 9 | ok (10688 = 10688 frames, audio identical) | 0 / 8376 | −14.9 LUFS / −2.8 dBTP | `E2AL-055_PRESS_BREAK_INBOUNDER/V5` |
| E2AL-056 | V4 → V5 | 6 | ok (10803 = 10803, audio identical) | 0 / 9022 | −14.6 / −2.5 | `E2AL-056_DEFENDING_DHO/V5` (keeps the V4 intro dropouts: owner listen C-056-2 pending) |
| E2AL-058 | V5 (V005 audio fix) → V6 | 9 | ok (10788 = 10788, audio identical) | 0 / 8577 | −15.0 / −2.2 | `E2AL-058_212_THREE_QUARTER_PRESS/V6` |

Each folder: master in .partNN + `.sha256` + `JOIN_PARTS.txt`, `ENTREGA_V<n>.md`, render props, `qc/` before/after stills per caption, `splice_verify.json`, `evidence_v005.json`. The other videos (007, 054, 060, 052, 004, 008) are proposals only.
