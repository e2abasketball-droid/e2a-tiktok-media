# E2AL-034 The Short Roll — V3 on Graphics Engine V3 (Learn bridge)

Owner 25 Dec 2026 00:48Z: remake Learn 031-060 with the new graphics, fixing errors. Thread "Rehacer Learn 034: Short Roll".

- Source = V2 (media branch claude/project-thread-lwlujk 61d65998, props e2al034.props.json copied here unchanged).
- Audio = V2 mix, rebuilt from the committed take (template/public/e2al034/take-raw.mp3 + music.mp3 on lwlujk) with
  `_voice.py` + voice-dynamics + the _audio.sh limiter: voice-dynamics report identical to the committed one (bit-identical
  chain), -14.5 LUFS, TP -2.3. No new voice, 0 credits.
- Fixes (fix_props.py -> e2al034.gev3.props.json): attackers' holds ON the 3-pt line move behind it (corners 6.85 -> 6.95
  in all 24 plays; full O1, pop O1, r4 O2 catch spot, reloc O3 just inside the arc -> 0.22 m behind it), 0.6 s blend, no
  timing change. Mistake #5: "4 v 3" chip no longer under the big MISTAKE #5 stamp.
- Render: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-034-gev2/e2al034.gev3.props.json --out /tmp/e034 --mix <mix.wav>`
  then `/tmp/e034/run.sh` (10-min foreground chunks with --keep).
