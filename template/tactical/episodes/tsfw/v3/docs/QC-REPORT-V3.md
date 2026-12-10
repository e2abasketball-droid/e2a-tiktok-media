# QC report V3: "Two screens. Three ways to score" (3 Dec 2026)

Everything below was measured on the rendered files, or on the exact props and play files they were rendered from. Nothing here is estimated.

## Files checked
- `e2a-two-screens-three-ways-v3-master.mp4`: hook A, 1080×1920, 30 fps, H.264 + AAC, **36.97 s**.
- `e2a-two-screens-three-ways-v3-trial.mp4`: hook B from the same take, with the trial modifications, **35.84 s**.

## Brief checks
| Check | Result | Evidence |
|---|---|---|
| O2/O5 start deeper and move up | PASS | `tsfw_validate` V3 checks. O2 moves 3.95 m (y 3.70 → 7.65) and O5 moves 4.10 m (y 2.75 → 6.85), both from deeper than the screen spots. Their approach keeps ≥ 1.51 m from the other defenders. |
| Screener movement visible on screen | PASS | 7.93–10.36 s on one stable elevated camera. `frame-fit` on promise / watch / setup with O1, O2, O5, X1, X2: 0 flags until 12.3 s. From 12.3 s, X1 is up to 35 px inside the side margin during the move to the decision point. |
| O1 does not attack before the screens | PASS | Validator: O1 stays ≤ 0.60 m from his spot until the drive. Screens are set at 10.36 s and O1 attacks at 10.52 s. |
| Exactly 3 reads, the same decision point | PASS | Validator: cut 44 pass; three 38 pass + 1 warn (X2 accel 14.4); inside 44 pass. Shared state at D is within 46.8 mm. |
| No 4th read / no "4" | PASS | On-screen labels in props A and B: ZONE DEFENSE, 2 SCREENS, 3 WAYS / TO SCORE, CUT BEHIND, OPEN THREE, ATTACK THE PAINT, the tabs and SCREEN. 0 hits for 4 / FOUR / EXTRA in the labels and the SRT text. |
| Duration 34–37 s | PASS | Master 36.97 s, trial 35.84 s. |
| New narration, natural pauses, not slowed | PASS | One new take (956 cr). It is cut only at measured silences and never time-stretched. Line gaps are 0.15–0.90 s. |
| Narration from frame 1 | PASS | The first word starts at 0.05 s. |
| Timeline vs the owner's | PARTIAL | See `SCENE-TIMELINE.md`. The two hook lines last 6.0 s as spoken, so the setup starts at 6.1 s and not 4 s. The other sections are 1–3 s later than the owner's plan, and the total is within target. |
| Rewinds 0.3–0.5 s back to the decision point | PASS | q2_rw, q3_rw and close_rw are 0.35 s each and end at the decision point. |
| Subtitles short | PASS | ≤ 4 words per cue; 27 cues (A) / 26 (B). |
| One focal point at a time | PASS (my visual read) | Overlay timings per shot are listed in `SCENE-TIMELINE.md`; contact sheets were checked. This is a judgement, not a measurement. |
| Discreet CTA | PASS | `apply_content_cta.py` C_clubShort lower, 2.2 s after the last word. Frames before it are identical (PSNR 49.5 dB), and the audio is identical. |

## Technical QC
| Check | Result | Evidence |
|---|---|---|
| Loudness master | PASS | −14.7 LUFS, TP −1.9 dBTP (`qc-video.py`) |
| Loudness trial | PASS | −14.6 LUFS, TP −1.7 dBTP. The first pass was −15.0 / −1.0, fixed with +0.6 dB and the oversampled limiter. |
| Trial differs from the master | PASS | SSIM 0.69 against the hook-B render (rule < 0.95). Same voice take. |
| Floor flicker | PASS | `qc-floor-flicker.py`: 0 bad frames (master 1107 frames, trial 1073) |
| Text inside safe areas | PASS | `qc-bounds.mts` on props A and B, every 3rd frame: 0 violations |
| Engine checks | 33/34 | The non-pass is the known V1/V2 note: O5's fingertips are 49.7 mm from the ball at the lob catch, 9.7 mm over the 40 mm limit. |
| Key players in frame | PASS with notes | Remaining `frame-fit` flags are all after the action that involves the player: O1 after his pass in reads 1 and 3, X1 after the screen (off the left edge in reads 2 and 3), O3 in the 0.5 s recap, and O1 in the rim camera after the lob. |
| No ball-bounce sound | PASS | SFX are synthesised; `bounce_like_sounds` = 0; SFX peak −13.3 dBFS before the mix. Music is cine-10 (same library track). |
| Format | PASS | 1080×1920, 30 fps, H.264 + AAC (ffprobe) |

## Not verified
- I cannot listen here. The mix was checked by measurement only (voice-dynamics `--preserve`, music ducked under the voice), not by ear. Please listen once on a phone.
- A calmer edit does not guarantee better retention; only the published numbers can show that.
