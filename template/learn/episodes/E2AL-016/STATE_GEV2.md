# E2AL-016 Closeouts and Defensive Footwork — remake on Graphics Engine V2.1/V3 (state)

Owner ask 23 Dec 2026 23:38Z: remake E2A LEARN 1–30 with the new graphics (Graphics Engine V2.1, V3 if ready). Same lesson,
same voice take, same tactics and corrections (V2); new picture. Do not publish. Do not regenerate the voice.

- Base: media branch claude/project-thread-4qoeqc eb976c87 (E2AL-016 V2 + SYS rules). This branch: claude/project-thread-kyxl9g.
- Audio: rebuilt from the committed ONE take (public/e2al016/take-raw.mp3 sha256 c1e189cc…, gen 3NZClmwuYuETdKCMVOAZ) with
  `bash learn/episodes/E2AL-016/_audio.sh` (from template/): 327.122 s, -14.4 LUFS; fit/words/voice-dynamics JSON unchanged
  vs git (deterministic) = same audio as V1/V2 masters. Output public/e2al016/mix.final.wav (gitignored, rebuild in ~80 s).
- Picture input = learn/episodes/E2AL-016/e2al016.props.json (17 plays, 46 shots, 11 chapters + summary + outro; cuts in
  e2al016.meta.json). Unchanged.
- Bridge (shared, owned by the Learn 001 thread): branch claude/project-thread-76rupw,
  `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.wav> --out <dir>`. Waiting for its working commit.
- Next: bridge test on 2–3 shots (stance close-up, controlled closeout, long rotation) → compare with V2 stills → full render
  in the cloud (on V3 if frozen and better) → QC → e2a-learn-masters own branch + PR (do not delete current masters).
