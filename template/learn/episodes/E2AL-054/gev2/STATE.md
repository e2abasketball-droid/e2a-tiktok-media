# E2AL-054 V4 = V3 redrawn on Graphics Engine V3 (Learn bridge) — 25 Dec 2026

Owner 25 Dec 00:48Z: remake Learn 031-060 on the new engine, fixing errors. Thread "Rehacer Learn 054: presión individual".

- Source: V3 (media branch claude/project-thread-bx2qsw b834149a, owner fixes of 20 Dec: D3 gap help, screener pop, 001 outro line).
- Base: bridge branch claude/project-thread-76rupw 2323892a (frozen engine V3 + full-court farBasket + pins on head + mux without -shortest).
- Bridge fix cherry-picked: ov3 'tether' (from 042, 3b000645) — 74 assignment tethers in 054 were silently dropped.
- Basketball fix: possession 3 (g3-help / g3-wrong) O5 stood ON the 3-pt arc at the top (sx -1.4, sy 8.2 = 6.77 m from the rim)
  for up to 10 s -> (-1.4, 8.6) = 7.16 m. No timing change (marks independent of O5). validate 210/210, three_sec 0, spacing 0 (g3).
  Props regenerated with _gen-e2al054.py (bx2qsw sparse worktree): only plays g3-help/g3-wrong change, 58 shots identical.
- Other bridge checks: no shot.screen items besides pins (88); no freeze/rewind stamps in 054; corner/arc feet check clean except O5 above.
- Audio: V3 master AAC (sha256 5a8f2e7b… LFS copy) muxed by STREAM COPY (no re-encode, no new voice).
- Run: python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-054/e2al054.props.json --out /tmp/e054/br --mix /tmp/e054/mix.wav --jobs 4
  then /tmp/e054/br/run.sh (sheet: --step 30). Sheet reviewed 0:00-6:00.
- Known, inherited from V3 (not changed): close role pins overlap when players bunch (3:39 D1/D3, 5:25 STOPS THE BALL/ROTATES).
