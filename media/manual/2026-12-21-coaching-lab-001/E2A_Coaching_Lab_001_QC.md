# E2A Coaching Lab 001 — QC report (V001 → V002 = MASTER)

Date: 22 Dec 2026. Master: `E2A_Coaching_Lab_001_MASTER.mp4` (sha256 starts `4da4a0c54fc86548`), 59.8 s, 1080×1920, 30 fps CFR,
1,794 frames, H.264 20 Mbps + AAC 48 kHz 320k. Clean version (no subtitles, titles on): sha256 `37a0e0d7b6e765ad…`.
Status: **delivered for review, NOT published.**

What "checked" means here: Claude looked at contact sheets and frame grabs of the rendered files and measured the audio with
tools. Claude cannot listen: **a human listening pass and a coach's review are still pending.**

## 1. Basketball (drill logic)
| Check | Result |
|---|---|
| `tools/cl001_validate.py` (drill rules + generic checks: lanes, tandem reactions, pass timing, open catches, continuity 3v2→2v1 ≤ 3 cm, coach feed from out of bounds, exactly 2v1 on the floor, exits off the floor) | **55/55 PASS** |
| Top defender commits / is set before the pass; back defender stays in the paint until the pass and steps out after the release | PASS (validator) |
| No hard-coded "pass is always right": the read shows the shot option (rim protected → SHOT arrow) before the extra pass, and the 2v1 shows pass and finish options | PASS (picture checked) |
| Hook = a real mistake from the same situation (#1 forces a contested shot into both defenders, #2 open ≥ 3 m) | PASS (validator + freeze frame) |
| Known engine-test notes: `test-play.mts` flags OOB for coach/queue/exiting players (intended) and a legacy-sampler ball speed of 19.6 m/s near the 3v2 layup approach; the v33 render frames at that moment show a normal catch and gather | Declared |

## 2. Animation
| Check | Result |
|---|---|
| Accel spikes / foot sliding fixed in the plays (sprint stops, lane ends, catch turns) | PASS (validator) |
| Floor flicker `qc-floor-flicker.py` on the V002 plates | **0 bad frames, 0 blinks** |
| Overlay keys stable (`stableOvKeys`) | on |
| The 2v1 starts from the exact 3v2 positions; at the cut the made ball disappears and the coach already holds a new ball (rack) | Declared (normal in the drill, hidden by the camera change) |

## 3. Clarity / editing
| V001 finding (contact sheet of the V001 render) | V002 fix |
|---|---|
| Overhead shots: the attacked basket sat under the top title band; the RIM / LONE DEFENDER pins were covered | Overhead safe area top 27 % / bottom 25 % (basket clear of titles, pins above the subtitles) |
| Coaching-point cameras too wide, players small; lane lines faint | Tighter cameras on the players that matter; lane lines 0.2 m |
| 2v1 shot opened with a 0.2 s camera whip | Removed (one camera path) |
| Remaining minor: in FIX THE DEFENDER the backboard corner touches the title; in the CTA the 2v1 layup finishes just below the title | Accepted for review (visible, not hidden) |

Structure, titles and timings: see `E2A_Coaching_Lab_001_SCRIPT.md`. The 180° camera turn into the 2v1 keeps both attacks going up the screen.

## 4. Audio
| Check | Result |
|---|---|
| Loudness (ebur128) | **−14.1 LUFS integrated, true peak −1.8 dBTP, LRA 2.5 LU** |
| `e2a_audio_gate.py` (8 SFX from the E2A Sound Design Library, no ball-bounce sound) | **OVERALL PASS** (+ human listening pending) |
| Voice-first mixer: variant B (music −8 dB), speech-band voice over music 16.3 dB | PASS |
| Narration validator, raw take | PASS |
| Narration validator, processed edit | FAIL by rule on 4 LONG pauses, all intentional editorial freezes: hook freeze 1.34 s (MISSED ADVANTAGE), title 0.77 s, finish 0.80 s, COMMITS freeze 0.43 s. No silence was inserted inside a phrase |
| Music: cine-09 + 10-bar extension edit (30 ms crossfade at a bar line; sample-step at the seam within the track's normal range) | Measured, needs listening |
| **Real STT (Scribe on the uploaded master clip, last 10 s)**: "…sprints back alone. Now it's two on one. Same read. Make him commit, then pass or finish. Save this drill for your next practice." | **Matches the script** (55 cr) |

## 5. Export
1080×1920, 30/1 fps CFR, 1,794 frames = 59.8 s, yuv420p bt709, faststart. Upload copy for the repo at 10 Mbps (GitHub 100 MB limit).

## Credits used
Voice 471 + script STT 294 + master STT 55 = **820 ElevenLabs credits**. No new paid service.
