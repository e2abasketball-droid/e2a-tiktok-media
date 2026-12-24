# E2A Innovation Lab — Project 12 Experimental Research Lab (agent "research", branch lab/research)

Small, real experiments, measured on this machine (4 shared CPUs, no GPU), 2026-12-20. Code in `tools/lab/research/`,
tests in `tools/tests/test_lab_research.py`. No engine file, production default, play, master or published file was
changed. No footage, frames, faces or model weights are in the repo.

| # | Experiment | Result (numbers) | Verdict |
|---|---|---|---|
| A | [Pose estimation on E2A's own training footage -> court](A-pose-estimation.md) | MediaPipe Pose full 31-33 ms/frame CPU, detect 1.00 for one dominant person, jitter 1.7-2.6 % body height; second person lost (persons/frame 0.83 with 2 on screen); handheld drift 820-990 px in 2 s; ground error 0.5-2 m median at eye level, 0.25-0.45 m from a 4 m camera | 2D single-player reference: yes. Footage -> 3D plays: STOP with current footage; continue only with a fixed elevated camera + multi-person model |
| B | [Motion matching on the E2A mocap library](B-motion-matching.md) | DB = 2 clips / 184 frames; self-test replay OK (0.088 m traj err); on horns-rp-a-help MM skates 1.8-2.6 m/s vs engine 0.07-0.11 m/s, 51-58 DB jumps in 10.4 s | STOP until >= 10 min of E2A locomotion takes exist |
| C | [Render benchmark](C-render-benchmark.md) | 45-frame VILab3D clip, 7 configs x 2 passes (Wave C factory2): concurrency 1-3 equal, angle = swangle, PNG frames same speed and 47 % smaller MP4 | RUN (measured) |
| D | [Decision simulator](D-decision-simulator.md) | original 10: v0 5/10, **v1 7/10 (default)**, v1c 6/10; Wave C v2 (pass types + help recovery + lead pass): 6/10 original, 6/12 held-out (v1 4/12) -> not default; RTD check (`rtd_check.py`) | CONTINUE as QC / teaching aid |
| S2 | [Tech radar, Project 9 (research9, 21 Dec)](S2_TECH_RADAR.md) | 30 technologies; 5 functional tests: Rapier deterministic, restitution err 0.7 % vs cannon-es +35-49 %; engine shot arc a = -13.3 m/s2 median (gravity-true arc: apex 4.27 m, entry 36 deg); CCD IK knees on pole side 53 % vs ik2 100 %; ByteTrack IDF1 0.74 (hard) vs SORT 0.50; Remotion pkgs OK; bpy Cycles 3.5-15 s/frame | ADOPT gravity shot arc (opt-in), TRIAL Rapier bake / ByteTrack / Remotion noise-shapes-Trail-fitText, REJECT cannon-es, CCDIK, 3D CameraMotionBlur |

## Commands
```
python3 -I tools/lab/research/decision_sim.py                      # 10 coached cases, exit 1 on a miss (today 7/10 -> rc 1)
python3 -I tools/lab/research/decision_sim.py --play horns-rp-a-help --t 7.4    # ranked options + reasons (JSON)
python3 -I tools/lab/research/decision_sim.py --compare                # v1 / v2a / v2 on original + held-out cases
python3 -I tools/lab/research/decision_sim.py --model v2 --play horns-rp-a-help --t 7.4 --explain
python3 -I tools/lab/research/rtd_check.py                            # Read the Defense check -> docs/.../rtd_check/
python3 -I tools/lab/research/motion_match.py --selftest
cd template && npx tsx scripts/lab-qc-motion-dump.mts tactical/plays/horns-rp-a-help.json /tmp/h.json 30 && cd .. \
  && python3 -I tools/lab/research/motion_match.py --dump /tmp/h.json --players O5 X5 X4 O1 O4
bash tools/lab/research/setup_pose_venv.sh /tmp/lab/research        # throwaway venv for A (not a repo dependency)
LD_LIBRARY_PATH=/tmp/lab/research/lib /tmp/lab/research/venv/bin/python -I tools/lab/research/pose_probe.py \
  --clip <E2A-owned clip> --start 12.95 --frames 60 --model /tmp/lab/research/models/pose_landmarker_full.task --out /tmp/p --sheet
/tmp/lab/research/venv/bin/python -I tools/lab/research/court_feasibility.py --clips <clip>:<start>
/tmp/lab/research/venv/bin/python -I tools/lab/research/make_visuals.py --scratch /tmp/lab/research --out <dir>
python3 -m pytest -q tools/tests/test_lab_research.py               # 6 tests
```

## Showroom (private project folder)
`/mnt/project-files/E2A_INNOVATION_LAB/SHOWROOM/research/`: SUMMARY.md, A_pose_metrics.png, B_motion_matching.png,
D_decision_cases.png, and PRIVATE_A_pose_sheet_*.jpg (annotated frames with faces: private, never publish, image
authorisation of the player pending).

## Licences / risks noted
MediaPipe Apache-2.0; rtmlib/RTMPose Apache-2.0 (weights host blocked here); Ultralytics YOLO AGPL-3.0 (avoid unless licensed).
Web sources for these licences were not live-verified in this session (package metadata only).
