#!/bin/bash
# renders the diagnostics reel (half scale, one render at a time) and cuts it into one file per diagnostic
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
Z=tactical/episodes/bsdive23/diag
npx remotion render src/index.ts Tactical3DV2 $Z/bsdive23-diagnostics.mp4 --props=$Z/bsdive23-diagnostics.json --muted --gl=swangle \
  --browser-executable=$CH --concurrency=3 --timeout=240000 --crf=24 --scale=0.5 > $Z/render.log 2>&1
echo "render exit $?"
python3 - <<'PY'
import json, subprocess
c = json.load(open("tactical/episodes/bsdive23/diag/cuts.json"))
names = {"G": "full-possession", "A": "o1-x5-trigger", "B": "o4-x2-pin", "C": "o2-o5-backline", "D": "final-pass", "E": "finish", "F": "space-reveal", "H": "graphics-tracking"}
for k, a, b in c["cuts"]:
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(a), "-to", str(b), "-i", "tactical/episodes/bsdive23/diag/bsdive23-diagnostics.mp4",
                    "-c:v", "libx264", "-crf", "24", "-an", f"tactical/episodes/bsdive23/diag/diag-{k}-{names[k]}.mp4"], check=True)
print("cut", len(c["cuts"]))
PY
