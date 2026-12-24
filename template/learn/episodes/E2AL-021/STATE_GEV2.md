# E2AL-021 The Hammer Action — remake on the new graphics engine (state)

Owner ask 23 Dec 23:38Z: remake E2A Learn 001–030 with the new graphics (Graphics Engine V2.1 / V3), from the latest version.
Branch: claude/project-thread-pzi0jd (from 2uqiix 82ae26f5 = V2 source). Nothing published.

- Source = V2: same 12 plays (tactical/plays/e2al21-*.json), same cuts (335.981 s, 11 chapters), same props
  (learn/episodes/E2AL-021/e2al021.props.json). No new voice (0 credits).
- Audio: rebuilt with `bash learn/episodes/E2AL-021/_audio.sh` from the committed take (public/e2al021/take-raw.mp3);
  music.mp3 identical, mix.final.wav −14.4 LUFS (same as V2), sha256 5f15df2f…f8bb2. Never commit the wavs.
- Engine: shared bridge from the Learn 001 thread (branch claude/project-thread-76rupw, `tools/gev2/learn/bridge.py
  <props.json> --mix <mix.wav> --out <dir>`). Waiting for its commit.
- Next: merge bridge → test chunk → full render in the cloud → QC (loudness, white subs, no bounce, stills) → masters repo
  branch + PR (e2al-021/).
