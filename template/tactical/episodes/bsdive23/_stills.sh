#!/bin/bash
# phone-size QC stills of the edit (half scale). Usage: _stills.sh props.json outdir frame...
cd "$(dirname "$0")/../../.."
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
P=$1; O=$2; shift 2; mkdir -p $O
for f in "$@"; do
  npx remotion still src/index.ts Tactical3DV2 $O/f$(printf %04d $f).png --props=$P --frame=$f --scale=0.5 --gl=swangle --browser-executable=$CH --timeout=240000 >/dev/null 2>&1 || echo "still $f failed"
done
echo done
