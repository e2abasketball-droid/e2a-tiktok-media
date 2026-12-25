# E2AL-058 remake on Graphics Engine V3 (Learn bridge) — 25 Dec 2026

Owner 25 Dec 00:48Z: remake Learn 031-060 on the new engine, fixing errors. Thread "Rehacer Learn 058: presión 2-1-2 tres cuartos".

- Source = latest version V6 (21 Dec candidate: V4 SYS-7 captions + V5 intro A-DROPOUT audio fix + V6 shorter caption texts).
  Props: e2al058.props.V6.json (from /mnt/project-files/E2A_LEARN/E2AL-058_212_THREE_QUARTER_PRESS/V6/). Audio = V6 master AAC, stream-copied.
- Base: media 76rupw 2323892a (bridge + frozen V3 + mux without -shortest).
- Bridge fix: ov3 pressLine (8 items in 058: press lines at y 22 / 14, sideline, 7 m "between the lines" band, paint band) was skipped.
  Ported as one case in template/src/gev2/learn/ov3.ts (045 and 055 made their own ports; whoever unifies keeps one).
- Error fix V7: fix_props.py (= 034's generic feet-on-the-line pass) moved one hold: m_recover O2 10.0-13.9 s parked ON the arc at (3.0, 7.61)
  -> 0.23 m behind it. Only that track changed; only that play re-baked.
- Checked, no change needed: no tether/lane/vision/rebArc/freeze/screen items; corners not on the line; both layups (m_depth lob, m_recover)
  rendered at 10 fps: 2 steps after the catch; tactics/captions of all 10 chapters on a 1 fps sheet.
- Render: bridge run.sh minus the mux (run_range.sh), fresh frames dir; then mux V6 AAC by stream copy, 10788 frames.

## Final render (25 Dec 2026)
- Cloud render 01:44–09:53Z (resumed once with --keep after a container restart). 10,788 frames, 359.60 s.
- Mux: V6 AAC stream copy (md5 identical), no -shortest. −15.0 LUFS. 0 black frames.
- Joins: all identical or ≥ 72 dB except frame 1741 (44.6 dB). It is a shot-change edge: the "REACH" label ends one frame apart between the two segment renders. Accepted.
- Master V7_GEV3 sha256 a64dc1fd4ecb544c03fc08e257d8fa09e899566d44038ffbbb3504eb4277a4d0 (verified from LFS), e2a-learn-masters PR #48 → claude/project-thread-gjv0re. V6 is kept until the owner approves.
