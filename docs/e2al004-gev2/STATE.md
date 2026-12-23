# E2AL-004 · Pick and Roll Defensive Coverages · remake on Graphics Engine V2.1/V3

Thread "Rehacer Learn 004: coberturas pick and roll" (23 Dec 2026). Branch `claude/project-thread-wlxs83` (from `claude/project-thread-ea4muq` 15b62b8c).
Owner ask (23 Dec 23:38Z): remake E2A Learn 1–30 with the new graphics, latest version. Not published. Current master is NOT replaced or deleted.

## Sources (do not regenerate anything)
- Latest version = **V8** = V7 picture + audio-only fix (music dropouts 0:08/0:10). Project folder `E2A_LEARN/E2AL-004_PNR_DEFENSIVE_COVERAGES/V8/`.
- Audio: the AAC stream of the V8 master, copied as is (mono 48 kHz, 464.81 s, −14.9 LUFS, TP −1.6). Voice = Nathaniel take of 8 Dec + V6 patch. 0 credits.
- Edit/timeline: `e2al004.props.V7.json` (project folder V7/): 62 shots, 21 plays, 128 Learn graphics, 13,945 frames @30.
- Plays: the 21 `template/tactical/plays/e2al4-*.json` on this branch are the V7 versions taken from those props (incl. V7 level-good 3-second fix).
- Episode source of V6/V7: `template/learn/episodes/E2AL-004/` (copied from `claude/project-thread-cwbw97` 5721aa9).
- `timeline.json` here: chapters (10) and shot → play map.

## Plan
1. Bodies + ball for all 21 plays with `tools/gev2/bodies.py` (out `/tmp/e2al4/anim`, not in git).
2. Bridge 16:9 Learn → gev2 from the Learn 001 thread (shared, do not write our own).
3. Draft + QC, then full render (on V3 if frozen and better), mux V8 audio, loudness, SRT unchanged.
4. Push master to own branch of e2a-learn-masters (`e2al-004/`) + PR for the owner.

## Log
- 23 Dec ~23:55Z: started; plays written; bodies running.
