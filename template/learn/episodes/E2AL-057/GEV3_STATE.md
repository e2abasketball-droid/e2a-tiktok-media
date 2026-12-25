# E2AL-057 on Graphics Engine V3 (Learn bridge) — remake 25 Dec 2026

Owner 25 Dec 00:48Z: remake the Learn videos not yet on the new engine and fix their errors. Base = V4 (V3 picture, branch
bgc811 c65d7efd + V4 audio = dropout-filled mix, decoded from the V4 master, 0 credits). Same voice take, timing, captions.

Fixes found in the QC of this remake:
- c5-late (4:11): corner shooter stood ON the corner three-point line (gev2 inside foot at 6.59 m, line 6.60) -> O4 at 7.05.
- every corner attacker (shared spot 6.85) had the inside foot on the corner line in 18 plays -> episode-local corner 7.0
  (plays.py overrides playkit.SPOTS). validate 209/209, three_sec_audit 0 streaks > 3 s.
- "FREE-THROW LINE" floor label (0:15, 1:10) covered by the two tops -> inside the lane at 5.6 m, size 0.27; 03-top X5 ring 0.7.
Checked, no change: layups (2 steps after the gather), no freeze/rewind/title screen items (pins only), no ov3 tether.

Run: python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-057/e2al057.props.json --out /tmp/e057/out2
     --mix <V4 audio> --frames 10790 ; export with --frames <dir> --keep ; mux V4 AAC by stream copy (no -shortest).
