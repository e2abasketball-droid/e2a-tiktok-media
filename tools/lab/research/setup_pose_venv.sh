#!/usr/bin/env bash
# E2A Research Lab A: throwaway venv for the pose probe (NOT a repo dependency). Verified 2026-12-20 in the cloud container.
#   bash tools/lab/research/setup_pose_venv.sh /tmp/lab/research
# MediaPipe 0.10+/1.x wheels link libEGL / libGLESv2 even for the CPU delegate. The container has no system GL, so we compile
# NO-OP stubs for the GL/EGL symbols libmediapipe imports (the CPU path never calls them) and put them on LD_LIBRARY_PATH.
set -euo pipefail
D=${1:-/tmp/lab/research}
mkdir -p "$D/models" "$D/lib"
python3 -m venv "$D/venv"
"$D/venv/bin/pip" install -q mediapipe opencv-python-headless numpy matplotlib
for v in lite full heavy; do
  [ -f "$D/models/pose_landmarker_$v.task" ] || curl -sS -o "$D/models/pose_landmarker_$v.task" \
    "https://storage.googleapis.com/mediapipe-models/pose_landmarker/pose_landmarker_$v/float16/latest/pose_landmarker_$v.task"
done
SO=$(ls "$D"/venv/lib/python3*/site-packages/mediapipe/tasks/c/libmediapipe.so)
cd "$D/lib"
nm -D --undefined-only "$SO" | awk '{print $2}' | sed 's/@.*//' | grep -E '^gl' | sort -u | sed 's/.*/long &(void){return 0;}/' > gl.c
nm -D --undefined-only "$SO" | awk '{print $2}' | sed 's/@.*//' | grep -E '^egl' | sort -u | sed 's/.*/long &(void){return 0;}/' > egl.c
gcc -shared -fPIC -o libGLESv2.so.2 gl.c
gcc -shared -fPIC -o libEGL.so.1 egl.c
echo "ok: run with LD_LIBRARY_PATH=$D/lib $D/venv/bin/python -I tools/lab/research/pose_probe.py ..."
