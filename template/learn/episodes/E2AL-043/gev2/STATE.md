# E2AL-043 V3 — Graphics Engine V3 remake (25 Dec 2026)

- Source: V2 (media branch claude/project-thread-qt3lh8 d89c0b18), props `../e2al043.props.json` (66 shots, 26 plays).
- Bridge: claude/project-thread-76rupw 2323892a (engine V3 frozen e1632b5a). All ov3 types mapped, only `pin` screens.
- Fix: `fix_props.py` (generic feet-on-the-line pass from E2AL-034-gev2) -> `e2al043.gev3.props.json`: 32 attacker holds
  moved behind the 3-pt line (zone122 corners 6.85 -> 6.95, c8-reb O3 parked 0.23 m inside the arc, c8-reb O4 on the corner line).
- Audio: same Nathaniel take, 0 credits. take-raw.mp3 (project folder source/) + `_audio.sh` without the `_voice`/`_gen` lines
  (committed meta.json) -> public/e2al043/mix.final.wav; encoded with the `_finish.sh` audio chain its AAC stream md5 is
  95e9c332… = the V2 master exactly. Mux by hand with that chain (run.sh's plain aac mux would be ~0.9 dB quieter).

```bash
python3 learn/episodes/E2AL-043/gev2/fix_props.py learn/episodes/E2AL-043/e2al043.props.json learn/episodes/E2AL-043/gev2/e2al043.gev3.props.json   # from template/
python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-043/gev2/e2al043.gev3.props.json --out /tmp/e43v3 --mix template/public/e2al043/mix.final.wav --jobs 4   # from repo root
/tmp/e43v3/run.sh   # silent film; then remux video.mp4 + mix.final.wav with the _finish.sh audio chain
```
