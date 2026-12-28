# Animation and video QA (bob3 V1, 2026-12-04)

## Tactical validator (`tools/bob3_validate.py`, 120 fps dumps): PASS, 70 pass / 3 warn / 0 fail
- 3 warnings: accelerations 24.6-25.4 m/s2 at screen contacts (X2 at 1.64 s, X1 at 3.3 s); fail threshold 30.
- 5-second rule, thrower out of bounds and <= 1 m lateral, legal set screens, open receivers, shared prefixes <= 1 cm: PASS.

## Engine QC (`scripts/qc-tactical3d.mts` on the master episode): 30/34
| check | result | assessment |
|---|---|---|
| mesh ankle / planted foot / fingertips on ball / head pitch / determinism (3 plays) | PASS | - |
| every anchor falls inside its shot | FAIL | overlays end 0.1 s after the cut on purpose (no pop on the cut); not visible |
| camera <= 0.9 m per frame | FAIL 4.23 m at read3 +0.23 s | checked frame by frame: the read-3 rewind is a static wide shot (hard cut); no visible jump |
| pin label on its own player | FAIL 2 samples | "HELP" on X5 passes over X3 for 2 samples (0.07 s) at 15.45 s; minor |
| highlighted players inside safe frame | FAIL 27 frames | X1's red ring touches the right edge during O1's catch (read 2, close-up); minor |

## Video QC (`scripts/qc-video.py`): PASS, 0 warnings
- 1080x1920, 30 fps, H.264 + AAC, 35.83 s. Audio -14.5 LUFS, true peak -1.4 dBTP.
- First pass flagged a 3-frame "transient" at 13.37 s: the camera whipped from the read-1 close-up while rewinding.
  FIXED: both rewinds now start on a clean wide shot (frames 401-413 and 650-662 re-rendered and spliced). Re-check: 0 warnings.

## Trial
- Hook B edit, 36.81 s, `scripts/trial-variant.sh` (3 % zoom, grade, voice EQ). The EQ pushed true peak to -0.6 dBTP:
  re-limited (192 kHz limiter as in voice-dynamics) -> -14.6 LUFS, TP -1.5 dBTP. SSIM vs master (body) 0.61.

## Proofs
- Tactical proofs (overhead, three reads): `proofs/tactical-proof-read{1,2,3}.mp4`.
- Movement proofs (0.5x close-ups of the three finishes): `proofs/movement-read{1,2,3}.mp4` + sheet.
  Catch -> gather -> take-off -> release order respected in reads 1 and 3 (method A); read 2 catch-and-shoot squares up before the rise.
- Jersey proof (back views, legacy vs continuous straps): `proofs/jersey-proof.jpg`. The straps version keeps the shoulder strap and
  armhole trim continuous; the difference is subtle at reel distance.

## Known flaws (not fixed in V1)
1. Jersey hem: in low back/front close-ups the navy shorts show through the white jersey at the hem (visible in the jersey and
   movement proofs; not prominent in the reel shots). Same in legacy and straps: it is a renderer issue, not new.
2. Lesson/close overhead: players are small; O5's full route is drawn only partly before the cut.
3. The "Real Madrid" attribution in the source is unverified, so no club is named.
4. No listening test on a phone speaker (loudness measured only).
