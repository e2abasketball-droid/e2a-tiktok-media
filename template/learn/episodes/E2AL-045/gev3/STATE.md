# E2AL-045 GEV3 remake (25 Dec 2026) — owner: "rehaz el video corrigiendolo si tiene errores"

Source = V2 (13 Dec, media branch claude/project-thread-15s95a 51772693): same lesson, plays, timings, captions and the same
Nathaniel take (never regenerated). Picture redrawn on the frozen Graphics Engine V3 through the Learn bridge (76rupw 2323892a).

- Audio: V2 mix rebuilt from the committed take (take-raw.mp3 + music.mp3, _voice.py + voice-dynamics + limiter of _audio.sh,
  music NOT regenerated). voice-dynamics report identical to the committed one; -14.8 LUFS wav. Finish = _finish.sh filter (AAC 320k).
  `template/public/e2al045/mix.final.wav` is not committed (rebuild it as above).
- Props regenerated with _gen-e2al045.py in a 15s95a worktree (unchanged gen reproduces the V2 props exactly).
- Bridge fix: ov3 `pressLine` was dropped by the bridge (13 items: FULL / 3/4 / HALF lines, center/sideline lines) -> one case in
  template/src/gev2/learn/ov3.ts.
- Fixes found on the GEV3 sheet:
  1. 0:48-0:57 (02-jobs) the five respMap floor labels ("FRONT · TURNS THE BALL", "SAFETY · BASKET + LONG PASS"...) overlapped each
     other and the bodies once the press rotates -> floor names only the spot (FRONT / WING / MIDDLE / SAFETY; the job stays in the
     caption), X1 label along the court, X3 above, others below.
  2. 1:59-2:01 (04-clock) X3 stood on the red "CENTER LINE" floor word -> word moved to sx -1.6 (empty side).
  3. 2:02-2:07 (04-talk) X2's "BASKET!" call was cut off at the right edge -> new camera C_TALK (trap + X2 at the basket).
- Checks: feet-on-the-line scan (048 method) 0 cases; no tether/lane/vision/freeze items; screen items = 67 pins only.

Run: python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-045/e2al045.props.json --out /tmp/e045 --mix template/public/e2al045/mix.final.wav
then /tmp/e045/run.sh (sheet: --step 30).
