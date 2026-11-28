# Shuffle Cut V2: QA report

Master `e2a-shuffle-cut-v2-master.mp4`: 1080x1920, 30 fps, H.264 CRF 16, AAC 224 kbps 48 kHz (mono mix), 28.60 s,
sha256 of the render `8257aeb02e972665c144935cb052014099ec2724e2ee31c2f7edba2b8966d827` (the copy in the project folder reads `87ea6b3a...` because the folder adds a metadata box at the head of the file; video and audio streams are identical). **Not published.**

## Process followed (brief order)

1. Canonical 5v5 model V2 -> tactical validator PASS 65 / 3 warn / 0 fail, motion validator run before any edit.
2. Fixed-camera diagnostics (16:9, no graphics, no narration, no cuts, real time then x0.5): full half court with all
   ten players (`half2`) and a close fixed view of the screen (`screen`). Reviewed on contact sheets.
3. Edit generator written, cameras tuned with frame-fit sweeps; two openings rendered and compared (Hook B chosen).
4. Half-scale review render of the full edit, reviewed on contact sheets. Fix: the floor label THE BACK SCREEN was cut at
   the left edge in the close setup shot and repeated the title -> floor label removed in setup and cut (title only).
5. Master render (concurrency 1), audio muxed, checks below run on the final file.

## Automated checks (run on the final export)

| Check | Result |
|---|---|
| Tactical validator | PASS 65 / 3 warn / 0 fail (`validation/shuffle-v2-tactical-validation.json`) |
| Motion validator | 8 small defects, listed below (`validation/motion-validation-v2.md`) |
| `qc-video.py` (16 LUFS config) | PASS: -16.0 LUFS integrated, true peak -1.5 dBTP, 1 transient warning |
| `qc-floor-flicker.py` | 0 bad frames / 856; 0 blinks in all four frozen spans (hook freeze, setup freeze, final hold, loop frame). The hook freeze shows frame-to-frame change because the camera keeps a slow push and the pin / spotlight fade in: checked by eye, no flicker |
| `frame-fit` (every 3rd frame) | the players each shot is about stay in frame (see below); edge cases listed honestly |
| Basket orientation | every camera yaw in [-62, 0]: basket at the top in every shot |
| Narrator | approved voice Nathaniel (eleven_v4), one take, never regenerated; pauses inserted by editing |
| SFX | no bounce sound, no crowd, no whooshes; music = licensed E2A `cine-10` |
| Subtitles | `e2a-shuffle-cut-v2.srt`, 10 cues from the Scribe word times; burned-in captions follow the same words |

## Framing (frame-fit, honest list)

- Full play (B broadcast): O4/X4 (static corner pair) out of frame for the whole shot by design; O3/X3 leave the frame
  in the last second as the camera eases in to the finish.
- Setup: O4 sits on the left edge during the tactical overhead (inside the frame); the close shot at the screen shows
  only the screen group by design.
- Advantage: all of O1, X1, O5, O3 and the ball in frame except 3 sampled frames during the first camera move.
- Payoff: the ball is in frame throughout; O1 just below the caption-safe band for ~0.4 s at the start; X1 enters from
  the bottom of the frame while trailing (it is the story of the shot).
- Takeaway overhead: O4 touches the left edge. The final push-in to the loop frame shows the cluster only.

## Known limitations (motion validator, none hidden by a cut)

| Owner t | Player | Defect |
|---|---|---|
| 0.38, 0.72, 0.85 | O3, O5, X5 | leg overreach, 1 frame each (before the visible play) |
| 1.80 | X3 | leg overreach, 1 frame (off frame in the cut shot) |
| 3.10, 3.13 | O1, X5 | leg overreach, 1 frame each |
| 3.50 | O1 | palm gap 5.5 cm at the layup release, 1 frame |
| 3.70 | O1 | pelvis pop 70.6 m/s^2 at the landing, 1 frame (V1: 67) |

Other honest notes:
- Duration 28.6 s, under the brief's 30-32 s target: the narration sets the length and nothing was padded.
- Motion blur is only in the existing whip transition into the full play; no per-object motion blur was added.
- The environment (arena V4 lighting and materials) was not changed.
- Blender is not in the render path; deliverable 6 is a blocking/layout scene built from the validated play.
- The result holds against one designed coverage (caption "VS. THIS COVERAGE: X1 CHASES, NO SWITCH").
- Trial-reel variant not made yet: it is made only when publication is authorised.

## Human checks not done

Nobody has watched the master on a phone with sound. Recommended before publication: one listen for the voice over the
music at "explodes", "chasing" and "rim!", and one watch of 12-23 s at full speed.
