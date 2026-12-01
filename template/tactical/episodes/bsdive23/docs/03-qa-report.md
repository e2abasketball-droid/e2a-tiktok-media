# 03 — QA report (V1, 2026-12-01)

## Tactical QA — `tools/bsdive23_validate.py`: PASS 47 / 0 warn / 0 fail
Formation 2-3 on the first frame, back line X3-X5-X4, nobody moves in the set; O4 pin on X2's lower/outside shoulder (T3 3.95) before X2 reacts (4.35); O2 backscreen on X4's lane side (T6 4.50); O1 in the gap (T4 4.53) ≥ 0.15 s before X5 commits (T5 5.05); X5 home until the gap; O5 does not dive before X5 commits (T7 5.29); X5 committed at the release (T8 5.60); O5 open and moving at the catch (T9 6.00), in front of the rim, behind X5 by ≥ 1.5 m; layup ≤ 1.5 m (T10 6.30, make 6.70); defenders never frozen. Full table: `validation/bsdive23-validation.md`.

## Animation QA
- `scripts/test-play.mts`: 16/16. Physics in the validator: top speed 5.52 m/s, accel ≤ 14.0 m/s², min body gap 0.70 m, all in bounds.
- `scripts/qc-tactical3d.mts` (edit): 25/27. The two non-pass items are by design: generic "duration 30–40 s" (brief asks 38–46 s; master 45.4 s) and "camera ≤ 0.9 m/frame" on the DIVE replay start (a hard cut after the rewind, not a move). Planted feet slide 0.47 mm/frame, mesh ankle 0.0 mm, ball in hand 0.0 mm, no head-up/buried poses.
- `scripts/frame-fit.mts`: key players (O1, O2, O5, X4, X5) inside the safe frame in every tactical shot; wide shots keep all ten in frame.
- Fixed-camera diagnostics A–H rendered at 0.5 scale (`diag/`): full possession 1.0x without graphics, O1+X5 trigger, O4+X2 pin, O2+O5 back line, final pass, finish, space reveal, graphics tracking.

## Ball QA
Ball always in a hand or in flight (0 orphan frames), 3D speed ≤ 15.4 m/s frame to frame (no teleport), bounce pass O1→O5 9.8 m/s over 3.91 m, lane OPEN (closest X5 0.35 m outside his reach envelope), never through a body. No ball-bounce sound anywhere.

## Graphics QA
Every claim gated by the validator truth windows (the generator fails otherwise): the gold space appears only inside `space_open` (owner 5.45–6.28), the early-dive teaching ghost only inside `x5_home`; max two tactical overlays at once; `qc-floor-flicker.py`: 1,359 frames, 0 bad, 0 blinks, 0 dips; freeze span stable.

## Audio QA
One Nathaniel take (no regeneration for the trial). Master A: −14.8 LUFS, LRA 3.7, true peak −1.8 dBTP. Trial C: −14.9 LUFS, true peak −1.5 dBTP (a +0.4 dB / limiter pass was added after `trial-variant.sh`, whose EQ had pushed the peak to −0.8). Music hits at 96–99.9 percentile onsets on setup / gap / trigger / finish / close. `scripts/qc-video.py`: PASS.

## Final MP4 verification
| File | Res | fps | Duration | Loudness | Notes |
|---|---|---|---|---|---|
| e2a-23-baseline-backscreen-dive-v1-master.mp4 | 1080×1920 | 30 | 45.43 s | −14.8 LUFS / −1.8 dBTP | H.264 CRF 20 (SSIM 0.99 vs the CRF 14 CTA master), AAC 256k, CTA 43.05–45.43 |
| e2a-23-baseline-backscreen-dive-v1-trial.mp4 | 1080×1920 | 30 | 43.73 s | −14.9 LUFS / −1.5 dBTP | hook C, 3 % zoom + grade + voice EQ, SSIM 0.52 vs master |
