# E2AL-051 "How to Attack a 1-2-2 Zone" QC report

Date: 10 Dec 2026. Status: DELIVERED, UNPUBLISHED, waiting for the owner's review.

## Master
| Check | Result |
|---|---|
| Format | H.264 1920×1080, 30 fps, yuv420p (limited range, BT.709), CRF 16; AAC 320 kbps 48 kHz; faststart |
| Duration | 5:37.87 (337.87 s, 10,136 frames) |
| Loudness | -13.9 LUFS integrated (target -14 ±1), true peak -3.0 dBTP (≤ -1), LRA 2.1 LU |
| Black frames | 0 (blackdetect d 0.3 s) |
| Freezes ≥ 3 s | only the end card (logo, 332.5 s to the end), as planned |
| Still holds ≥ 0.6 s | 32.2 s (1.97 s, the 3-2 vs 1-2-2 diagram), 35.6, 36.8, 39.1, 331.9 s: planned diagram and summary holds |
| Missing textures | 0 % magenta over 338 sampled frames |
| Audio silences | no digital silence > 1.2 s before the outro |
| Master audio vs final mix | lag 0.5 ms, SNR 24.6 dB (AAC + limiter), 0 dropout windows |

## Voice (AUDIO SYSTEM V2)
- ONE Nathaniel take (9rR45HW0vcBmpCbkc4m9, eleven_v4), 332.36 s, one delivery tag, continuous. Never regenerate.
- Real transcription (ElevenLabs Scribe on the take itself) = 896/896 script words in order, no repeats, no dropped words; 5 differences are hyphen splits only. 2.70 words/s (normal).
- No silence was inserted: voice.wav = 2.2 s lead-in + the untouched take + 3.0 s tail.
- Narration validator (raw/processed/render): the same pause pattern at every stage, so nothing was added. The "FAIL" verdict comes from 6 pauses of 0.85–0.91 s before each "Chapter …" line, plus a 0.27 s comma pause in "E2A, Learn". Both are in the raw take, and they are natural breaks between chapters. A human listen is still recommended.
- Music: original E2A bed (synthesised, no samples), no ball-bounce or other SFX. It sits about 21 dB under the voice, with gentle V2 ducking (4/3 dB, pauses ≥ 1.0 s).

## Tactics
- 22 plays (e2al51-*): validate.py 191/191 PASS (zone 1-2-2 rules from E2AL-043: the ball-side wing takes the corner, both lows stay home, X1 drops to the wing or onto the high post, the weak wing sinks), test-play 405/405 PASS (5v5 on every play, tracks, speed ≤ 7.5 m/s, acceleration ≤ 22 m/s², ball possession, legal passes, claims such as "nearest defender ≥ 1.8 m" at the right moment).
- Each mistake is shown wrong (MISTAKE #N) and then right (THE RIGHT WAY). Every possession runs at game speed first, then as a slowed analysis replay.
- Review stills: 62 frames from the edit plus a 48-frame contact sheet of the master. Framing, captions and labels were checked, with no overlaps that block the play.

## Known limits
- No human listening pass yet, and no test with a real beginner.
- During the analysis replays, the labels are short (1–3 words) so they don't cover the players. Some labels near the baseline sit close to the top edge of the frame.
- The ElevenLabs Scribe check charged 1,828 credits, against an estimate of 123.
