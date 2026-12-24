# E2AL-023 "How to Attack a Matchup Zone" — remake on the new Graphics Engine (state)

Owner ask 23 Dec 2026 23:38Z: remake E2A Learn 1–30 with the new graphics, latest version. This file = state of 023, so the work
survives a usage limit or a machine change. Nothing published. No new voice.

## Source of truth (unchanged lesson, tactics and corrections)
- Latest version = V2 (13 Dec, media branch `claude/project-thread-d9u9dg` 6e5fd9a0, CHANGES_V2.md). Episode files copied here as-is.
- `e2al023.props.json` = V2 props (15 plays e2al23-*, 38 shots, 13 chapters, 785 words, 359.533 s, 10,786 frames).
  Re-generated on d9u9dg with `_gen-e2al023.py` on 23 Dec: identical to the committed file except the `voice` field (mix path).
- The learn lib (`learn/lib/matchup.py` etc.) is NOT on this base; to change a play, work on d9u9dg and copy the props back.

## Audio (same take, same mix)
- Take: Nathaniel, ElevenLabs flow dgBboN3tS5mOSEGC60Ze, node S7GiRNiaAxJfR29Uwlow, generation cg1RRXomnTQialrU6XWw (9 Dec).
  NEVER regenerate. Download (0 cr) to `template/public/e2al023/take-raw.mp3` (sha256 46a490e6…a311b).
- Rebuild (on d9u9dg, from template/): `bash learn/episodes/E2AL-023/_audio.sh` (~2 min). Verified 23 Dec: music.mp3 bit-identical
  to the committed one, fit words identical, mix.final.wav −14.4 LUFS (same as V2 master).

## Render on the new engine
- Bridge from thread Learn 001: `python3 tools/gev2/learn/bridge.py <props.json> --mix <mix.final.wav> --out <dir>`
  (branch claude/project-thread-76rupw; waiting for its commit). Use V3 for the full render if frozen and better.
- Output: masters repo e2a-learn-masters, own branch + PR. Masters/tests NOT in the project folder.

## Log
- 23 Dec 23:55Z: sources found, take downloaded, audio rebuilt, props verified. Waiting for the bridge.
- 24 Dec ~00:30Z: added pin layer (d19ccf48), superseded by the bridge's own learnPins.
- 24 Dec ~01:10Z: merged bridge FINAL cadee60c (V3 frozen engine, series colours: attack white+gold, defence navy). Bodies re-baked in V3,
  sheet checked, FULL RENDER started: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-023/e2al023.props.json --out /tmp/e023 --mix <mix.final.wav>`
  then `/tmp/e023/run.sh` (resumable; rerun until it ends) -> /tmp/e023/master.mp4. Then QC and masters repo PR (e2al-023/).
