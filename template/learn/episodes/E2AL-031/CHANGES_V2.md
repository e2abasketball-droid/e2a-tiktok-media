# E2AL-031 V2 — corrections from the QA audit (owner brief 13 Dec 2026, prompts C-031-1..3 + 00_SISTEMICOS.md)

Same Nathaniel take and the same final mix as V1 (the V1 AAC stream is copied into V2: audio bit-identical).
Audited master: V1 sha256 e6d4fe76…, 11,728 frames. V2 has the same duration (390.92 s, 11,728 frames).
Base: claude/project-thread-mgxks2 (= malgd2 d15e600 + the E2AL-017 V2 shared SYS pieces: validate.py 3-sec + pass apex
checks, playkit pass cap, caption_cover.py, caption bottom 112 / pos top, sub-line 700, srt.py limits).

| Id | Finding | Fix |
|---|---|---|
| C-031-1 (P1) S-3SEC | O5 sealing in the lane after the switch, up to 5.93 s (13 shots) | `switchkit.POST['o5']` (0.3, 3.4) → (2.75, 2.3) = OUTSIDE block (|x| ≥ 2.75; lane ends at 2.45, lines included). No other episode uses the default (060 uses SCPlay without post_switch). `seal()`: roll down the lane line to the outside block, seal act 3.2 → 2.2 s; X1 three-quarter on the top side. Outside block also in front, screenmm, kick (+ g3), double / force, stand, scram / scram-late; iso: O5 waits on the left block outside the lane (X3 sags under him); drive: short corner (-2.9, 1.45); switch: after the roll O5 steps out to the block. Longest lane streak per play: table below (three_sec_audit.py, FOOT 0.15). |
| C-031-2 (P2) S-HIGHPASS | 4.71–4.73 m (kick/g3 extra pass), 3.46 m (rescreen skip) | Shared playkit cap (SYS-2) applied by re-running plays.py: rendered apex (pass_apex.mts = motion33 ballV33) max 2.75 m (V1 4.73 m). stand steal arc 4.3 → 3.0. slip / g1 lead pass solved with the capped flight (arc 3.2) so the runner still gathers in two steps. |
| C-031-3 V-LABEL-COVER | 'Seal him early' panel over a corner attacker (05-seal) | Panel moved to the right with a new camera CAM_BLKR (block + corner left of the panel). Same check (body projection with the shot camera) on every point panel found three more (00-drive, 01-opps, 07-five): cameras CAM_LEFT / CAM_PANEL → 0 bodies under any panel. |
| C-031-3 SYS-3 | captions over the ball | caption_cover.py in the generator: 4 captions moved to the top (33.2, 45.6, 195.9, 325.6 s); game 1 replay caption ends before the layup rises under the top strip. |
| C-031-3 SYS-7 S-READ | short captions / panel | reading-time pass (words/3.3 + 0.6 s); 9 captions shortened (e.g. "A SHOOTER SCREENS THE SLOW BIG"), 'THE DEFENSE SWITCHES' starts on "The", panel item "Small defender on the wrong side": 0 short. |
| C-031-3 SYS-6 S-SRT | SRT limits | shared srt.py: 86 cues, ≤ 2 lines × 42 chars, 1.0–7.0 s, 0 violations. |
| SYS-4 / SYS-5 S-PANEL | legend vs caption, contrast | shared E2ALearn.tsx (caption bottom 112, sub-line 700). |
| V-SILENCE | — | no action (owner: silence rule does not apply to Learn). |

Validation (all 22 plays): validate_man 269/269 (incl. 'three seconds' and 'pass apex'), test-play 341/341,
ball_contact_audit 0 CONTACT/INTERCEPT (9 NEAR, V1 11), ballgrip 0, ballhandling 0, spacing 0. Unchanged plays byte-identical:
baseline, ghost-stay, slip-bad. QC files: learn/qc/E2AL-031-V2/.

Render: `CONC=4 W=/tmp/e2al31v2/chunks bash learn/episodes/E2AL-031/_render.sh` (needs public/e2al031/mix.final.wav,
gitignored: decode the V1 master audio), then concat + copy the V1 AAC (no re-processing):
`ffmpeg -f concat -safe 0 -i list.txt -i V1.mp4 -map 0:v -map 1:a -c copy -movflags +faststart V2.mp4`.

## Three seconds, longest lane streak per play (V1 → V2)
| Play | V1 longest lane streak | V2 longest lane streak |
|---|---|---|
| e2al31-baseline | O1 2.28 s | O1 2.28 s |
| e2al31-double | O5 5.91 s | — |
| e2al31-drive | O5 6.47 s | O1 2.63 s |
| e2al31-entry-bad | O5 4.32 s | O5 0.72 s |
| e2al31-force | O5 4.70 s | — |
| e2al31-front | O5 4.92 s | O5 1.21 s |
| e2al31-g1 | O5 1.50 s | O5 1.50 s |
| e2al31-g2 | O5 5.40 s | O5 1.12 s |
| e2al31-g3 | O5 8.23 s | — |
| e2al31-ghost | — | — |
| e2al31-ghost-stay | O1 1.92 s | O1 1.92 s |
| e2al31-iso | O5 4.44 s | — |
| e2al31-kick | O5 8.29 s | — |
| e2al31-rescreen | O5 1.52 s | O5 1.24 s |
| e2al31-scram | O5 4.91 s | — |
| e2al31-scram-late | O5 5.69 s | — |
| e2al31-screenmm | O5 7.77 s | — |
| e2al31-seal | O5 5.40 s | O5 1.12 s |
| e2al31-slip | O5 1.50 s | O5 1.50 s |
| e2al31-slip-bad | O5 2.10 s | O5 2.10 s |
| e2al31-stand | O5 3.92 s | — |
| e2al31-switch | O5 2.66 s | O5 2.28 s |
