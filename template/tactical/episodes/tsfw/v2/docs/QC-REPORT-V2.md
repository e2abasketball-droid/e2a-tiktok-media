# QC report V2: "Two screens. Three ways to score" (3 Dec 2026)

Everything below was measured on the rendered files (or the exact props they were rendered from). Nothing is estimated.

## Files checked
- `e2a-two-screens-three-ways-v2-master.mp4`: hook A, 1080×1920, 30 fps, H.264 + AAC, **28.11 s**.
- `e2a-two-screens-three-ways-v2-trial.mp4`: hook B (same take), trial modifications, **27.14 s**.
- `preview-hook-{A,B,C}.mp4`: 6.1 / 5.1 / 6.0 s.

## Brief checks
| Check | Result | Evidence |
|---|---|---|
| Exactly 3 reads, read 04 removed | PASS | shots: cut, three, inside only; tabs CUT / THREE / INSIDE |
| No reference to 4 (VO, subtitles, tabs, titles, cover, caption) | PASS | text scan of every on-screen label in props A and B: no FOUR / 4 / EXTRA; SRTs: 0 hits; script and caption rewritten |
| Duration 27–30 s | PASS | master 28.11 s, trial 27.14 s (`qc-tactical3d` prints FAIL for "30–40 s": that is its old default range, not the brief's) |
| Narration from frame 1 | PASS | first word at 0.05 s |
| First 3 s structure | PASS | 0–0.67 s O1 close follow-cam; hard cut 0.67 s to zone reveal, screen pulses at 1.02 s / 1.70 s (red X1/X2); rim teaser 2.47–3.27 s; promise with 2 SCREENS / 3 WAYS TO SCORE from 3.27 s ("3" lands 4.24 s). The teaser runs to 3.27 s instead of 3.0 s because the hook line itself ends at 3.1 s |
| Typography limited to the 6 labels | PASS | on-screen text = ZONE DEFENSE, 2 SCREENS, 3 WAYS TO SCORE, CUT BEHIND, OPEN THREE, ATTACK THE PAINT + tabs + SCREEN tags |
| Subtitles short | PASS | ≤ 4 words per cue, 21 cues (A) / 20 (B) |
| Understandable without sound | PASS (my visual read) | contact sheet: every read shows its label, the open area / passing lane, and the tab lighting up |

## Technical QC
| Check | Result | Evidence |
|---|---|---|
| Loudness master | PASS | −14.7 LUFS, TP −1.9 dBTP (`qc-video.py`) |
| Loudness trial | PASS | −14.6 LUFS, TP −1.8 dBTP; first pass was TP −0.9, fixed with +0.6 dB and the oversampled limiter (same fix as V1) |
| Trial differs from the master | PASS | SSIM 0.70 vs master B (rule < 0.95); same voice take |
| Floor flicker | PASS | `qc-floor-flicker.py`: 0 bad frames (A 840 frames, B 812 frames) |
| Text inside safe areas | PASS | `qc-bounds.mts` on props A and B, every 3rd frame: 0 violations |
| Engine checks | 32/34 | the 2 non-passes are the 30–40 s range above and the known V1 note (O5's fingertips 49.7 mm from the ball at the lob catch, 10 mm over the 40 mm limit, same as V1) |
| Camera smooth inside shots | PASS | after fixing 2 rewind cameras that followed a moving player |
| Key players in frame | PASS with notes | `frame-fit` per shot: remaining flags are the ball in the air on shots/lobs, O1 after his pass in read 1, X1 after the screen at the end of the set-up, and O5 a few px inside the right margin during the zone reveal |
| No ball-bounce sound | PASS | SFX are synthesised (sub pulses, tick, riser, swish, boom); no sample, no bounce; music bed cine-10 (same library track as V1) |
| CTA | PASS | `apply_content_cta.py` C_clubShort lower, 2.6 s after the last word, frames before it identical (PSNR 48.5 dB), audio identical |

## Not verified
- I cannot listen here: the mix was checked by measurement (voice-dynamics `--preserve`, music ducked under the voice, SFX peak −12.7 dBFS before the mix), not by ear. Please listen once on a phone.
- No hook guarantees reach; see `HOOKS.md` for the data behind the choice.
