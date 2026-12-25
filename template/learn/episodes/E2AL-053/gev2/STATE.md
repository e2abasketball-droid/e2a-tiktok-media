# E2AL-053 · gev2 remake (Graphics Engine V3 via the Learn bridge) · 25 Dec 2026

Owner 25 Dec 00:48Z: remake Learn 031-060 on the new engine, fixing errors. Nothing published.

- Source: V3 props (branch claude/project-thread-a30p93 f168472a, owner review 20 Dec) + V4 audio (21 Dec dropout fill;
  V4 master AAC decoded to wav, 442.28 s). Same voice take, 0 credits.
- Bridge: claude/project-thread-76rupw 2323892a (frozen V3 engine). Kits = series default (attack whiteGold, defence navy).
- Fixes (gev2/fix_gev2.py, input e2al053.props.json -> gev2/e2al053.gev2.props.json, report gev2/fix_gev2.report.json):
  1. SPOTS: 53 held attacker spots on / just inside the 3-point line (corners |x| 6.55-6.75, wings up to 0.25 m inside the
     arc) moved 0.30 m behind it (corner |x| 6.9, arc r 7.05), 0.45 s fade.
  2. PINS: same-player pins overlapped on the head (2:26 "FLASH!" printed over "NO HAND-OFF: GOES WITH HIM", 06 high-low,
     05 baseline screen, 07 drive, 08 skip/quick...). Screen (teaching) pin wins; call pins clipped/dropped: 18 changes in 11 shots.
- Commands:
  python3 template/learn/episodes/E2AL-053/gev2/fix_gev2.py template/learn/episodes/E2AL-053/e2al053.props.json template/learn/episodes/E2AL-053/gev2/e2al053.gev2.props.json --report template/learn/episodes/E2AL-053/gev2/fix_gev2.report.json
  python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-053/gev2/e2al053.gev2.props.json --out /tmp/e053/full --mix /tmp/e053/mix_v4.wav --jobs 4
  /tmp/e053/full/run.sh --step 30 (sheet), then /tmp/e053/full/run.sh --keep (film + mux)
