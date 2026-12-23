# real3d — real footage -> freeze -> calibrated tags -> 3D -> back to real (E2A Lab S2, Format C)

Semi-automatic: the operator clicks 4+ FIBA landmarks (5+ to measure error) and the players' foot points on ONE freeze frame.

    python3 -I tools/lab/real3d/calibrate.py landmarks                     # landmark names + engine court coords
    python3 -I tools/lab/real3d/calibrate.py solve --landmarks lm.json --out calib.json
    python3 -I tools/lab/real3d/calibrate.py snapshot --calib calib.json --players players.json --out snap.json
    python3 -I tools/lab/real3d/calibrate.py reconstruct --snapshot snap.json --continuation "5 sets a ball screen for 1. ..." --out-dir DIR
    python3 -I tools/lab/real3d/build_demo.py --work /tmp/lab/real3d/demo   # end-to-end with a synthetic stand-in plate
    python3 -I tools/lab/real3d/qc_overlay.py --frame freeze.png --work /tmp/lab/real3d/demo --out qc.jpg
    python3 -m pytest -q tools/tests/test_lab_real3d.py

- solve: normalised DLT homography -> focal from the homography (or `fov_hint`) -> pose -> Levenberg-Marquardt on pixel error ->
  engine Cam3 (pos/target/up/fov) + orbit with roll (camera3d.ts convention). Reports homography and camera reprojection error.
- snapshot: foot pixels -> floor through the solved camera; nearest text2play spot words (unique, >= 1.2 m apart).
- reconstruct: text2play(setup from the measured spots + coach continuation) with the board `start` replaced by the EXACT measured
  positions -> board_to_play convert (structure, human limits, test-play.mts, ball suite).
- Remotion: `template/src/lab/real3d/Real3D.tsx` (comps `Real3D`, `Real3DPlate`), entry `template/src/lab/real3d/entry.tsx`
  (Root.tsx untouched). The plate is served by URL (`python3 -m http.server 8765 --bind 127.0.0.1` in the private media folder):
  footage never enters the repo or template/public.

Image rights: E2A footage with players = PRIVATE (authorisation pending). Frames, clicks and renders only in the private showroom.
Real-footage status: BLOQUEADO with the current Sydney clips (multi-sport line sets, no full key / lane corners in frame,
eye-level handheld). Needs the capture protocol of docs/innovation-lab/research/A-pose-estimation.md (fixed camera >= 4 m, lane
corners + FT line visible).
