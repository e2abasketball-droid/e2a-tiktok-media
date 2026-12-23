# E2AL-007 European Spacing Principles — remake on Graphics Engine V2.1/V3 (thread "Rehacer Learn 007: spacing europeo")

Owner ask 23 Dec 23:38Z: remake E2A LEARN 1-30 with the new graphics, latest version. 007 latest = V4 (16 Dec, media d86e379).
Same lesson, same voice take, same plays/corrections; new picture only. NOT published. Voice NEVER regenerated.

## Source (this branch = 41dscu 3f12334 + this file)
- Props for the bridge: `template/learn/episodes/E2AL-007/e2al007.props.json` (V4, 66 shots, 482.87 s, 10 chapters; cuts in e2al007.meta.json).
- Mix (lossless, rebuilt 23 Dec from the two takes, NOT regenerated): from template/
  1. takes downloaded from ElevenLabs (orig gen ccZ2mbpIM8U1mM5IlInt flow aTR7yiTAHTv89P7iGuAd; patch gen pNz3NbvMORbNNjEfkbby flow vxVGrWGpuGfkjEHwK30J)
     -> public/e2al007/take-raw.mp3 (482.90 s file) and patch-v4.mp3
  2. `python3 learn/episodes/E2AL-007/_voice_v4.py` (950/950 words, splice remnants 0)
  3. voice-dynamics with the committed public/e2al007/music.mp3 (do NOT regenerate music) + alimiter -2 dB -> public/e2al007/mix.final.wav
  Result: -14.8 LUFS, sha256 c5d94bde…4c5d; correlation with committed V4 mix.final.m4a 0.99997 at lag 0 (= V4 audio).
- Bridge (Learn 001 thread): `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`, branch claude/project-thread-76rupw (pending commit).

## State
- 23 Dec 23:55Z: source + mix ready; waiting for bridge commit. V3 engine freeze planned ~01:15-05:00Z.
