# A. Pose estimation on E2A's own footage -> court coordinates (feasibility)

Status: **EXPERIMENT RUN (2026-12-20)**. Verdict: **2D pose = viable for single-player reference; "real footage -> E2A 3D play
reconstruction" = NOT viable with the current phone footage. Continue only with a capture protocol (below).**

## Problem
Could E2A's own training videos feed the 3D engine (player positions for plays, or motion reference for the rig) instead of
hand-built tracks?

## Footage used (E2A-owned)
`/mnt/project-files/first-training-australia/source/` (E2A's first training sessions in Sydney, coach + player; 720x1280 Drive
copies, 30 fps). ENTREGA-V01 says the player's image authorisation is **pending**: the annotated sheets stay PRIVATE in the
showroom and nothing derived from the footage is in the repo (only code and numbers). Clips: IMG_3122 (12.95 s, player attacks,
coach defends), IMG_3107 (5 s, coach dribbling), IMG_3066 (4.2 s, cone drill, two people). 60 contiguous frames each.

## Model and licences (checked against package metadata, docs not live-verified)
| Model | Licence | Status here |
|---|---|---|
| MediaPipe Pose Landmarker lite/full/heavy (`mediapipe` 1.5.0 wheel, `.task` models from storage.googleapis.com) | Apache-2.0 (code + model card) | **RUN** |
| RTMPose via `rtmlib` 0.0.x + onnxruntime 1.32 | Apache-2.0 (code, mmpose weights) | installed, **weights host download.openmmlab.com blocked by the proxy** -> not run |
| Ultralytics YOLO-pose | **AGPL-3.0** (commercial use needs an Enterprise licence) | not tried (licence risk + weights on GitHub releases) |

Environment trick (documented in `tools/lab/research/setup_pose_venv.sh`): the MediaPipe wheel links libEGL/libGLESv2 even
on the CPU delegate; the container has none, so no-op GL/EGL stubs are compiled into the venv's lib dir.

## Results 1: 2D keypoints (`tools/lab/research/pose_probe.py`, 720 px wide, CPU shared with 8 other agents)
| clip | model | ms/frame median | p90 | detect rate | persons/frame | mean vis | ankle vis | jitter % body h |
|---|---|---|---|---|---|---|---|---|
| IMG_3122 | lite | 24 | 27 | 1.00 | 1.08 | 0.93 | 0.92 | 2.63 |
| IMG_3122 | full | 33 | 36 | 1.00 | 1.07 | 0.94 | 0.92 | 2.62 |
| IMG_3122 | heavy | 76 | 102 | 0.98 | 1.05 | 0.93 | 0.87 | 1.80 |
| IMG_3107 | lite | 27 | 30 | 1.00 | 1.12 | 0.87 | 0.87 | 1.96 |
| IMG_3107 | full | 31 | 35 | 1.00 | 1.12 | 0.87 | 0.88 | 1.67 |
| IMG_3107 | heavy | 71 | 109 | 1.00 | 1.13 | 0.85 | 0.86 | 1.46 |
| IMG_3066 | lite | 27 | 32 | 0.97 | 0.97 | 0.87 | 0.85 | 17.62 |
| IMG_3066 | full | 33 | 39 | 0.83 | 0.83 | 0.87 | 0.90 | 9.21 |
| IMG_3066 | heavy | 67 | 104 | 0.97 | 1.07 | 0.82 | 0.78 | 11.01 |

jitter = median |second difference| of 10 joints between consecutive frames, as % of body height (includes real motion, so it
is an upper bound on noise). Reading: one dominant person = stable (1.5-2.6 %), **two people = the tracker loses or swaps
the second person** (IMG_3066: persons/frame < 1 although two people are on screen the whole time; the coach is never
detected, see the private sheet) -> 9-18 % "jitter" is identity swaps, not noise. Speed is fine (full: ~30 fps on 1 CPU core).

## Results 2: can the feet be put on our court? (`tools/lab/research/court_feasibility.py`)
Camera motion (ORB + RANSAC homography between consecutive frames, centre-point displacement):
| clip | median step px | p90 step px | drift over 2 s px (720 wide) |
|---|---|---|---|
| IMG_3122 | 9.2 | 30.9 | 987 |
| IMG_3107 | 12.7 | 18.4 | 823 |
| IMG_3066 | 2.7 | 4.4 | 40 |
Handheld follow shots move the view by more than a full frame width in 2 s: a single manual court calibration per clip is
impossible; per-frame line tracking would be needed, and this gym has several overlapping sports line sets (blue / white /
red / yellow lines), which makes automatic court-line detection unreliable.

Ground-plane error, Monte-Carlo (2000 trials): phone at height h, 4 FIBA lane corners clicked with 3 px error, ankle keypoint
noise sigma_kp, homography image -> court, median / p90 error in metres:
| camera height | sigma_kp px | block | FT line | wing 3 | top 3 | corner |
|---|---|---|---|---|---|---|
| 1.4 m (handheld) | 3 | 0.66 / 1.70 | 0.44 / 0.87 | 0.92 / 2.00 | 0.48 / 0.88 | 1.85 / 7.83 |
| 1.4 m | 6 | 1.11 / 2.90 | 0.65 / 1.37 | 1.10 / 2.50 | 0.56 / 1.04 | 2.20 / 9.96 |
| 1.4 m | 12 | 2.09 / 6.04 | 1.07 / 2.61 | 1.59 / 4.12 | 0.77 / 1.57 | 3.24 / 17.6 |
| 4.0 m (tripod on the stand) | 6 | 0.45 / 1.04 | 0.28 / 0.55 | 0.46 / 0.86 | 0.25 / 0.46 | 0.88 / 2.03 |
| 8.0 m (gallery) | 6 | 0.33 / 0.65 | 0.23 / 0.42 | 0.34 / 0.61 | 0.21 / 0.40 | 0.57 / 1.16 |
Our plays need ~0.3 m for spacing reads (the validators work in tens of cm). Eye-level phones give 0.5-2 m (and > 7 m p90 in
the far corner): not usable. An elevated fixed camera (>= 4 m) gets to 0.25-0.45 m median: usable for TACTICAL positions
(who is where), not for animation.

## Verdict
- Real footage -> E2A 3D play reconstruction: **STOP with the current footage** (handheld, eye level, multi-line gym,
  single-person model).
- **CONTINUE as a capture protocol** if the owner wants it: one fixed camera >= 4 m high (stand / gallery), whole half court
  in frame, 4 lane corners visible, 30-60 fps; multi-person model (RTMPose, Apache-2.0: needs the weights host allowed or the
  ONNX files uploaded to the project folder); then tracks -> `tracks` in a new play file -> existing validators.
- 2D pose of ONE player (coach demo of a move) works today at ~30 ms/frame: usable as motion REFERENCE (timing, stance
  width, knee bend) for the procedural rig; 3D lifting not tested.
- Risks: player image rights (authorisation pending for this footage), AGPL if Ultralytics is chosen, faces in any debug
  sheet (keep private).

Private visuals: `SHOWROOM/research/PRIVATE_A_pose_sheet_*.jpg` (faces visible, never in the repo).
