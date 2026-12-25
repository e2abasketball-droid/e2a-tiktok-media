# E2AL-049 V3 = V2 lesson on Graphics Engine V3 (Learn bridge) — 25 Dec 2026

Owner 25 Dec 00:48Z: remake Learn 031-060 on the new engine, fixing errors. Thread "Rehacer Learn 049: romper presión 1-3-1".

- Base: bridge branch claude/project-thread-76rupw (2323892a) + E2AL-049 V2 inputs from claude/project-thread-bulzfm (5289dd17):
  episode folder, public/e2al049 (take-raw.mp3, music.mp3 = V1/V2 bed), tactical/plays/e2al49-*.json.
  learn/lib (pb131, validators) is NOT on this branch: regenerate plays / props from a bulzfm worktree, copy the JSON back.
- Audio: V2 mix rebuilt from the same take (0 cr): `_voice.py` + `_v2_voice_cut.py` + voice-dynamics with the COMMITTED
  music.mp3 (re-running e2a_music.py gives a different bed, null only -35 dB, so it is not used) + limiter -> mix.final.wav
  359.795 s, -14.8 LUFS. Muxed with the `_finish.sh` filters (+0.9 dB, 4x limiter, AAC 320k).
- Bridge fix: ov3 `pressLine` (old rules3d straight floor line) ported in src/gev2/learn/ov3.ts (6 items in 049).
- V3 corrections (errors found in the V2):
  1. p3 (possession 3): O5 ended at the right corner ON the 3-pt line (6.4, 1.6) -> (6.95, 1.45).
  2. finish_3v2 (c8-numbers, p1): far wing caught the 3 v 2 pass standing on the arc (d 6.75) -> (-5.15 s, 6.4), d 7.06.
     2 v 1 / layup marks +0.13 s; the generator remaps absorb it (cuts unchanged).
  3. Summary card: 'ENTER UNDER CONTROL' lit at the first 'enter' (338.5 s, "Organize before you enter it") instead of
     the last line's 'enter' -> W(58, 'enter', 1) = 348.4 s.
  Validators on changed plays: validate 30/30, pb 0 fail, press131 0 real, test-play all pass, ballhandling/grip/spacing 0.
- Render gotcha: a step sheet rendered while validators/bake ran had navy RECTANGLES (stale tiles) on some frames; the same
  frames re-rendered alone are clean. Render with nothing else heavy running and scan the frames for tiles.
- Render: `python3 tools/gev2/learn/bridge.py template/learn/episodes/E2AL-049/e2al049.props.json --out /tmp/e049 --mix <mix.final.wav>` then `/tmp/e049/run.sh`.
