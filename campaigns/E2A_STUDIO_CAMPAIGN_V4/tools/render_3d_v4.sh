cd /home/user/e2a-tiktok-media/template
CH=/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell
for r in R0_e2a R1_ng_court R2_ng_full R3_ng_low; do
  npx remotion render /tmp/v4/bundle3d Tactical3D /tmp/v4/p3d/$r.mp4 --props=/tmp/v4/p3d/$r.json --frames=0-155 --gl=swangle --browser-executable=$CH --concurrency=3 --timeout=240000 --muted --crf=14 > /tmp/v4/p3d/$r.log 2>&1 && echo "done $r" || echo "FAIL $r"
done
echo ALL3D
